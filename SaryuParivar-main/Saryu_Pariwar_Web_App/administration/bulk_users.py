import csv
import io
import random
import re
import string
import uuid

import openpyxl
import pdfplumber
from django.contrib.auth.hashers import make_password

from .models import CustomUser

CSV_COLUMNS = (
    'name',
    'phone_number',
    'father_name',
    'native_village',
    'district',
    'tehsil',
    'current_address',
    'business_address',
    'business_phone_number',
    'email',
    'password',
    'referred_by_id',
    'referred_by_name',
    'profile_pic',
)

HEADER_ALIASES = {
    'name (block letters)': 'first_name_part',
    'surname (block letters)': 'last_name_part',
    "father's name": 'father_name',
    'native village': 'native_village',
    'current address': 'current_address',
    'phone': 'phone_number',
    'business address': 'business_address',
    'business phone': 'business_phone_number',
    'default password': 'password',
    'referred by id': 'referred_by_id',
    'referred by name': 'referred_by_name',
}


def normalize_phone(value):
    digits = ''.join(ch for ch in str(value or '') if ch.isdigit())
    if len(digits) == 12 and digits.startswith('91'):
        digits = digits[2:]
    if len(digits) == 11 and digits.startswith('0'):
        digits = digits[1:]
    return digits


def split_name(name):
    cleaned = ' '.join(str(name or '').split())
    first_name, _, last_name = cleaned.partition(' ')
    return first_name, last_name


def profile_is_complete(details):
    return bool(details.get('father_name') and details.get('district') and details.get('current_address'))


def register_member(name, phone_number, details=None, referred_by=None):
    """Create one member. Name and a 10-digit phone are required. Extra profile fields are optional."""
    details = {key: ('' if value is None else str(value)).strip() for key, value in (details or {}).items()}
    first_name, last_name = split_name(name)
    phone = normalize_phone(phone_number)
    if len(first_name) < 2:
        raise ValueError('Name is required.')
    if len(phone) != 10:
        raise ValueError(f'{phone_number} is not a 10-digit mobile number.')
    if CustomUser.objects.filter(phone_number=phone).exists():
        raise ValueError(f'{phone} is already registered.')

    user = CustomUser(
        first_name=first_name,
        last_name=last_name,
        email=details.get('email') or '',
        phone_number=phone,
        father_name=details.get('father_name') or None,
        native_village=details.get('native_village') or None,
        district=details.get('district') or None,
        tehsil=details.get('tehsil') or None,
        current_address=details.get('current_address') or None,
        business_address=details.get('business_address') or None,
        business_phone_number=normalize_phone(details.get('business_phone_number')) or None,
        referred_by=referred_by,
        profile_pic=details.get('profile_pic') or None,
        is_profile_complete=profile_is_complete(details),
    )
    user.ensure_invite_token()
    raw_password = details.get('password') or ''
    if raw_password:
        user.set_password(raw_password)
    else:
        user.set_unusable_password()
    user.save()
    return user


def _normalize_row(row_dict):
    out = {}
    for key, value in row_dict.items():
        k = ('' if key is None else str(key)).strip().lower()
        if not k:
            continue
        k = HEADER_ALIASES.get(k, k)
        out[k] = ('' if value is None else str(value)).strip()
    if not out.get('name') and out.get('first_name_part'):
        out['name'] = f"{out.get('first_name_part', '')} {out.get('last_name_part', '')}".strip()
    return out


def _iter_xlsx_rows(raw_bytes):
    wb = openpyxl.load_workbook(io.BytesIO(raw_bytes), data_only=True, read_only=True)
    if 'Admin Bulk CSV Format' in wb.sheetnames:
        ws = wb['Admin Bulk CSV Format']
    elif 'Sample Members' in wb.sheetnames:
        ws = wb['Sample Members']
    else:
        ws = wb.active

    rows_iter = ws.iter_rows(values_only=True)
    header_row = next(rows_iter, None)
    if not header_row:
        raise ValueError('The Excel sheet is empty.')
    headers = [str(h).strip() if h is not None else '' for h in header_row]
    for line_number, values in enumerate(rows_iter, start=2):
        yield line_number, dict(zip(headers, values))


def _iter_csv_rows(raw_bytes):
    try:
        text = raw_bytes.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = raw_bytes.decode('cp1252')
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError('The CSV file is empty.')
    for line_number, row in enumerate(reader, start=2):
        yield line_number, row


def _make_unique_username(first_name, phone, existing_usernames):
    base = f'{first_name.lower()}_{phone}'
    username = base
    while username in existing_usernames:
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        username = f'{base}_{suffix}'
    existing_usernames.add(username)
    return username


def _iter_pdf_rows(raw_bytes):
    """Extract member rows from a PDF (supports both tables and plain text lines)."""
    try:
        pdf_ctx = pdfplumber.open(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise ValueError('Could not read PDF file.') from exc

    rows_yielded = 0
    with pdf_ctx as pdf:
        # 1. Try table extraction across pages
        headers = None
        row_num = 1
        for page in pdf.pages:
            for table in (page.extract_tables() or []):
                for raw_row in table:
                    cells = [(' '.join(str(c or '').split())) for c in raw_row]
                    if not any(cells):
                        continue
                    row_num += 1
                    if headers is None:
                        lower_cells = [c.lower() for c in cells]
                        if any('name' in c for c in lower_cells) and any('phone' in c or 'mobile' in c for c in lower_cells):
                            headers = cells
                            continue
                    if headers is not None:
                        # Skip repeated header rows on subsequent pages
                        if [c.lower() for c in cells[:len(headers)]] == [h.lower() for h in headers]:
                            continue
                        row_dict = {headers[i]: (cells[i] if i < len(cells) else '') for i in range(len(headers))}
                        rows_yielded += 1
                        yield row_num, row_dict

        if rows_yielded:
            return

        # 2. Fallback: extract text lines (CSV-style or "Name ... 10-digit phone")
        line_num = 0
        text_lines = []
        for page in pdf.pages:
            txt = page.extract_text() or ''
            for ln in txt.splitlines():
                ln = ln.strip()
                if ln:
                    text_lines.append(ln)

        if not text_lines:
            raise ValueError('No readable table or text found in the PDF.')

        # Check if comma-separated with headers
        if ',' in text_lines[0] and ('name' in text_lines[0].lower() and ('phone' in text_lines[0].lower() or 'mobile' in text_lines[0].lower())):
            reader = csv.DictReader(io.StringIO('\n'.join(text_lines)))
            for idx, r in enumerate(reader, start=2):
                rows_yielded += 1
                yield idx, r
            if rows_yielded:
                return

        phone_re = re.compile(r'(?:\+?91[\s-]?)?([6-9]\d{9})\b')
        for ln in text_lines:
            line_num += 1
            m = phone_re.search(ln)
            if not m:
                continue
            phone = m.group(1)
            before = ln[:m.start()].strip(' ,|-\t:0123456789.')
            if len(before) < 2:
                continue
            rows_yielded += 1
            yield line_num, {'name': before, 'phone_number': phone}

    if not rows_yielded:
        raise ValueError('No member rows (with name and 10-digit phone) found in PDF.')


def register_from_csv(uploaded_file, referred_by=None):
    raw = uploaded_file.read()
    filename = (getattr(uploaded_file, 'name', '') or '').lower()
    if filename.endswith('.xlsx') or filename.endswith('.xlsm'):
        row_iter = _iter_xlsx_rows(raw)
    elif filename.endswith('.pdf'):
        row_iter = _iter_pdf_rows(raw)
    else:
        row_iter = _iter_csv_rows(raw)

    parsed_rows = []
    checked_headers = False
    for line_number, row in row_iter:
        normalized = _normalize_row(row)
        if not checked_headers:
            checked_headers = True
            if 'name' not in normalized or 'phone_number' not in normalized:
                raise ValueError('The file must include name and phone_number columns.')
        if not any(normalized.values()):
            continue
        parsed_rows.append((line_number, normalized))

    if not parsed_rows:
        return [], []

    existing_phones = set(
        CustomUser.objects.exclude(phone_number__isnull=True).values_list('phone_number', flat=True)
    )
    existing_usernames = set(CustomUser.objects.values_list('username', flat=True))

    ref_ids = {int(r['referred_by_id']) for _, r in parsed_rows if r.get('referred_by_id', '').isdigit()}
    ref_phones = {normalize_phone(r.get('referred_by_phone', '')) for _, r in parsed_rows if r.get('referred_by_phone')}
    ref_phones.discard('')
    ref_by_id = CustomUser.objects.in_bulk(ref_ids) if ref_ids else {}
    ref_by_phone = (
        {u.phone_number: u for u in CustomUser.objects.filter(phone_number__in=ref_phones)}
        if ref_phones else {}
    )

    password_cache = {}
    unusable_hash = make_password(None)

    to_create = []
    errors = []
    for line_number, normalized in parsed_rows:
        name = normalized.get('name', '')
        raw_phone = normalized.get('phone_number', '')
        first_name, last_name = split_name(name)
        phone = normalize_phone(raw_phone)
        if len(first_name) < 2:
            errors.append(f'Row {line_number}: Name is required.')
            continue
        if len(phone) != 10:
            errors.append(f'Row {line_number}: {raw_phone} is not a 10-digit mobile number.')
            continue
        if phone in existing_phones:
            errors.append(f'Row {line_number}: {phone} is already registered.')
            continue

        ref_user = referred_by
        if ref_user is None:
            ref_id = normalized.get('referred_by_id', '')
            ref_phone = normalize_phone(normalized.get('referred_by_phone', ''))
            if ref_id.isdigit():
                ref_user = ref_by_id.get(int(ref_id))
            elif ref_phone:
                ref_user = ref_by_phone.get(ref_phone)

        raw_password = normalized.get('password') or ''
        if raw_password:
            if raw_password not in password_cache:
                password_cache[raw_password] = make_password(raw_password)
            pw_hash = password_cache[raw_password]
        else:
            pw_hash = unusable_hash

        existing_phones.add(phone)
        username = _make_unique_username(first_name, phone, existing_usernames)
        to_create.append(CustomUser(
            username=username,
            password=pw_hash,
            first_name=first_name,
            last_name=last_name,
            email=normalized.get('email') or '',
            phone_number=phone,
            father_name=normalized.get('father_name') or None,
            native_village=normalized.get('native_village') or None,
            district=normalized.get('district') or None,
            tehsil=normalized.get('tehsil') or None,
            current_address=normalized.get('current_address') or None,
            business_address=normalized.get('business_address') or None,
            business_phone_number=normalize_phone(normalized.get('business_phone_number')) or None,
            referred_by=ref_user,
            profile_pic=normalized.get('profile_pic') or None,
            is_profile_complete=profile_is_complete(normalized),
            invite_token=uuid.uuid4(),
        ))

    if to_create:
        CustomUser.objects.bulk_create(to_create, batch_size=200)
    return to_create, errors

import csv
import io

import openpyxl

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


def register_from_csv(uploaded_file, referred_by=None):
    raw = uploaded_file.read()
    filename = (getattr(uploaded_file, 'name', '') or '').lower()
    if filename.endswith('.xlsx'):
        row_iter = _iter_xlsx_rows(raw)
    else:
        row_iter = _iter_csv_rows(raw)

    created = []
    errors = []
    checked_headers = False
    for line_number, row in row_iter:
        normalized = _normalize_row(row)
        if not checked_headers:
            checked_headers = True
            if 'name' not in normalized or 'phone_number' not in normalized:
                raise ValueError('The file must include name and phone_number columns.')
        if not any(normalized.values()):
            continue
        try:
            ref_user = referred_by
            if ref_user is None:
                ref_id = normalized.get('referred_by_id', '')
                ref_phone = normalize_phone(normalized.get('referred_by_phone', ''))
                if ref_id and ref_id.isdigit():
                    ref_user = CustomUser.objects.filter(pk=int(ref_id)).first()
                elif ref_phone:
                    ref_user = CustomUser.objects.filter(phone_number=ref_phone).first()
            user = register_member(
                normalized.get('name', ''),
                normalized.get('phone_number', ''),
                details=normalized,
                referred_by=ref_user,
            )
        except ValueError as exc:
            errors.append(f'Row {line_number}: {exc}')
        else:
            created.append(user)
    return created, errors

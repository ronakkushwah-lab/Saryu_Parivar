import csv
import io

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
)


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
    details = {key: (value or '').strip() for key, value in (details or {}).items()}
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
    user.set_unusable_password()
    user.save()
    return user


def register_from_csv(uploaded_file):
    raw = uploaded_file.read()
    text = raw.decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError('The CSV file is empty.')
    headers = {name.strip().lower() for name in reader.fieldnames if name}
    if 'name' not in headers or 'phone_number' not in headers:
        raise ValueError('The CSV must include name and phone_number columns.')

    created = []
    errors = []
    for line_number, row in enumerate(reader, start=2):
        normalized = {(key or '').strip().lower(): (value or '').strip() for key, value in row.items()}
        if not any(normalized.values()):
            continue
        try:
            user = register_member(
                normalized.get('name', ''),
                normalized.get('phone_number', ''),
                details=normalized,
            )
        except ValueError as exc:
            errors.append(f'Row {line_number}: {exc}')
        else:
            created.append(user)
    return created, errors

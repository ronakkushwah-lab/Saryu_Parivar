import re
from django.core.exceptions import ValidationError


PHONE_RE = re.compile(r'^\d{10}$')
PASSWORD_RE = re.compile(
    r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$'
)
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$')


def validate_phone_number(value, field_name='Mobile number'):
    phone = str(value or '').strip()
    if not PHONE_RE.match(phone):
        raise ValidationError(f'{field_name} must be exactly 10 digits.')
    return phone


def validate_password_strength(value):
    password = str(value or '')
    if not PASSWORD_RE.match(password):
        raise ValidationError(
            'Password must be at least 8 characters and include letters, numbers, and a special character.'
        )
    return password


def validate_email_address(value, required=False):
    email = str(value or '').strip()
    if not email:
        if required:
            raise ValidationError('Email is required.')
        return ''
    if not EMAIL_RE.match(email):
        raise ValidationError('Enter a valid email address.')
    return email.lower()

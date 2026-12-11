import json
import math
import random
import urllib.error
import urllib.request

from django.conf import settings


def generate_otp_code(size=6):
    digits = "0123456789"
    OTP = ""
    for i in range(size):
        OTP += digits[math.floor(random.random() * 10)]

    return OTP


def send_otp_sms(phone_number, otp_code):
    """Send OTP via Fast2SMS bulkV2 API. Returns (success, message)."""
    api_key = getattr(settings, 'FAST2SMS_API_KEY', '')
    if not api_key:
        return True, 'OTP generated in local dev mode.'

    route = getattr(settings, 'FAST2SMS_ROUTE', 'otp') or 'otp'
    if route == 'q':
        payload = {
            'route': 'q',
            'message': f'Your Saryu Parivar OTP is {otp_code}. Valid for 5 minutes.',
            'numbers': str(phone_number),
        }
    else:
        payload = {
            'route': 'otp',
            'variables_values': str(otp_code),
            'numbers': str(phone_number),
        }

    req = urllib.request.Request(
        'https://www.fast2sms.com/dev/bulkV2',
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'authorization': api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        },
        method='POST',
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode('utf-8') or '{}')
    except urllib.error.HTTPError as exc:
        try:
            err_body = json.loads(exc.read().decode('utf-8') or '{}')
            msg = err_body.get('message') or f'SMS gateway error ({exc.code}).'
        except Exception:
            msg = f'SMS gateway error ({exc.code}).'
        return False, str(msg)
    except Exception:
        return False, 'Unable to reach SMS gateway. Please try again.'

    if body.get('return') is True:
        return True, 'OTP sent to your registered mobile number.'
    return False, str(body.get('message') or 'Failed to send OTP SMS.')

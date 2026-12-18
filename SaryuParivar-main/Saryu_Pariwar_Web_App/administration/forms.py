from django import forms
from django.core.exceptions import ValidationError
from .models import CustomUser
from .validators import validate_email_address, validate_password_strength, validate_phone_number


class OnboardingForm(forms.Form):
    name = forms.CharField(max_length=200, label='Name')
    phone_number = forms.CharField(max_length=10, min_length=10, label='Phone Number')
    profile_pic = forms.ImageField(required=False, label='Profile Photo')

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())
        if len(name) < 2:
            raise ValidationError('Enter the new member\'s name.')
        return name

    def clean_phone_number(self):
        phone_number = validate_phone_number(self.cleaned_data['phone_number'])
        if CustomUser.objects.filter(phone_number=phone_number).exists():
            raise ValidationError('This mobile number is already registered.')
        return phone_number

    def split_name(self):
        first_name, _, last_name = self.cleaned_data['name'].partition(' ')
        return first_name, last_name


class RegistrationForm(forms.ModelForm):
    form_type = forms.CharField(required=False)
    email = forms.EmailField(required=False)

    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'father_name', 'native_village', 'district',
            'tehsil', 'current_address', 'phone_number', 'business_address',
            'business_phone_number', 'profile_pic', 'email',
        ]

    def clean_phone_number(self):
        return validate_phone_number(self.cleaned_data.get('phone_number'))

    def clean_business_phone_number(self):
        value = self.cleaned_data.get('business_phone_number')
        if not value:
            return value
        return validate_phone_number(value, field_name='Business phone')

    def clean_email(self):
        return validate_email_address(self.cleaned_data.get('email'), required=False)


class ProfileCompletionForm(RegistrationForm):
    """Same registration fields, used after an invited member logs in."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['phone_number'].widget.attrs['readonly'] = True
        self.fields['profile_pic'].required = not bool(self.instance and self.instance.profile_pic)

    def clean_phone_number(self):
        return self.instance.phone_number

    def clean_profile_pic(self):
        pic = self.cleaned_data.get('profile_pic')
        if not pic and not (self.instance and self.instance.profile_pic):
            raise forms.ValidationError('Profile photo is required to complete your registration.')
        return pic or (self.instance.profile_pic if self.instance else None)


class AccountEditForm(ProfileCompletionForm):
    """Logged-in members editing their own account / owner profile."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_pic'].required = False

    def clean_profile_pic(self):
        return self.cleaned_data.get('profile_pic') or (self.instance.profile_pic if self.instance else None)


class PasswordLoginForm(forms.Form):
    phone_number = forms.CharField(max_length=150, min_length=1)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_phone_number(self):
        raw = (self.cleaned_data.get('phone_number') or '').strip()
        if not raw:
            raise forms.ValidationError('Enter your mobile number or username.')
        if raw.isdigit():
            return validate_phone_number(raw)
        return raw


class SetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    confirm_password = forms.CharField(widget=forms.PasswordInput, min_length=8)

    def clean_password(self):
        return validate_password_strength(self.cleaned_data.get('password'))

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm = cleaned.get('confirm_password')
        if password and confirm and password != confirm:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned

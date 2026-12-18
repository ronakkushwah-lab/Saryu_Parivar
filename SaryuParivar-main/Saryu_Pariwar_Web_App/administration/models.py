# Python Imports
import string
import random
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.contrib.auth.models import AbstractUser, BaseUserManager

# Local Imports
from .mixins import FileDeleteMixin
from .utils import generate_otp_code

class DateFields(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


def validate_phone_number(value):
    if not isinstance(value, int):
        raise ValidationError('Phone must be an integer.')
    if len(str(abs(value))) != 10:
        raise ValidationError('Phone number must be exactly 10 digits.')


class CustomUserManager(BaseUserManager):
    def create_user(self, username, email=None, password=None, **extra_fields):
        if not username:
            raise ValueError("The Username field must be set")
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)

        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(username, email, password, **extra_fields)


class CustomUser(AbstractUser):
    # head_of_the_family_name = models.CharField(max_length=200)
    first_name = models.CharField(max_length=200, null=True)
    last_name = models.CharField(max_length=200, null=True)
    father_name = models.CharField(max_length=200, null=True)
    # mother_name = models.CharField(max_length=200)
    # date_of_birth = models.DateField()
    # time_of_birth = models.TimeField(blank=True, null=True)
    # blood_group = models.CharField(max_length=5, blank=True, null=True)
    # gotra = models.CharField(max_length=100, blank=True, null=True)
    native_village = models.CharField(max_length=500, blank=True, null=True)
    district = models.CharField(max_length=500, null=True)
    tehsil = models.CharField(max_length=500, blank=True, null=True)
    current_address =  models.TextField(null=True)
    phone_number = models.CharField(max_length=10, unique=True, null=True)
    business_address = models.TextField(blank=True, null=True)
    business_phone_number = models.CharField(max_length=10, blank=True, null=True)
    profile_pic = models.ImageField(upload_to='user_profile_pics', null=True)
    referred_by = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='referrals',
    )
    is_profile_complete = models.BooleanField(default=True)
    invite_token = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    can_manage_users = models.BooleanField(default=False, verbose_name='Manage Members & Bulk Upload')
    can_manage_matrimonial = models.BooleanField(default=False, verbose_name='Manage Matrimonial Profiles')
    can_manage_newspaper = models.BooleanField(default=False, verbose_name='Manage Newspaper & Articles')
    can_manage_content = models.BooleanField(default=False, verbose_name='Manage Events, Gallery & Banners')
    can_manage_jobs = models.BooleanField(default=False, verbose_name='Manage Jobs')
    can_view_directory_pii = models.BooleanField(default=False, verbose_name='View Directory Contact & Address (PII)')

    objects = CustomUserManager()

    def ensure_invite_token(self):
        if not self.invite_token:
            self.invite_token = uuid.uuid4()

    @property
    def can_see_directory_pii(self):
        return bool(self.is_superuser or self.is_staff or self.can_view_directory_pii)

    @property
    def has_manage_access(self):
        return bool(
            self.is_superuser
            or self.is_staff
            or self.can_manage_users
            or self.can_manage_matrimonial
            or self.can_manage_newspaper
            or self.can_manage_content
            or self.can_manage_jobs
        )

    def has_manage_perm(self, perm_name):
        return bool(self.is_superuser or self.is_staff or getattr(self, perm_name, False))

    def __str__(self):
        return self.show_username()
    
    def show_username(self):
        return f'{self.first_name} {self.last_name}' if self.first_name and self.last_name else self.username
    
    def generate_unique_username(self):
        username_base = f"{self.first_name.lower()}_{self.phone_number}"
        username = username_base
        
        while CustomUser.objects.filter(username=username).exists():
            random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
            username = f"{username_base}_{random_suffix}"

        return username
    
    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.generate_unique_username()
        super().save(*args, **kwargs)


class UserOTP(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_expired(self):
        return timezone.now() > self.expires_at

    @staticmethod
    def generate_otp(user):
        otp_code = '123456'
        expires_at = timezone.now() + timezone.timedelta(minutes=5)
        otp = UserOTP.objects.create(
            user=user,
            otp_code=otp_code,
            expires_at=expires_at
        )
        return otp


class SamajGallery(DateFields):
    title = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='samaj_gallery')
    remarks = models.CharField(max_length=200, blank=True, null=True)
    
    class Meta:
        verbose_name = 'Samaj Gallery'
        verbose_name_plural = 'Samaj Gallery'

    def __str__(self):
        return self.title

    # def save(self, *args, **kwargs):
    #     if not self.title:
    #         self.title = f'Image {self.pk}'
    #     super().save(*args, **kwargs)


class SamajEvent(DateFields):
    title = models.CharField(max_length=100)
    date_of_event = models.DateField()
    remarks = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        verbose_name = 'Samaj Event'
        verbose_name_plural = 'Samaj Events'

    def __str__(self):
        return self.title
    

class Promotion(DateFields):
    banner = models.ImageField(upload_to='promotions')
    advertiser_name = models.CharField(max_length=500)
    advertiser_email = models.EmailField(blank=True, null=True)
    advertiser_phone = models.CharField(max_length=10, blank=True, null=True)
    expires_at = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Promotions'
        verbose_name_plural = 'Promotions'

    def __str__(self):
        return self.advertiser_name


class Testimonial(DateFields):
    made_by = models.CharField(max_length=500)
    testimony = models.TextField()
    image = models.ImageField(upload_to='testimony_images')

    class Meta:
        verbose_name = 'Testimonials'
        verbose_name_plural = 'Testimonials'

    def __str__(self):
        return self.made_by


class AppRelease(DateFields):
    """Tracks Android APK releases for in-app update prompts."""

    version_code = models.PositiveIntegerField(
        unique=True,
        help_text='Must match Android versionCode in build.gradle (e.g. 1, 2, 3).',
    )
    version_name = models.CharField(
        max_length=50,
        help_text='Human-readable version (e.g. 1.0, 1.1).',
    )
    apk_url = models.URLField(
        max_length=500,
        help_text='Direct HTTPS download link to the signed .apk (e.g. GitHub Release or S3).',
    )
    release_notes = models.TextField(blank=True, default='')
    force_update = models.BooleanField(
        default=False,
        help_text='If checked, users cannot dismiss the update prompt.',
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Android App Release'
        verbose_name_plural = 'Android App Releases'
        ordering = ['-version_code']

    def __str__(self):
        return f'v{self.version_name} (code {self.version_code})'

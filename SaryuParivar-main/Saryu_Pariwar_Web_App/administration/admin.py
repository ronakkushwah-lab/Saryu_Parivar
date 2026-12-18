import datetime
from . import models
from .bulk_users import CSV_COLUMNS, register_from_csv, register_member
from django import forms
from django.contrib import admin
from django.contrib.auth.models import Group
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.html import format_html


class ClientAdminMixin:
    """Grants full CRUD inside Django Admin to Client Admins (is_staff=True)."""

    def _is_staff_user(self, request):
        return bool(request.user and request.user.is_active and (request.user.is_staff or request.user.is_superuser))

    def has_module_permission(self, request):
        return self._is_staff_user(request)

    def has_view_permission(self, request, obj=None):
        return self._is_staff_user(request)

    def has_add_permission(self, request):
        return self._is_staff_user(request)

    def has_change_permission(self, request, obj=None):
        return self._is_staff_user(request)

    def has_delete_permission(self, request, obj=None):
        return self._is_staff_user(request)


class ReferralFilter(admin.SimpleListFilter):
    title = 'referral'
    parameter_name = 'referral'

    def lookups(self, request, model_admin):
        return (
            ('referred', 'Referred by a member'),
            ('not_referred', 'Not referred'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'referred':
            return queryset.filter(referred_by__isnull=False)
        if self.value() == 'not_referred':
            return queryset.filter(referred_by__isnull=True)
        return queryset


class AdminMemberForm(forms.ModelForm):
    class Meta:
        model = models.CustomUser
        fields = (
            'first_name',
            'last_name',
            'father_name',
            'native_village',
            'district',
            'tehsil',
            'current_address',
            'phone_number',
            'business_address',
            'business_phone_number',
            'profile_pic',
            'referred_by',
            'is_profile_complete',
        )

    set_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(render_value=False),
        label='Set / Reset Password',
        help_text='Optional: set or update password (needed for Client Admin login).',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['phone_number'].required = False
        self.fields['is_profile_complete'].help_text = (
            'Turn this off when you only have a name and phone. '
            'The member will complete the remaining details on first login.'
        )
        for name in (
            'last_name', 'father_name', 'native_village', 'district', 'tehsil',
            'current_address', 'business_address', 'business_phone_number',
            'profile_pic', 'referred_by', 'username',
        ):
            if name in self.fields:
                self.fields[name].required = False
        if 'is_staff' in self.fields:
            self.fields['is_staff'].label = 'Client Admin (Staff Access)'
            self.fields['is_staff'].help_text = 'Allow this user to log into /admin/ (cannot manage Admins or App Releases).'

    def clean_phone_number(self):
        raw = (self.cleaned_data.get('phone_number') or '').strip()
        is_admin = bool(self.data.get('is_staff') or (self.instance.pk and (self.instance.is_staff or self.instance.is_superuser)))
        if not raw:
            if is_admin:
                return None
            raise forms.ValidationError('Enter a 10-digit mobile number.')
        phone = ''.join(ch for ch in raw if ch.isdigit())
        if len(phone) != 10:
            raise forms.ValidationError('Enter a 10-digit mobile number.')
        existing = models.CustomUser.objects.filter(phone_number=phone)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError('This mobile number is already registered.')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        if not user.username:
            user.username = user.generate_unique_username()
        pwd = (self.cleaned_data.get('set_password') or '').strip()
        if pwd:
            user.set_password(pwd)
        elif not user.pk:
            user.set_unusable_password()
        if not user.pk:
            user.ensure_invite_token()
        if commit:
            user.save()
            self.save_m2m()
        return user


class UserAdmin(ClientAdminMixin, admin.ModelAdmin):
    form = AdminMemberForm
    change_list_template = 'admin/customuser_change_list.html'
    list_display = ('id', 'show_name', 'role_badge', 'phone_number', 'referrer', 'is_profile_complete', 'date_joined')
    list_display_links = ('id', 'show_name')
    list_filter = (ReferralFilter, 'is_profile_complete')
    search_fields = (
        'id',
        'first_name',
        'last_name',
        'phone_number',
        'username',
        'invite_token',
        'referred_by__id',
        'referred_by__first_name',
        'referred_by__last_name',
        'referred_by__phone_number',
    )
    list_select_related = ('referred_by',)
    raw_id_fields = ('referred_by',)
    ordering = ('-date_joined',)
    fields = (
        'id',
        'first_name',
        'last_name',
        'father_name',
        'native_village',
        'district',
        'tehsil',
        'current_address',
        'phone_number',
        'business_address',
        'business_phone_number',
        'profile_pic',
        'referred_by',
        'referrals_summary',
        'is_profile_complete',
        'can_manage_users',
        'can_manage_matrimonial',
        'can_manage_newspaper',
        'can_manage_content',
        'can_manage_jobs',
        'can_view_directory_pii',
        'invite_token',
    )

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                'bulk-register/',
                self.admin_site.admin_view(self.bulk_register_view),
                name='administration_customuser_bulk_register',
            ),
        ]
        return custom + urls

    def bulk_register_view(self, request):
        result = None
        error = None
        if request.method == 'POST' and request.POST.get('mode') == 'one':
            try:
                user = register_member(
                    request.POST.get('name', ''),
                    request.POST.get('phone_number', ''),
                    details=request.POST,
                )
            except ValueError as exc:
                error = str(exc)
            else:
                return redirect('admin:administration_customuser_change', user.pk)
        elif request.method == 'POST' and request.FILES.get('csv_file'):
            try:
                created, errors = register_from_csv(request.FILES['csv_file'])
            except (ValueError, UnicodeDecodeError) as exc:
                error = 'Upload a UTF-8 CSV file. ' + str(exc)
            else:
                result = {'created': created, 'errors': errors}
        elif request.method == 'POST':
            error = 'Choose a CSV file to upload.'

        context = {
            **self.admin_site.each_context(request),
            'title': 'Bulk register members',
            'opts': self.model._meta,
            'columns': CSV_COLUMNS,
            'result': result,
            'error': error,
        }
        return render(request, 'admin/bulk_register.html', context)

    def lookup_allowed(self, lookup, value):
        if lookup == 'referred_by__id__exact':
            return True
        return super().lookup_allowed(lookup, value)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(is_superuser=False, is_staff=False)
        return qs

    def get_fields(self, request, obj=None):
        fields = list(super().get_fields(request, obj))
        if obj is None:
            for f in ('id', 'referrals_summary'):
                if f in fields:
                    fields.remove(f)
        if request.user.is_superuser:
            for extra in ('username', 'set_password', 'is_staff', 'is_active'):
                if extra not in fields:
                    fields.append(extra)
        return fields

    def get_readonly_fields(self, request, obj=None):
        readonly = ['invite_token', 'referrals_summary']
        if obj is not None:
            readonly.insert(0, 'id')
        return readonly

    @admin.display(description='People Referred')
    def referrals_summary(self, obj):
        if not obj or not obj.pk:
            return '—'
        count = obj.referrals.count()
        if count == 0:
            return '0 members referred'
        return format_html(
            '<span style="font-weight:600;color:#1E242B;margin-right:10px;">{} member(s) referred</span>'
            '<a href="/admin/administration/customuser/?referred_by__id__exact={}" class="btn btn-xs btn-primary" style="border-radius:999px;padding:3px 12px;font-weight:600;">View Referred Members &rarr;</a>',
            count,
            obj.pk,
        )

    def has_change_permission(self, request, obj=None):
        if obj is not None and (obj.is_superuser or obj.is_staff) and not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj is not None and (obj.is_superuser or obj.is_staff) and not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)

    @admin.display(description='Role')
    def role_badge(self, obj):
        if obj.is_superuser:
            return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#F3E8FF;color:#7E22CE;border:1px solid #D8B4FE;">Super Admin</span>')
        if obj.is_staff:
            return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#FFF1E6;color:#C8520E;border:1px solid #F3B37E;">Client Admin</span>')
        return format_html('<span style="color:#64748B;font-size:12px;">Member</span>')

    @admin.display(description='Name', ordering='first_name')
    def show_name(self, obj):
        return obj.show_username()

    @admin.display(description='Referred by', ordering='referred_by')
    def referrer(self, obj):
        if not obj.referred_by_id:
            return '—'
        return f'{obj.referred_by.show_username()} (ID {obj.referred_by_id})'

class SamajEventForm(forms.ModelForm):
    class Meta:
        model = models.SamajEvent
        fields = '__all__'
        widgets = {
            'date_of_event': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }

    def clean_date_of_event(self):
        date_of_event = self.cleaned_data.get('date_of_event')
        if isinstance(date_of_event, str):
            date_of_event = datetime.datetime.strptime(date_of_event, '%Y-%m-%dT%H:%M')
        return date_of_event

class SamajEventAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('date_badge', 'title', 'date_of_event', 'status_badge', 'remarks_preview', 'created_at')
    list_display_links = ('date_badge', 'title')
    search_fields = ('title', 'remarks')
    list_filter = ('date_of_event',)
    ordering = ('-date_of_event',)
    fields = ('title', 'date_of_event', 'remarks', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Date')
    def date_badge(self, obj):
        if not obj.date_of_event:
            return '-'
        d = obj.date_of_event.date() if hasattr(obj.date_of_event, 'date') else obj.date_of_event
        return format_html(
            '<span style="display:inline-flex;flex-direction:column;align-items:center;justify-content:center;min-width:48px;padding:4px 8px;border-radius:10px;background:#EA6A1A;color:#fff;font-weight:700;line-height:1.1;">'
            '<span style="font-size:10px;text-transform:uppercase;">{}</span>'
            '<span style="font-size:14px;">{}</span>'
            '</span>',
            d.strftime('%b'),
            d.strftime('%d'),
        )

    @admin.display(description='Status')
    def status_badge(self, obj):
        if not obj.date_of_event:
            return '-'
        d = obj.date_of_event.date() if hasattr(obj.date_of_event, 'date') else obj.date_of_event
        if d >= datetime.date.today():
            return format_html(
                '<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#ECFDF5;color:#059669;border:1px solid #A7F3D0;">Upcoming</span>'
            )
        return format_html(
            '<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#F1F5F9;color:#64748B;border:1px solid #CBD5E1;">Past</span>'
        )

    @admin.display(description='Remarks')
    def remarks_preview(self, obj):
        if not obj.remarks:
            return format_html('<span style="color:#94A3B8;font-size:12px;">—</span>')
        text = obj.remarks[:65] + ('…' if len(obj.remarks) > 65 else '')
        return text


class SamajGalleryAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('image_preview', 'title', 'remarks_preview', 'created_at')
    list_display_links = ('image_preview', 'title')
    search_fields = ('title', 'remarks')
    ordering = ('-created_at',)
    fields = ('title', 'image', 'image_preview', 'remarks', 'created_at', 'updated_at')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')

    @admin.display(description='Image')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'inline-flex\';" style="width:76px;height:52px;object-fit:cover;border-radius:10px;border:1px solid #E8DFD6;box-shadow:0 2px 6px rgba(0,0,0,0.06);" />'
                '<span style="display:none;align-items:center;justify-content:center;width:76px;height:52px;border-radius:10px;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:11px;font-weight:600;"><i class="fas fa-image mr-1"></i>No File</span>',
                obj.image.url,
            )
        return format_html(
            '<span style="display:inline-flex;align-items:center;justify-content:center;width:76px;height:52px;border-radius:10px;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:11px;font-weight:600;"><i class="fas fa-image mr-1"></i>No File</span>'
        )

    @admin.display(description='Remarks')
    def remarks_preview(self, obj):
        if not obj.remarks:
            return format_html('<span style="color:#94A3B8;font-size:12px;">—</span>')
        return obj.remarks[:65] + ('…' if len(obj.remarks) > 65 else '')


class TestimonialAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('avatar_preview', 'made_by', 'testimony_preview', 'created_at')
    list_display_links = ('avatar_preview', 'made_by')
    search_fields = ('made_by', 'testimony')
    ordering = ('-created_at',)
    fields = ('made_by', 'image', 'avatar_preview', 'testimony', 'created_at', 'updated_at')
    readonly_fields = ('avatar_preview', 'created_at', 'updated_at')

    @admin.display(description='Photo')
    def avatar_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'inline-flex\';" style="width:48px;height:48px;object-fit:cover;border-radius:50%;border:1px solid #E8DFD6;" />'
                '<span style="display:none;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:12px;font-weight:700;"><i class="fas fa-user"></i></span>',
                obj.image.url,
            )
        return format_html(
            '<span style="display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:12px;font-weight:700;"><i class="fas fa-user"></i></span>'
        )

    @admin.display(description='Testimony')
    def testimony_preview(self, obj):
        if not obj.testimony:
            return '—'
        return obj.testimony[:80] + ('…' if len(obj.testimony) > 80 else '')

class AppReleaseAdmin(admin.ModelAdmin):
    list_display = ('version_name', 'version_code', 'force_update', 'is_active', 'created_at')
    list_filter = ('is_active', 'force_update')
    ordering = ('-version_code',)
    readonly_fields = ('created_at', 'updated_at')

    def has_module_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_add_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)


class PromotionAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('banner_preview', 'advertiser_name', 'advertiser_phone', 'advertiser_email', 'status_badge', 'expires_at', 'created_at')
    list_display_links = ('banner_preview', 'advertiser_name')
    search_fields = ('advertiser_name', 'advertiser_phone', 'advertiser_email')
    list_filter = ('expires_at',)
    ordering = ('-created_at',)
    fields = ('advertiser_name', 'banner', 'banner_preview', 'advertiser_phone', 'advertiser_email', 'expires_at', 'created_at', 'updated_at')
    readonly_fields = ('banner_preview', 'created_at', 'updated_at')

    @admin.display(description='Banner')
    def banner_preview(self, obj):
        if obj.banner:
            return format_html(
                '<img src="{}" alt="" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'inline-flex\';" style="width:92px;height:50px;object-fit:cover;border-radius:10px;border:1px solid #E8DFD6;box-shadow:0 2px 6px rgba(0,0,0,0.06);" />'
                '<span style="display:none;align-items:center;justify-content:center;width:92px;height:50px;border-radius:10px;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:11px;font-weight:600;"><i class="fas fa-image mr-1"></i>No File</span>',
                obj.banner.url,
            )
        return format_html(
            '<span style="display:inline-flex;align-items:center;justify-content:center;width:92px;height:50px;border-radius:10px;background:#FFF3EB;color:#C8520E;border:1px dashed #F3B37E;font-size:11px;font-weight:600;"><i class="fas fa-image mr-1"></i>No File</span>'
        )

    @admin.display(description='Status')
    def status_badge(self, obj):
        if obj.expires_at and obj.expires_at < datetime.date.today():
            return format_html(
                '<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#FEF2F2;color:#DC2626;border:1px solid #FECACA;">Expired</span>'
            )
        return format_html(
            '<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#ECFDF5;color:#059669;border:1px solid #A7F3D0;">Active</span>'
        )


admin.site.unregister(Group)
admin.site.register(models.CustomUser, UserAdmin)
admin.site.register(models.SamajGallery, SamajGalleryAdmin)
admin.site.register(models.SamajEvent, SamajEventAdmin)
# admin.site.register(models.UserOTP)
admin.site.register(models.Promotion, PromotionAdmin)
admin.site.register(models.Testimonial, TestimonialAdmin)
admin.site.register(models.AppRelease, AppReleaseAdmin)
# admin.site.register(UserOTP)
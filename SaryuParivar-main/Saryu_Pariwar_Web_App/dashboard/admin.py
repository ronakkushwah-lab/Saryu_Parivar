from . import models
from administration.admin import ClientAdminMixin
from django.contrib import admin
from django.utils.html import format_html

class CandidateProfileAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('photo_preview', 'candidate_name', 'gender_badge', 'age', 'gotra', 'city', 'phone_number', 'manglik_badge')
    list_display_links = ('photo_preview', 'candidate_name')
    search_fields = ('candidate_name', 'father_name', 'city', 'gotra', 'phone_number', 'education')
    list_filter = ('gender', 'is_manglik', 'gotra')
    list_per_page = 25
    ordering = ('-created_at',)
    fields = ('user', 'candidate_name', 'gender', 'color', 'height', 'education', 'occupation', 'annual_income', 'father_name', 'date_of_birth', 'time_of_birth', 'birth_place', 'gotra', 'is_manglik', 'city', 'current_address', 'phone_number', 'whatsapp_phone_number', 'marriage_profile_pic')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        if obj.marriage_profile_pic:
            return format_html(
                '<img src="{}" alt="" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'inline-flex\';" style="width:42px;height:42px;object-fit:cover;border-radius:50%;border:1px solid #E8DFD6;" />'
                '<span style="display:none;align-items:center;justify-content:center;width:42px;height:42px;border-radius:50%;background:#FFF3EB;color:#C8520E;font-weight:700;font-size:13px;">{}</span>',
                obj.marriage_profile_pic.url,
                (obj.candidate_name or 'S')[:1].upper(),
            )
        return format_html(
            '<span style="display:inline-flex;align-items:center;justify-content:center;width:42px;height:42px;border-radius:50%;background:#FFF3EB;color:#C8520E;font-weight:700;font-size:13px;">{}</span>',
            (obj.candidate_name or 'S')[:1].upper(),
        )

    @admin.display(description='Gender')
    def gender_badge(self, obj):
        if obj.gender == 'Female':
            return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#FCE7F3;color:#BE185D;border:1px solid #FBCFE8;">Female</span>')
        return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#EFF6FF;color:#1D4ED8;border:1px solid #BFDBFE;">Male</span>')

    @admin.display(description='Manglik')
    def manglik_badge(self, obj):
        if obj.is_manglik:
            return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#FFFBEB;color:#B45309;border:1px solid #FDE68A;">Yes</span>')
        return format_html('<span style="color:#94A3B8;font-size:12px;">No</span>')

admin.site.register(models.CandidateProfile, CandidateProfileAdmin)
# admin.site.register(models.MarriageProfile)


class CommunityNewspaperAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'edition_name', 'edition_date', 'featured_badge', 'pdf_badge', 'pages_count')
    list_filter = ('is_featured', 'edition_date')
    search_fields = ('title', 'edition_name', 'description')
    ordering = ('-edition_date',)

    @admin.display(description='Featured')
    def featured_badge(self, obj):
        if obj.is_featured:
            return format_html('<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#FFF1E6;color:#D9530F;border:1px solid #F3B37E;">Featured</span>')
        return format_html('<span style="color:#94A3B8;font-size:12px;">—</span>')

    @admin.display(description='PDF')
    def pdf_badge(self, obj):
        if obj.pdf_file or obj.external_url:
            return format_html('<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#ECFDF5;color:#059669;border:1px solid #A7F3D0;">Available</span>')
        return format_html('<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:#FEF2F2;color:#DC2626;border:1px solid #FECACA;">Missing</span>')

admin.site.register(models.CommunityNewspaper, CommunityNewspaperAdmin)


class ArticleRequestImageInline(admin.TabularInline):
    model = models.ArticleRequestImage
    extra = 0


class ArticleRequestCommentInline(admin.TabularInline):
    model = models.ArticleRequestComment
    extra = 1
    fields = ('author', 'message', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(models.ArticleRequest)
class ArticleRequestAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('topic', 'author', 'status_badge', 'pictures_count', 'created_at')
    list_filter = ('status',)
    search_fields = ('topic', 'details', 'author__first_name', 'author__phone_number')
    readonly_fields = ('author', 'topic', 'details', 'created_at')
    inlines = [ArticleRequestImageInline, ArticleRequestCommentInline]

    @admin.display(description='Status')
    def status_badge(self, obj):
        styles = {
            'pending': ('#FFFBEB', '#B45309', '#FDE68A'),
            'question': ('#EFF6FF', '#1D4ED8', '#BFDBFE'),
            'accepted': ('#ECFDF5', '#059669', '#A7F3D0'),
            'declined': ('#FEF2F2', '#DC2626', '#FECACA'),
        }
        bg, fg, bd = styles.get(obj.status, ('#F1F5F9', '#475569', '#CBD5E1'))
        return format_html(
            '<span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:{};color:{};border:1px solid {};">{}</span>',
            bg, fg, bd, obj.get_status_display(),
        )

    @admin.display(description='Photos')
    def pictures_count(self, obj):
        return obj.pictures.count()

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in instances:
            if isinstance(obj, models.ArticleRequestComment) and not obj.author_id:
                obj.author = request.user
            obj.save()
        formset.save_m2m()


class JobQuestionInline(admin.TabularInline):
    model = models.JobQuestion
    extra = 0


@admin.register(models.JobVacancy)
class JobVacancyAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('role', 'category', 'openings', 'organisation', 'location', 'job_type_badge', 'salary_range', 'poster', 'applications_count', 'status_badge', 'created_at')
    list_filter = ('is_open', 'job_type', 'category')
    search_fields = ('role', 'location', 'organisation', 'category')
    inlines = [JobQuestionInline]

    @admin.display(description='Job Type')
    def job_type_badge(self, obj):
        return format_html(
            '<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:600;background:#FFF1E6;color:#C8520E;border:1px solid #F3B37E;white-space:nowrap;">{}</span>',
            obj.job_type,
        )

    @admin.display(description='Status')
    def status_badge(self, obj):
        if obj.is_open:
            return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#ECFDF5;color:#059669;border:1px solid #A7F3D0;">Open</span>')
        return format_html('<span style="display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;background:#F1F5F9;color:#64748B;border:1px solid #CBD5E1;">Closed</span>')

    @admin.display(description='Applications')
    def applications_count(self, obj):
        return obj.applications.count()


@admin.register(models.JobApplication)
class JobApplicationAdmin(ClientAdminMixin, admin.ModelAdmin):
    list_display = ('vacancy', 'applicant_name', 'applicant_phone', 'total_experience', 'expected_salary', 'notice_period', 'created_at')
    list_filter = ('vacancy', 'notice_period')
    search_fields = ('vacancy__role', 'full_legal_name', 'contact_number', 'applicant__first_name', 'applicant__phone_number', 'academics')

    @admin.display(description='Applicant')
    def applicant_name(self, obj):
        return obj.full_legal_name or obj.applicant.show_username()

    @admin.display(description='Phone')
    def applicant_phone(self, obj):
        return obj.contact_number or obj.applicant.phone_number or '—'


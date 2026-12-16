from . import models
from django.contrib import admin
from django.utils.html import format_html

class CandidateProfileAdmin(admin.ModelAdmin):
    fields = ('user', 'candidate_name', 'gender', 'color', 'height', 'education', 'occupation', 'annual_income', 'father_name', 'date_of_birth', 'time_of_birth', 'birth_place', 'gotra', 'city', 'current_address', 'phone_number', 'whatsapp_phone_number', 'marriage_profile_pic')
    # readonly_fields = ('user', 'candidate_name', 'gender', 'color', 'height', 'education', 'occupation', 'annual_income', 'father_name', 'date_of_birth', 'time_of_birth', 'birth_place', 'gotra', 'city', 'current_address', 'phone_number', 'whatsapp_phone_number', 'marriage_profile_pic')

admin.site.register(models.CandidateProfile, CandidateProfileAdmin)
# admin.site.register(models.MarriageProfile)


class CommunityNewspaperAdmin(admin.ModelAdmin):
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
class ArticleRequestAdmin(admin.ModelAdmin):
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
class JobVacancyAdmin(admin.ModelAdmin):
    list_display = ('role', 'organisation', 'location', 'job_type', 'poster', 'applications_count', 'is_open', 'created_at')
    list_filter = ('is_open', 'job_type')
    search_fields = ('role', 'location', 'organisation')
    inlines = [JobQuestionInline]

    @admin.display(description='Applications')
    def applications_count(self, obj):
        return obj.applications.count()


@admin.register(models.JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('vacancy', 'applicant', 'created_at')
    search_fields = ('vacancy__role', 'applicant__first_name', 'applicant__phone_number')


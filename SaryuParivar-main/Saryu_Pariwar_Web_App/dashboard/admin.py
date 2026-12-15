from . import models
from django.contrib import admin

class CandidateProfileAdmin(admin.ModelAdmin):
    fields = ('user', 'candidate_name', 'gender', 'color', 'height', 'education', 'occupation', 'annual_income', 'father_name', 'date_of_birth', 'time_of_birth', 'birth_place', 'gotra', 'city', 'current_address', 'phone_number', 'whatsapp_phone_number', 'marriage_profile_pic')
    # readonly_fields = ('user', 'candidate_name', 'gender', 'color', 'height', 'education', 'occupation', 'annual_income', 'father_name', 'date_of_birth', 'time_of_birth', 'birth_place', 'gotra', 'city', 'current_address', 'phone_number', 'whatsapp_phone_number', 'marriage_profile_pic')

admin.site.register(models.CandidateProfile, CandidateProfileAdmin)
# admin.site.register(models.MarriageProfile)


class CommunityNewspaperAdmin(admin.ModelAdmin):
    list_display = ('title', 'edition_name', 'edition_date', 'is_featured', 'pages_count')
    list_filter = ('is_featured', 'edition_date')
    search_fields = ('title', 'edition_name', 'description')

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
    list_display = ('topic', 'author', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('topic', 'details', 'author__first_name', 'author__phone_number')
    readonly_fields = ('author', 'topic', 'details', 'created_at')
    inlines = [ArticleRequestImageInline, ArticleRequestCommentInline]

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


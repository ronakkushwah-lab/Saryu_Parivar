from django import template
from administration.models import CustomUser
from dashboard.models import CandidateProfile, JobVacancy, ArticleRequest

register = template.Library()


@register.simple_tag
def get_admin_stats():
    return {
        'total_users': CustomUser.objects.filter(is_superuser=False, is_staff=False).count(),
        'total_candidates': CandidateProfile.objects.count(),
        'open_jobs': JobVacancy.objects.filter(is_open=True).count(),
        'pending_articles': ArticleRequest.objects.filter(status='pending').count(),
    }

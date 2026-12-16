# Python Imports
from django.urls import path
from django.contrib.auth.decorators import login_required

# Local Imports
from . import views
from . import manage_views
from administration.views import onboarding

urlpatterns = [
    path('', login_required(views.dashboard_home), name='dashboard_home'),
    path('onboarding/', login_required(onboarding), name='onboarding'),
    path('home/', login_required(views.dashboard_home), name='home'),
    path('matrimonial/', login_required(views.all_profiles), name='all_profiles'),
    path('my_profile/', login_required(views.profile_create_edit), name='profile'),
    path('newspaper/', login_required(views.newspaper_view), name='newspaper'),
    path('directory/', login_required(views.directory_view), name='directory'),
    path('jobs/', login_required(views.jobs_view), name='jobs'),
    path('jobs/new/', login_required(views.job_create), name='job_create'),
    path('jobs/<int:vacancy_id>/', login_required(views.job_detail), name='job_detail'),
    path('jobs/<int:vacancy_id>/apply/', login_required(views.job_apply), name='job_apply'),
    path('jobs/<int:vacancy_id>/applicants/', login_required(views.job_applicants), name='job_applicants'),

    # Client Admin Management Portal (inside User Portal UI)
    path('manage/', login_required(manage_views.manage_home), name='manage_home'),
    path('manage/users/', login_required(manage_views.manage_users), name='manage_users'),
    path('manage/matrimonial/', login_required(manage_views.manage_matrimonial), name='manage_matrimonial'),
    path('manage/newspaper/', login_required(manage_views.manage_newspaper), name='manage_newspaper'),
    path('manage/content/', login_required(manage_views.manage_content), name='manage_content'),
    path('manage/jobs/', login_required(manage_views.manage_jobs), name='manage_jobs'),
]

# Python Imports
from django.urls import path
from django.contrib.auth.decorators import login_required

# Local Imports
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('about/', views.about_us, name='about_us'),
    path('invite/<uuid:token>/', views.invite_login, name='invite_login'),
    path('complete-profile/', login_required(views.complete_profile), name='complete_profile'),
    path('account/', login_required(views.edit_account), name='edit_account'),
    path('login-password/', views.login_with_password, name='login_with_password'),
    path('send_otp/', views.send_otp, name='send_otp'),
    path('verify_otp/', views.verify_otp, name='verify_otp'),
    path('set-password/', views.set_password, name='set_password'),
    path('logout/', login_required(views.logout_user), name='logout_user'),
    path('app-version/', views.app_version, name='app_version'),
]

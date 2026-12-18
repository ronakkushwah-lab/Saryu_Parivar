# Python Imports
import json
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import ValidationError
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.timezone import now
from django.views.decorators.http import require_POST

# Local Imports
from . import models
from .forms import (
    AccountEditForm,
    OnboardingForm,
    PasswordLoginForm,
    ProfileCompletionForm,
    SetPasswordForm,
)
from .validators import validate_phone_number


HOME_SLIDES = [
    {'title': 'सरयूपारीण परिवार', 'image': '/media/1Family.jpg'},
    {'title': 'वैवाहिक परिचय', 'image': '/media/2Mate.jpg'},
    {'title': 'परिवार निर्देशिका', 'image': '/media/3Directory.jpg'},
    {'title': 'रोजगार', 'image': '/media/4Job.jpg'},
    {'title': 'समाज अपडेट', 'image': '/media/5Update.jpg'},
]


def _public_home_context():
    samaj_gallery_images = models.SamajGallery.objects.all()
    promotions = models.Promotion.objects.filter(
        Q(expires_at__gte=now().date()) | Q(expires_at__isnull=True)
    )
    testimonials = models.Testimonial.objects.all().order_by('-updated_at')[:4]
    samaj_event_objs = models.SamajEvent.objects.filter(
        date_of_event__gte=now().date()
    ).order_by('date_of_event')
    samaj_events = [
        {
            'title': samaj_event.title,
            'date_of_event': samaj_event.date_of_event.strftime('%d %b, %Y'),
            'day': samaj_event.date_of_event.strftime('%d'),
            'month_year': samaj_event.date_of_event.strftime('%b %Y'),
            'remarks': samaj_event.remarks or '',
        } for samaj_event in samaj_event_objs
    ]
    return {
        'samaj_gallery_images': samaj_gallery_images,
        'home_slides': HOME_SLIDES,
        'samaj_events': samaj_events,
        'promotions': promotions,
        'testimonials': testimonials,
    }


def _redirect_authenticated(user):
    if user.is_superuser:
        return redirect('/admin/')
    if not user.is_staff and not user.is_profile_complete:
        return redirect('complete_profile')
    return redirect('/dashboard/')


def build_referral_invite(request, new_user):
    had_token = bool(new_user.invite_token)
    new_user.ensure_invite_token()
    if not had_token and new_user.invite_token:
        new_user.save(update_fields=['invite_token'])
    link = request.build_absolute_uri(
        reverse('invite_login', kwargs={'token': new_user.invite_token})
    )
    referrer_name = new_user.referred_by.show_username() if new_user.referred_by else 'a Saryu Parivar member'
    member_name = new_user.show_username()
    message = (
        f"Namaste {member_name}, you have been referred by {referrer_name} to join Saryu Parivar. "
        f"Open this link and log in with your mobile number to complete your profile: {link}"
    )
    whatsapp_url = f"https://wa.me/91{new_user.phone_number}?text={quote(message)}"
    return {
        'member': new_user,
        'link': link,
        'message': message,
        'whatsapp_url': whatsapp_url,
    }


def homepage(request):
    if request.user.is_authenticated:
        return _redirect_authenticated(request.user)
    if request.method == 'POST':
        messages.error(request, 'Registration is invite-only. An existing member can onboard you.')
        return redirect('/')
    return render(request, 'index.html', _public_home_context())


def invite_login(request, token):
    invited_user = get_object_or_404(models.CustomUser, invite_token=token)
    if request.user.is_authenticated:
        if request.user.pk == invited_user.pk:
            return _redirect_authenticated(request.user)
        messages.error(request, 'This invite belongs to a different member. Log out to use it.')
        return _redirect_authenticated(request.user)

    context = _public_home_context()
    context.update({
        'invite_phone': invited_user.phone_number or '',
        'referrer_name': invited_user.referred_by.show_username() if invited_user.referred_by else '',
        'invited_name': invited_user.show_username(),
    })
    return render(request, 'index.html', context)


def complete_profile(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    if request.user.is_profile_complete:
        return redirect('/dashboard/')

    if request.method == 'POST':
        form = ProfileCompletionForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_profile_complete = True
            user.save()
            messages.success(request, 'Profile completed. Welcome to Saryu Parivar.')
            return redirect('/dashboard/')
        messages.error(request, 'Please correct the highlighted fields.')
    else:
        form = ProfileCompletionForm(instance=request.user)

    return render(request, 'complete-profile.html', {
        'form': form,
        'referrer_name': request.user.referred_by.show_username() if request.user.referred_by else '',
    })


def edit_account(request):
    """Edit owner/account profile (name, address, photo) — not matrimonial biodata."""
    if request.user.is_superuser:
        return redirect('/admin/')

    if request.method == 'POST':
        form = AccountEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your account profile was updated.')
            return redirect('edit_account')
        messages.error(request, 'Please correct the highlighted fields.')
    else:
        form = AccountEditForm(instance=request.user)

    user_avatar = ''
    if getattr(request.user, 'profile_pic', None):
        try:
            user_avatar = request.user.profile_pic.url
        except Exception:
            user_avatar = ''

    return render(request, 'edit-account.html', {
        'form': form,
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'account',
    })


def onboarding(request):
    if request.user.is_superuser:
        return redirect('/admin/')

    form = OnboardingForm()
    created_invite = None
    if request.method == 'POST':
        form = OnboardingForm(request.POST, request.FILES)
        if form.is_valid():
            first_name, last_name = form.split_name()
            new_user = models.CustomUser(
                first_name=first_name,
                last_name=last_name,
                phone_number=form.cleaned_data['phone_number'],
                referred_by=request.user,
                is_profile_complete=False,
            )
            if form.cleaned_data.get('profile_pic'):
                new_user.profile_pic = form.cleaned_data['profile_pic']
            new_user.ensure_invite_token()
            new_user.set_unusable_password()
            new_user.save()
            created_invite = build_referral_invite(request, new_user)
            form = OnboardingForm()

    base_referrals = request.user.referrals.select_related('referred_by').order_by('-date_joined', '-id')
    total_referrals = base_referrals.count()
    completed_referrals = base_referrals.filter(is_profile_complete=True).count()
    pending_referrals = total_referrals - completed_referrals

    q = (request.GET.get('q') or '').strip()
    referrals_qs = base_referrals
    if q:
        referrals_qs = referrals_qs.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(phone_number__icontains=q)
        )

    page = request.GET.get('page', 1)
    paginator = Paginator(referrals_qs, 12)
    try:
        referrals_page = paginator.page(page)
    except PageNotAnInteger:
        referrals_page = paginator.page(1)
    except EmptyPage:
        referrals_page = paginator.page(paginator.num_pages)

    referrals = [
        build_referral_invite(request, person)
        for person in referrals_page.object_list
    ]
    user_avatar = request.user.profile_pic.url if request.user.profile_pic else ''
    return render(request, 'onboarding.html', {
        'form': form,
        'created_invite': created_invite,
        'referrals': referrals,
        'page_obj': referrals_page,
        'total_referrals': total_referrals,
        'completed_referrals': completed_referrals,
        'pending_referrals': pending_referrals,
        'filtered_count': paginator.count,
        'start_index': referrals_page.start_index() if paginator.count else 0,
        'end_index': referrals_page.end_index() if paginator.count else 0,
        'elided_pages': paginator.get_elided_page_range(referrals_page.number, on_each_side=1, on_ends=1),
        'ellipsis_token': paginator.ELLIPSIS,
        'search_query': q,
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'onboarding',
    })


def _parse_json_body(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except (TypeError, ValueError, json.JSONDecodeError):
        return {}


@require_POST
def login_with_password(request):
    if request.user.is_authenticated:
        return _redirect_authenticated(request.user)

    form = PasswordLoginForm(request.POST)
    if not form.is_valid():
        messages.error(request, form.errors.as_text())
        return redirect('/')

    identifier = form.cleaned_data['phone_number']
    password = form.cleaned_data['password']
    if identifier.isdigit():
        user = models.CustomUser.objects.filter(phone_number=identifier).first()
    else:
        user = models.CustomUser.objects.filter(username__iexact=identifier).first()
    if not user:
        messages.error(request, 'No account found for this mobile number or username.')
        return redirect('/')

    if user.is_superuser:
        messages.error(request, 'Super Admin must sign in at /admin/login/.')
        return redirect('/')

    if not user.has_usable_password():
        messages.info(
            request,
            'This is your first login. Please use OTP to set your password.',
        )
        return redirect('/?login=otp')

    auth_user = authenticate(request, username=user.username, password=password)
    if not auth_user:
        messages.error(request, 'Incorrect password. Use Forgot Password if needed.')
        return redirect('/')

    login(request, auth_user)
    return _redirect_authenticated(auth_user)


def send_otp(request):
    if request.user.is_authenticated:
        return _redirect_authenticated(request.user)
    if request.method != 'POST':
        return redirect('/')

    payload = _parse_json_body(request)
    phone_number = str(payload.get('phone_number') or '').strip()
    purpose = str(payload.get('purpose') or 'login').strip().lower()
    if purpose not in {'login', 'forgot', 'first'}:
        purpose = 'login'

    try:
        phone_number = validate_phone_number(phone_number)
    except ValidationError as exc:
        return JsonResponse({'success': False, 'message': '; '.join(exc.messages)}, status=400)

    user = models.CustomUser.objects.filter(phone_number=phone_number).first()
    if not user:
        return JsonResponse(
            {'success': False, 'message': 'This mobile number is not registered.'},
            status=404,
        )

    if purpose == 'forgot' and not user.has_usable_password():
        return JsonResponse(
            {
                'success': False,
                'message': 'No password is set yet. Use First-time OTP login to create one.',
            },
            status=400,
        )

    if purpose == 'first' and user.has_usable_password():
        return JsonResponse(
            {
                'success': False,
                'message': 'Password already set. Use Password login or Forgot Password.',
            },
            status=400,
        )

    otp = models.UserOTP.generate_otp(user)
    print(f'OTP for {purpose} ({phone_number}) is: {otp.otp_code}')

    return JsonResponse(
        {
            'success': True,
            'message': 'OTP sent to your registered mobile number.',
            'purpose': purpose,
        },
        status=200,
    )


def verify_otp(request):
    if request.user.is_authenticated:
        return _redirect_authenticated(request.user)
    if request.method != 'POST':
        return redirect('/')

    phone_number = str(request.POST.get('otp_phone_number') or '').strip()
    otp = str(request.POST.get('otp') or '').strip()
    purpose = str(request.POST.get('purpose') or 'login').strip().lower()
    if purpose not in {'login', 'forgot', 'first'}:
        purpose = 'login'

    try:
        phone_number = validate_phone_number(phone_number)
    except ValidationError as exc:
        messages.error(request, '; '.join(exc.messages))
        return redirect('/')

    user = models.CustomUser.objects.filter(phone_number=phone_number).first()
    if not user:
        messages.error(request, 'User not found for OTP verification.')
        return redirect('/')

    user_otp_qs = models.UserOTP.objects.filter(user=user, otp_code=otp)
    if not user_otp_qs.exists() or user_otp_qs.latest('expires_at').is_expired():
        messages.error(request, 'Invalid or expired OTP.')
        return redirect('/')

    user_otp_qs.delete()

    if purpose == 'first' and user.has_usable_password():
        messages.info(request, 'Password already set. Please login with your password.')
        return redirect('/')

    needs_password = purpose in {'forgot', 'first'} or not user.has_usable_password()
    if needs_password:
        request.session['password_setup_user_id'] = user.id
        request.session['password_setup_purpose'] = purpose
        messages.success(request, 'OTP verified. Please set your password.')
        return redirect('set_password')

    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    return _redirect_authenticated(user)


def set_password(request):
    if request.user.is_authenticated:
        return _redirect_authenticated(request.user)

    user_id = request.session.get('password_setup_user_id')
    if not user_id:
        messages.error(request, 'Please verify OTP before setting a password.')
        return redirect('/')

    user = models.CustomUser.objects.filter(id=user_id).first()
    if not user:
        request.session.pop('password_setup_user_id', None)
        messages.error(request, 'Session expired. Please try again.')
        return redirect('/')

    if request.method == 'POST':
        form = SetPasswordForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data['password'])
            user.save(update_fields=['password'])
            request.session.pop('password_setup_user_id', None)
            request.session.pop('password_setup_purpose', None)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Password saved successfully.')
            return _redirect_authenticated(user)
        messages.error(request, form.errors.as_text())
    else:
        form = SetPasswordForm()

    return render(
        request,
        'set-password.html',
        {
            'form': form,
            'phone_number': user.phone_number,
            'purpose': request.session.get('password_setup_purpose', 'login'),
        },
    )


def logout_user(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('/')


def app_version(request):
    """Return the latest active Android APK release metadata."""
    latest = models.AppRelease.objects.filter(is_active=True).order_by('-version_code').first()
    if not latest:
        return JsonResponse({'version_code': 0})
    return JsonResponse({
        'version_code': latest.version_code,
        'version_name': latest.version_name,
        'apk_url': latest.apk_url,
        'release_notes': latest.release_notes,
        'force_update': latest.force_update,
    })

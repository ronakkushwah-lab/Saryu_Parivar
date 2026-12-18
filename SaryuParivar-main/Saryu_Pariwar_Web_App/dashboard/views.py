# Python Imports
import json
from datetime import date
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q

# Local Imports
from . import models
from .forms import ProfileForm, CandidateProfileForm
from administration.models import CustomUser, SamajEvent
from .map_locations import coordinates_for
from .models import JobVacancy, JobQuestion, JobApplication, JobAnswer


def dashboard_home(request):
    """
    Main landing dashboard after user logs in.
    Presents quick stats, member status, and navigation to:
    Home, Matrimonial, Newspaper, Directory.
    """
    if request.user.is_superuser:
        return redirect('/admin/')

    user_avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''
    total_candidates = models.CandidateProfile.objects.count()
    total_members = CustomUser.objects.filter(is_superuser=False).count()
    total_newspapers = models.CommunityNewspaper.objects.count()
    has_candidate_profile = models.CandidateProfile.objects.filter(user=request.user).exists()
    user_candidate_profile = models.CandidateProfile.objects.filter(user=request.user).first()

    upcoming_events_qs = SamajEvent.objects.filter(date_of_event__gte=date.today()).order_by('date_of_event')
    latest_events = upcoming_events_qs[:3]
    upcoming_events_count = upcoming_events_qs.count()
    featured_newspaper = models.CommunityNewspaper.objects.filter(is_featured=True).first()
    if not featured_newspaper:
        featured_newspaper = models.CommunityNewspaper.objects.order_by('-edition_date').first()

    recent_candidates = models.CandidateProfile.objects.all().order_by('-created_at')[:6]
    recent_members = CustomUser.objects.filter(is_superuser=False).order_by('-id')[:4]

    context = {
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'home',
        'total_candidates': total_candidates,
        'total_members': total_members,
        'total_newspapers': total_newspapers,
        'has_candidate_profile': has_candidate_profile,
        'user_candidate_profile': user_candidate_profile,
        'latest_events': latest_events,
        'upcoming_events_count': upcoming_events_count,
        'featured_newspaper': featured_newspaper,
        'recent_candidates': recent_candidates,
        'recent_members': recent_members,
    }
    return render(request, 'dashboard.html', context)


def profile_create_edit(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    try:
        profile = models.CandidateProfile.objects.get(user=request.user)
        form = CandidateProfileForm(instance=profile)
        profile_exists = True
    except models.CandidateProfile.DoesNotExist:
        form = CandidateProfileForm()
        profile_exists = False

    if request.method == 'POST':
        form = CandidateProfileForm(request.POST, request.FILES, instance=profile if profile_exists else None)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('/dashboard/my_profile/')
        else:
            messages.error(request, form.errors)

    user_avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''

    return render(request, 'profile-new.html', {
        'form': form,
        'profile_exists': profile_exists,
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'matrimonial',
    })


def all_profiles(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    page = 1

    # Handle POST method (AJAX filter)
    if request.method == 'POST':
        page = int(request.POST.get('page_number', 1))
        gender = request.POST.get('gender')
        age_lower_limit = request.POST.get('age_lower_limit')
        age_upper_limit = request.POST.get('age_upper_limit')
        selected_cities = [c.strip() for c in request.POST.getlist('city') if c and c.strip()]
        selected_educations = [e.strip() for e in request.POST.getlist('education') if e and e.strip()]
        gotra = (request.POST.get('gotra') or '').strip()
        occupation = (request.POST.get('occupation') or '').strip()
        is_manglik = (request.POST.get('is_manglik') or '').strip()
        marital_status = (request.POST.get('marital_status') or '').strip()

        profile_objs = models.CandidateProfile.objects.all()

        if gender:
            profile_objs = profile_objs.filter(gender=gender)
        if age_lower_limit and age_lower_limit.isdigit():
            profile_objs = profile_objs.filter(age__gte=int(age_lower_limit))
        if age_upper_limit and age_upper_limit.isdigit():
            profile_objs = profile_objs.filter(age__lte=int(age_upper_limit))
        if selected_cities:
            profile_objs = profile_objs.filter(city__in=selected_cities)
        if selected_educations:
            profile_objs = profile_objs.filter(education__in=selected_educations)
        if gotra:
            profile_objs = profile_objs.filter(gotra=gotra)
        if occupation:
            profile_objs = profile_objs.filter(occupation=occupation)
        if is_manglik in ('Yes', 'No'):
            profile_objs = profile_objs.filter(is_manglik=(is_manglik == 'Yes'))
        if marital_status:
            profile_objs = profile_objs.filter(if_candidate_is_widow_widower_divorced_or_disabled=marital_status)

        if request.POST.get('count_only') == '1':
            return JsonResponse({'total_profiles': profile_objs.count()})

        profile_objs = profile_objs.order_by('-created_at')
        paginator = Paginator(profile_objs, 12)

        try:
            profiles_page = paginator.page(page)
        except PageNotAnInteger:
            profiles_page = paginator.page(1)
        except EmptyPage:
            profiles_page = paginator.page(paginator.num_pages)

        profiles = [
            {
                'id': profile.id if profile.id else '',
                'candidate_name': profile.candidate_name if profile.candidate_name else '',
                'father_name': profile.father_name if profile.father_name else '',
                'father_or_guardian_occupation': profile.father_or_guardian_occupation if profile.father_or_guardian_occupation else '',
                'education': profile.education if profile.education else '',
                'height': profile.height if profile.height else '',
                'color': profile.color if profile.color else '',
                'date_of_birth': str(profile.date_of_birth) if profile.date_of_birth else '',
                'age': profile.age if profile.age else '',
                'time_of_birth': str(profile.time_of_birth) if profile.time_of_birth else '',
                'birth_place': profile.birth_place if profile.birth_place else '',
                'is_manglik': 'Yes' if profile.is_manglik else 'No',
                'city': profile.city if profile.city else '',
                'current_address': profile.current_address if profile.current_address else '',
                'pincode': profile.pincode if profile.pincode else '',
                'gotra': profile.gotra if profile.gotra else '',
                'gender': profile.gender if profile.gender else '',
                'phone_number': profile.phone_number if profile.phone_number else '',
                'whatsapp_phone_number': profile.whatsapp_phone_number if profile.whatsapp_phone_number else '',
                'email_id': profile.email_id if profile.email_id else '',
                'occupation': profile.occupation if profile.occupation else '',
                'annual_income': profile.annual_income if profile.annual_income else '',
                'partner_preference': profile.partner_preference if profile.partner_preference else '',
                'marital_or_special_status': profile.if_candidate_is_widow_widower_divorced_or_disabled if profile.if_candidate_is_widow_widower_divorced_or_disabled else '',
                'marriage_profile_pic': profile.marriage_profile_pic.url if (profile.marriage_profile_pic and hasattr(profile.marriage_profile_pic, 'url')) else '',
            }
            for profile in profiles_page.object_list
        ]

        return JsonResponse(
            {
                'profiles': profiles,
                'page': profiles_page.number,
                'total_pages': tuple(range(1, paginator.num_pages + 1)),
                'num_pages': paginator.num_pages,
                'total_profiles': paginator.count,
                'start_index': profiles_page.start_index() if paginator.count else 0,
                'end_index': profiles_page.end_index() if paginator.count else 0,
                'has_next': profiles_page.has_next(),
                'has_previous': profiles_page.has_previous(),
            }
        )
    else:
        page = request.GET.get('page', 1)
        user_avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''

        genders = models.CandidateProfile.objects.exclude(gender__isnull=True).exclude(gender='').values_list('gender', flat=True).distinct()
        ages = list(models.CandidateProfile.objects.exclude(age__isnull=True).values_list('age', flat=True).distinct().order_by('age'))
        cities = models.CandidateProfile.objects.exclude(city__isnull=True).exclude(city='').values_list('city', flat=True).distinct().order_by('city')
        educations = models.CandidateProfile.objects.exclude(education__isnull=True).exclude(education='').values_list('education', flat=True).distinct().order_by('education')
        gotras = models.CandidateProfile.objects.exclude(gotra__isnull=True).exclude(gotra='').values_list('gotra', flat=True).distinct().order_by('gotra')
        occupations = models.CandidateProfile.objects.exclude(occupation__isnull=True).exclude(occupation='').values_list('occupation', flat=True).distinct().order_by('occupation')
        marital_statuses = models.CandidateProfile.objects.exclude(if_candidate_is_widow_widower_divorced_or_disabled__isnull=True).exclude(if_candidate_is_widow_widower_divorced_or_disabled='').values_list('if_candidate_is_widow_widower_divorced_or_disabled', flat=True).distinct().order_by('if_candidate_is_widow_widower_divorced_or_disabled')

        age_min = min(ages) if ages else 18
        age_max = max(ages) if ages else 60
        if age_min == age_max:
            age_min = max(18, age_min - 2)
            age_max = age_max + 10

        profile_objs = models.CandidateProfile.objects.all().order_by('-created_at')
        paginator = Paginator(profile_objs, 12)

        try:
            profiles = paginator.page(page)
        except PageNotAnInteger:
            profiles = paginator.page(1)
        except EmptyPage:
            profiles = paginator.page(paginator.num_pages)

        context_data = {
            'username': request.user.show_username(),
            'user_avatar': user_avatar,
            'active_tab': 'matrimonial',
            'has_candidate_profile': models.CandidateProfile.objects.filter(user=request.user).exists(),
            'genders': genders,
            'ages': ages,
            'age_min': age_min,
            'age_max': age_max,
            'cities': cities,
            'educations': educations,
            'gotras': gotras,
            'occupations': occupations,
            'marital_statuses': marital_statuses,
            'profiles': profiles,
            'page': profiles.number,
            'total_pages': tuple(range(1, paginator.num_pages + 1)),
            'num_pages': paginator.num_pages,
            'total_profiles': paginator.count,
            'start_index': profiles.start_index() if paginator.count else 0,
            'end_index': profiles.end_index() if paginator.count else 0,
            'has_next': profiles.has_next(),
            'has_previous': profiles.has_previous(),
        }

        return render(request, 'all-profiles-new.html', context_data)


def newspaper_view(request):
    """
    Community Newspaper & E-Paper page.
    Displays latest edition, past archives, and community bulletin.
    """
    if request.user.is_superuser:
        return redirect('/admin/')

    user_avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''

    newspapers = models.CommunityNewspaper.objects.all().order_by('-edition_date')
    featured_newspaper = newspapers.filter(is_featured=True).first()
    if not featured_newspaper:
        featured_newspaper = newspapers.first()

    year = request.GET.get('year')
    if year and year.isdigit():
        newspapers = newspapers.filter(edition_date__year=int(year))

    years = models.CommunityNewspaper.objects.dates('edition_date', 'year', order='DESC')
    year_list = [y.year for y in years]

    notice = ''
    error = ''
    if request.method == 'POST' and request.POST.get('action') == 'article_request':
        topic = request.POST.get('topic', '').strip()
        details = request.POST.get('details', '').strip()
        pictures = request.FILES.getlist('pictures')
        if len(topic) < 3 or len(details) < 10:
            error = 'Write a short topic and a detailed article of at least a few lines.'
        elif len(pictures) > 4:
            error = 'You can attach up to 4 pictures.'
        else:
            article = models.ArticleRequest.objects.create(
                author=request.user, topic=topic, details=details,
            )
            for picture in pictures:
                if picture.size > 5 * 1024 * 1024 or not picture.name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                    error = 'Each picture must be a JPG, PNG, or WEBP under 5 MB.'
                    article.delete()
                    break
                models.ArticleRequestImage.objects.create(request=article, image=picture)
            else:
                notice = 'Your article request has been sent for review.'
    elif request.method == 'POST' and request.POST.get('action') == 'article_reply':
        article = models.ArticleRequest.objects.filter(
            pk=request.POST.get('request_id'), author=request.user,
        ).first()
        message = request.POST.get('message', '').strip()
        if article and message:
            models.ArticleRequestComment.objects.create(
                request=article, author=request.user, message=message,
            )
            notice = 'Your reply was added.'

    my_requests = models.ArticleRequest.objects.filter(author=request.user).prefetch_related('pictures', 'comments__author')

    context = {
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'newspaper',
        'featured_newspaper': featured_newspaper,
        'newspapers': newspapers,
        'years': year_list,
        'selected_year': int(year) if year and year.isdigit() else '',
        'my_article_requests': my_requests,
        'article_notice': notice,
        'article_error': error,
    }
    return render(request, 'newspaper.html', context)


def directory_view(request):
    """
    Community Members Directory.
    Allows searching and filtering by Name, Village, District, Tehsil.
    """
    if request.user.is_superuser:
        return redirect('/admin/')

    user_avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''

    q = request.GET.get('q', '').strip()
    district = request.GET.get('district', '').strip()
    native_village = request.GET.get('village', '').strip()
    tehsil = request.GET.get('tehsil', '').strip()
    page = request.GET.get('page', 1)

    can_view_pii = request.user.can_see_directory_pii
    members = CustomUser.objects.filter(is_superuser=False)

    if q:
        search_q = (
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(father_name__icontains=q) |
            Q(native_village__icontains=q) |
            Q(district__icontains=q) |
            Q(tehsil__icontains=q)
        )
        if can_view_pii:
            search_q |= Q(phone_number__icontains=q)
        members = members.filter(search_q)
    if district:
        members = members.filter(district__iexact=district)
    if native_village:
        members = members.filter(native_village__iexact=native_village)
    if tehsil:
        members = members.filter(tehsil__iexact=tehsil)

    members = members.order_by('first_name', 'last_name')

    # AJAX API support for live filtering
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json':
        paginator = Paginator(members, 12)
        try:
            members_page = paginator.page(page)
        except (PageNotAnInteger, EmptyPage):
            members_page = paginator.page(1)

        data = {
            'can_view_pii': can_view_pii,
            'members': [
                {
                    'id': m.id,
                    'name': m.show_username(),
                    'father_name': m.father_name or '',
                    'native_village': m.native_village or '',
                    'district': m.district or '',
                    'tehsil': m.tehsil or '',
                    'phone_number': (m.phone_number or '') if can_view_pii else '',
                    'business_phone': (m.business_phone_number or '') if can_view_pii else '',
                    'current_address': (m.current_address or '') if can_view_pii else '',
                    'business_address': (m.business_address or '') if can_view_pii else '',
                    'profile_pic': m.profile_pic.url if (hasattr(m, 'profile_pic') and m.profile_pic) else ''
                }
                for m in members_page.object_list
            ],
            'total_count': paginator.count,
            'page': members_page.number,
            'num_pages': paginator.num_pages,
            'has_next': members_page.has_next(),
            'has_previous': members_page.has_previous(),
        }
        return JsonResponse(data)

    paginator = Paginator(members, 12)
    try:
        members_page = paginator.page(page)
    except PageNotAnInteger:
        members_page = paginator.page(1)
    except EmptyPage:
        members_page = paginator.page(paginator.num_pages)

    districts = CustomUser.objects.filter(is_superuser=False).exclude(district__isnull=True).exclude(district='').values_list('district', flat=True).distinct().order_by('district')
    villages = CustomUser.objects.filter(is_superuser=False).exclude(native_village__isnull=True).exclude(native_village='').values_list('native_village', flat=True).distinct().order_by('native_village')
    tehsils = CustomUser.objects.filter(is_superuser=False).exclude(tehsil__isnull=True).exclude(tehsil='').values_list('tehsil', flat=True).distinct().order_by('tehsil')

    map_points = {}
    unmapped_members = 0
    for district_name in CustomUser.objects.filter(is_superuser=False).values_list('district', flat=True):
        place = coordinates_for(district_name)
        if not place:
            unmapped_members += 1
            continue
        point = map_points.setdefault(place['name'].lower(), {**place, 'count': 0})
        point['count'] += 1
    map_places = sorted(map_points.values(), key=lambda item: item['count'], reverse=True)

    context = {
        'username': request.user.show_username(),
        'user_avatar': user_avatar,
        'active_tab': 'directory',
        'can_view_pii': can_view_pii,
        'members': members_page,
        'total_count': paginator.count,
        'districts': districts,
        'villages': villages,
        'tehsils': tehsils,
        'search_query': q,
        'selected_district': district,
        'selected_village': native_village,
        'selected_tehsil': tehsil,
        'total_pages': range(1, paginator.num_pages + 1),
        'elided_pages': paginator.get_elided_page_range(members_page.number, on_each_side=1, on_ends=1),
        'start_index': members_page.start_index() if paginator.count else 0,
        'end_index': members_page.end_index() if paginator.count else 0,
        'ellipsis_token': paginator.ELLIPSIS,
        'map_places': map_places,
        'map_place_count': len(map_places),
        'mapped_member_count': sum(place['count'] for place in map_places),
        'unmapped_members': unmapped_members,
    }
    return render(request, 'directory.html', context)


def _member_context(request):
    avatar = request.user.profile_pic.url if (hasattr(request.user, 'profile_pic') and request.user.profile_pic) else ''
    return {
        'username': request.user.show_username(),
        'user_avatar': avatar,
    }


def _redirect_superuser(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    return None


ALLOWED_RESUME = ('.pdf', '.doc', '.docx')


def jobs_view(request):
    bounced = _redirect_superuser(request)
    if bounced:
        return bounced

    q = (request.GET.get('q') or '').strip()
    job_type = (request.GET.get('job_type') or '').strip()
    location = (request.GET.get('location') or '').strip()
    category = (request.GET.get('category') or '').strip()
    page = request.GET.get('page', 1)

    open_jobs_base = JobVacancy.objects.filter(is_open=True).select_related('poster').order_by('-id')
    job_types = list(open_jobs_base.exclude(job_type='').values_list('job_type', flat=True).distinct().order_by('job_type'))
    locations = list(open_jobs_base.exclude(location='').values_list('location', flat=True).distinct().order_by('location'))
    categories = [c[0] for c in JobVacancy.CATEGORY_CHOICES]

    jobs_qs = open_jobs_base
    if q:
        jobs_qs = jobs_qs.filter(
            Q(role__icontains=q) | Q(organisation__icontains=q) | Q(location__icontains=q) | Q(category__icontains=q)
        )
    if job_type:
        jobs_qs = jobs_qs.filter(job_type=job_type)
    if location:
        jobs_qs = jobs_qs.filter(location=location)
    if category:
        jobs_qs = jobs_qs.filter(category=category)

    paginator = Paginator(jobs_qs, 12)
    try:
        jobs_page = paginator.page(page)
    except PageNotAnInteger:
        jobs_page = paginator.page(1)
    except EmptyPage:
        jobs_page = paginator.page(paginator.num_pages)

    context = _member_context(request)
    context.update({
        'jobs': jobs_page,
        'total_jobs': paginator.count,
        'start_index': jobs_page.start_index() if paginator.count else 0,
        'end_index': jobs_page.end_index() if paginator.count else 0,
        'elided_pages': paginator.get_elided_page_range(jobs_page.number, on_each_side=1, on_ends=1),
        'ellipsis_token': paginator.ELLIPSIS,
        'job_types': job_types,
        'locations': locations,
        'categories': categories,
        'search_query': q,
        'selected_job_type': job_type,
        'selected_location': location,
        'selected_category': category,
        'my_jobs': JobVacancy.objects.filter(poster=request.user).select_related('poster').order_by('-id'),
    })
    return render(request, 'jobs.html', context)


def job_create(request):
    bounced = _redirect_superuser(request)
    if bounced:
        return bounced
    context = _member_context(request)
    context['mode'] = 'create'
    context['categories'] = [c[0] for c in JobVacancy.CATEGORY_CHOICES]
    if request.method == 'POST':
        role = request.POST.get('role', '').strip()
        category = request.POST.get('category', 'Other').strip()
        try:
            openings = max(1, int(request.POST.get('openings') or 1))
        except (TypeError, ValueError):
            openings = 1
        location = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        key_responsibilities = request.POST.get('key_responsibilities', '').strip()
        experience_range = request.POST.get('experience_range', '').strip()
        salary_range = request.POST.get('salary_range', '').strip()
        perks_benefits = request.POST.get('perks_benefits', '').strip()
        organisation = request.POST.get('organisation', '').strip()
        job_type = request.POST.get('job_type', 'Full time')
        labels = request.POST.getlist('question_label')
        types = request.POST.getlist('question_type')
        choices = request.POST.getlist('question_choices')
        required_flags = request.POST.getlist('question_required')
        if not role or not location or not description:
            context['error'] = 'Title, location, and role summary are required.'
            return render(request, 'jobs.html', context)
        vacancy = JobVacancy.objects.create(
            poster=request.user,
            role=role,
            category=category if category in dict(JobVacancy.CATEGORY_CHOICES) else 'Other',
            openings=openings,
            organisation=organisation,
            location=location,
            job_type=job_type if job_type in dict(JobVacancy.JOB_TYPES) else 'Full time',
            description=description,
            key_responsibilities=key_responsibilities,
            experience_range=experience_range,
            salary_range=salary_range,
            perks_benefits=perks_benefits,
        )
        for index, label in enumerate(labels):
            label = label.strip()
            if not label:
                continue
            field_type = types[index] if index < len(types) else 'text'
            if field_type not in dict(JobQuestion.FIELD_TYPES):
                field_type = 'text'
            JobQuestion.objects.create(
                vacancy=vacancy,
                label=label,
                field_type=field_type,
                choices=(choices[index] if index < len(choices) else '').strip(),
                required=(required_flags[index] == 'yes') if index < len(required_flags) else True,
                position=index,
            )
        return redirect('job_detail', vacancy_id=vacancy.id)
    return render(request, 'jobs.html', context)


def job_detail(request, vacancy_id):
    bounced = _redirect_superuser(request)
    if bounced:
        return bounced
    vacancy = JobVacancy.objects.select_related('poster').prefetch_related('questions').filter(pk=vacancy_id).first()
    if not vacancy:
        return redirect('jobs')
    context = _member_context(request)
    context.update({
        'mode': 'detail',
        'vacancy': vacancy,
        'is_owner': vacancy.poster_id == request.user.id,
        'already_applied': JobApplication.objects.filter(vacancy=vacancy, applicant=request.user).exists(),
        'notice_period_choices': JobApplication.NOTICE_PERIOD_CHOICES,
    })
    return render(request, 'jobs.html', context)


def job_apply(request, vacancy_id):
    bounced = _redirect_superuser(request)
    if bounced:
        return bounced
    vacancy = JobVacancy.objects.prefetch_related('questions').filter(pk=vacancy_id, is_open=True).first()
    if not vacancy or vacancy.poster_id == request.user.id:
        return redirect('jobs')
    if JobApplication.objects.filter(vacancy=vacancy, applicant=request.user).exists():
        return redirect('job_detail', vacancy_id=vacancy.id)
    context = _member_context(request)
    context.update({
        'mode': 'detail',
        'vacancy': vacancy,
        'is_owner': False,
        'already_applied': False,
        'notice_period_choices': JobApplication.NOTICE_PERIOD_CHOICES,
    })
    if request.method != 'POST':
        return redirect('job_detail', vacancy_id=vacancy.id)

    full_legal_name = request.POST.get('full_legal_name', '').strip()
    contact_number = request.POST.get('contact_number', '').strip()
    current_address = request.POST.get('current_address', '').strip()
    permanent_address = request.POST.get('permanent_address', '').strip()
    online_profile = request.POST.get('online_profile', '').strip()
    total_experience = request.POST.get('total_experience', '').strip()
    relevant_experience = request.POST.get('relevant_experience', '').strip()
    expected_salary = request.POST.get('expected_salary', '').strip()
    notice_period = request.POST.get('notice_period', 'Immediate').strip()
    academics = request.POST.get('academics', '').strip()
    context['form_data'] = request.POST

    required_fields = [
        (full_legal_name, 'Full Legal Name'),
        (contact_number, 'Contact Number'),
        (current_address, 'Current Address'),
        (permanent_address, 'Permanent Address'),
        (total_experience, 'Total Experience'),
        (relevant_experience, 'Relevant Experience'),
        (expected_salary, 'Expected Salary'),
        (academics, 'Academics / Degree'),
    ]
    for val, label in required_fields:
        if not val:
            context['error'] = f'Please enter {label}.'
            return render(request, 'jobs.html', context)

    if notice_period not in dict(JobApplication.NOTICE_PERIOD_CHOICES):
        notice_period = 'Immediate'

    resume = request.FILES.get('resume')
    if resume:
        if not resume.name.lower().endswith(ALLOWED_RESUME):
            context['error'] = 'Resume must be a PDF, DOC, or DOCX file.'
            return render(request, 'jobs.html', context)
        if resume.size > 5 * 1024 * 1024:
            context['error'] = 'Resume must be 5 MB or smaller.'
            return render(request, 'jobs.html', context)

    answers = []
    for question in vacancy.questions.all():
        value = request.POST.get(f'answer_{question.id}', '').strip()
        if question.required and not value:
            context['error'] = f'Please answer: {question.label}'
            return render(request, 'jobs.html', context)
        if question.field_type == 'choice' and value and value not in question.choice_list():
            context['error'] = f'Choose a listed option for: {question.label}'
            return render(request, 'jobs.html', context)
        answers.append((question, value))

    application = JobApplication.objects.create(
        vacancy=vacancy,
        applicant=request.user,
        full_legal_name=full_legal_name,
        contact_number=contact_number,
        current_address=current_address,
        permanent_address=permanent_address,
        online_profile=online_profile,
        total_experience=total_experience,
        relevant_experience=relevant_experience,
        expected_salary=expected_salary,
        notice_period=notice_period,
        academics=academics,
        resume=resume,
    )
    JobAnswer.objects.bulk_create([
        JobAnswer(application=application, question=question, value=value)
        for question, value in answers
    ])
    context['already_applied'] = True
    context['notice'] = 'Your application has been sent.'
    return render(request, 'jobs.html', context)


def job_applicants(request, vacancy_id):
    bounced = _redirect_superuser(request)
    if bounced:
        return bounced
    vacancy = JobVacancy.objects.filter(pk=vacancy_id, poster=request.user).first()
    if not vacancy:
        return redirect('jobs')
    if request.method == 'POST':
        vacancy.is_open = request.POST.get('is_open') == '1'
        vacancy.save(update_fields=['is_open', 'updated_at'])
        return redirect('job_applicants', vacancy_id=vacancy.id)
    applications = vacancy.applications.select_related('applicant').prefetch_related('answers__question')
    context = _member_context(request)
    context.update({'mode': 'applicants', 'vacancy': vacancy, 'applications': applications})
    return render(request, 'jobs.html', context)

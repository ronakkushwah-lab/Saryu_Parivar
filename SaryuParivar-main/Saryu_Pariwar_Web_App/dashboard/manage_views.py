"""Client Admin management views inside the User Portal UI."""
from functools import wraps
from django.contrib import messages
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from administration.bulk_users import CSV_COLUMNS, register_from_csv, register_member
from administration.models import CustomUser, Promotion, SamajEvent, SamajGallery, Testimonial
from .models import (
    ArticleRequest,
    ArticleRequestComment,
    CandidateProfile,
    CommunityNewspaper,
    JobVacancy,
)


def manage_perm_required(perm_name=None):
    """Allow Superusers, Client Admins (is_staff), or users granted that specific permission."""
    def _decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('/')
            if perm_name is None:
                allowed = request.user.has_manage_access
            else:
                allowed = request.user.has_manage_perm(perm_name)
            if not allowed:
                return HttpResponseForbidden('Permission denied.')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return _decorator


def _base_context(request, section):
    avatar = ''
    if getattr(request.user, 'profile_pic', None):
        try:
            avatar = request.user.profile_pic.url
        except Exception:
            avatar = ''
    return {
        'username': request.user.show_username(),
        'user_avatar': avatar,
        'active_tab': 'manage',
        'manage_section': section,
        'is_full_admin': bool(request.user.is_superuser or request.user.is_staff),
        'perm_users': request.user.has_manage_perm('can_manage_users'),
        'perm_matrimonial': request.user.has_manage_perm('can_manage_matrimonial'),
        'perm_newspaper': request.user.has_manage_perm('can_manage_newspaper'),
        'perm_content': request.user.has_manage_perm('can_manage_content'),
        'perm_jobs': request.user.has_manage_perm('can_manage_jobs'),
    }


def _paginate(qs, page_num, per_page=12):
    paginator = Paginator(qs, per_page)
    try:
        page_obj = paginator.page(page_num)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj, paginator


@manage_perm_required()
def manage_home(request):
    ctx = _base_context(request, 'overview')
    ctx.update({
        'total_members': CustomUser.objects.filter(is_superuser=False, is_staff=False).count(),
        'total_candidates': CandidateProfile.objects.count(),
        'total_newspapers': CommunityNewspaper.objects.count(),
        'pending_articles': ArticleRequest.objects.filter(status='pending').count(),
        'total_events': SamajEvent.objects.count(),
        'total_gallery': SamajGallery.objects.count(),
        'total_promotions': Promotion.objects.count(),
        'total_testimonials': Testimonial.objects.count(),
        'open_jobs': JobVacancy.objects.filter(is_open=True).count(),
        'recent_articles': ArticleRequest.objects.select_related('author').order_by('-created_at')[:5],
    })
    return render(request, 'manage/overview.html', ctx)


@manage_perm_required('can_manage_users')
def manage_users(request):
    bulk_result = None
    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'add_member':
            try:
                user = register_member(
                    request.POST.get('name', ''),
                    request.POST.get('phone_number', ''),
                    details=request.POST,
                )
                messages.success(request, f'Added member {user.show_username()}.')
            except ValueError as exc:
                messages.error(request, str(exc))
            return redirect('manage_users')
        elif action == 'bulk_upload':
            upload = request.FILES.get('csv_file')
            if not upload:
                messages.error(request, 'Please select a CSV or Excel (.xlsx) file.')
            else:
                try:
                    created, errors = register_from_csv(upload)
                    bulk_result = {'created': created, 'errors': errors}
                    if created:
                        messages.success(request, f'Successfully registered {created} member(s).')
                except (ValueError, UnicodeDecodeError) as exc:
                    messages.error(request, str(exc))
        elif action == 'edit_member':
            member = get_object_or_404(CustomUser, pk=request.POST.get('member_id'), is_superuser=False, is_staff=False)
            member.first_name = (request.POST.get('first_name') or member.first_name or '').strip()
            member.last_name = (request.POST.get('last_name') or '').strip()
            member.father_name = (request.POST.get('father_name') or '').strip()
            member.native_village = (request.POST.get('native_village') or '').strip()
            member.district = (request.POST.get('district') or '').strip()
            member.tehsil = (request.POST.get('tehsil') or '').strip()
            member.current_address = (request.POST.get('current_address') or '').strip()
            member.is_profile_complete = request.POST.get('is_profile_complete') == 'on'
            if request.user.is_superuser or request.user.is_staff:
                member.can_manage_users = request.POST.get('can_manage_users') == 'on'
                member.can_manage_matrimonial = request.POST.get('can_manage_matrimonial') == 'on'
                member.can_manage_newspaper = request.POST.get('can_manage_newspaper') == 'on'
                member.can_manage_content = request.POST.get('can_manage_content') == 'on'
                member.can_manage_jobs = request.POST.get('can_manage_jobs') == 'on'
                member.can_view_directory_pii = request.POST.get('can_view_directory_pii') == 'on'
            member.save()
            messages.success(request, f'Updated {member.show_username()}.')
            return redirect('manage_users')
        elif action == 'delete_member':
            member = get_object_or_404(CustomUser, pk=request.POST.get('member_id'), is_superuser=False, is_staff=False)
            name = member.show_username()
            member.delete()
            messages.success(request, f'Deleted member {name}.')
            return redirect('manage_users')

    q = (request.GET.get('q') or '').strip()
    qs = CustomUser.objects.filter(is_superuser=False, is_staff=False).select_related('referred_by').order_by('-date_joined', '-id')
    if q:
        qs = qs.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(phone_number__icontains=q)
            | Q(district__icontains=q)
            | Q(native_village__icontains=q)
        )

    page_obj, paginator = _paginate(qs, request.GET.get('page', 1), per_page=15)
    ctx = _base_context(request, 'users')
    ctx.update({
        'members': page_obj,
        'total_count': paginator.count,
        'elided_pages': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'ellipsis_token': paginator.ELLIPSIS,
        'search_query': q,
        'bulk_columns': CSV_COLUMNS,
        'bulk_result': bulk_result,
    })
    return render(request, 'manage/users.html', ctx)


@manage_perm_required('can_manage_matrimonial')
def manage_matrimonial(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        profile = get_object_or_404(CandidateProfile, pk=request.POST.get('profile_id'))
        if action == 'delete_profile':
            name = profile.candidate_name
            profile.delete()
            messages.success(request, f'Removed matrimonial profile for {name}.')
        elif action == 'edit_profile':
            profile.candidate_name = (request.POST.get('candidate_name') or profile.candidate_name).strip()
            profile.gender = request.POST.get('gender') or profile.gender
            profile.gotra = (request.POST.get('gotra') or '').strip()
            profile.city = (request.POST.get('city') or '').strip()
            profile.education = (request.POST.get('education') or '').strip()
            profile.occupation = (request.POST.get('occupation') or '').strip()
            profile.annual_income = (request.POST.get('annual_income') or '').strip()
            profile.height = (request.POST.get('height') or '').strip()
            profile.is_manglik = request.POST.get('is_manglik') == 'on'
            profile.save()
            messages.success(request, f'Updated matrimonial profile for {profile.candidate_name}.')
        return redirect('manage_matrimonial')

    q = (request.GET.get('q') or '').strip()
    gender = (request.GET.get('gender') or '').strip()
    qs = CandidateProfile.objects.all().order_by('-created_at')
    if q:
        qs = qs.filter(
            Q(candidate_name__icontains=q)
            | Q(city__icontains=q)
            | Q(gotra__icontains=q)
            | Q(phone_number__icontains=q)
            | Q(education__icontains=q)
        )
    if gender in ('Male', 'Female'):
        qs = qs.filter(gender=gender)

    page_obj, paginator = _paginate(qs, request.GET.get('page', 1), per_page=12)
    ctx = _base_context(request, 'matrimonial')
    ctx.update({
        'profiles': page_obj,
        'total_count': paginator.count,
        'elided_pages': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'ellipsis_token': paginator.ELLIPSIS,
        'search_query': q,
        'selected_gender': gender,
    })
    return render(request, 'manage/matrimonial.html', ctx)


@manage_perm_required('can_manage_newspaper')
def manage_newspaper(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'add_newspaper':
            title = (request.POST.get('title') or '').strip()
            edition_name = (request.POST.get('edition_name') or '').strip()
            edition_date = request.POST.get('edition_date') or ''
            if not title or not edition_name or not edition_date:
                messages.error(request, 'Title, edition name, and edition date are required.')
            else:
                CommunityNewspaper.objects.create(
                    title=title,
                    edition_name=edition_name,
                    edition_date=edition_date,
                    pages_count=int(request.POST.get('pages_count') or 12),
                    description=(request.POST.get('description') or '').strip(),
                    is_featured=request.POST.get('is_featured') == 'on',
                    pdf_file=request.FILES.get('pdf_file'),
                    external_url=(request.POST.get('external_url') or '').strip() or None,
                )
                messages.success(request, f'Added newspaper edition: {edition_name}.')
            return redirect('manage_newspaper')
        elif action == 'delete_newspaper':
            paper = get_object_or_404(CommunityNewspaper, pk=request.POST.get('paper_id'))
            paper.delete()
            messages.success(request, 'Newspaper edition deleted.')
            return redirect('manage_newspaper')
        elif action == 'update_article':
            art = get_object_or_404(ArticleRequest, pk=request.POST.get('article_id'))
            new_status = request.POST.get('status')
            if new_status in dict(ArticleRequest.STATUS_CHOICES):
                art.status = new_status
                art.save(update_fields=['status'])
            reply = (request.POST.get('comment') or '').strip()
            if reply:
                ArticleRequestComment.objects.create(request=art, author=request.user, message=reply)
            messages.success(request, f'Updated article request: {art.topic}.')
            return redirect('manage_newspaper')

    ctx = _base_context(request, 'newspaper')
    ctx.update({
        'newspapers': CommunityNewspaper.objects.all().order_by('-edition_date'),
        'articles': ArticleRequest.objects.select_related('author').prefetch_related('comments', 'pictures').order_by('-created_at'),
        'status_choices': ArticleRequest.STATUS_CHOICES,
    })
    return render(request, 'manage/newspaper.html', ctx)


@manage_perm_required('can_manage_content')
def manage_content(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'add_event':
            title = (request.POST.get('title') or '').strip()
            date_val = request.POST.get('date_of_event') or ''
            if title and date_val:
                SamajEvent.objects.create(
                    title=title,
                    date_of_event=date_val,
                    remarks=(request.POST.get('remarks') or '').strip(),
                )
                messages.success(request, f'Added event: {title}.')
            else:
                messages.error(request, 'Event title and date are required.')
        elif action == 'delete_event':
            get_object_or_404(SamajEvent, pk=request.POST.get('item_id')).delete()
            messages.success(request, 'Event removed.')
        elif action == 'add_gallery':
            title = (request.POST.get('title') or '').strip()
            image = request.FILES.get('image')
            if title and image:
                SamajGallery.objects.create(
                    title=title,
                    image=image,
                    remarks=(request.POST.get('remarks') or '').strip(),
                )
                messages.success(request, f'Added gallery photo: {title}.')
            else:
                messages.error(request, 'Title and image file are required.')
        elif action == 'delete_gallery':
            get_object_or_404(SamajGallery, pk=request.POST.get('item_id')).delete()
            messages.success(request, 'Gallery item removed.')
        elif action == 'add_promotion':
            name = (request.POST.get('advertiser_name') or '').strip()
            banner = request.FILES.get('banner')
            if name and banner:
                Promotion.objects.create(
                    advertiser_name=name,
                    banner=banner,
                    advertiser_phone=(request.POST.get('advertiser_phone') or '').strip() or None,
                    advertiser_email=(request.POST.get('advertiser_email') or '').strip() or None,
                    expires_at=request.POST.get('expires_at') or None,
                )
                messages.success(request, f'Added promotion: {name}.')
            else:
                messages.error(request, 'Advertiser name and banner image are required.')
        elif action == 'delete_promotion':
            get_object_or_404(Promotion, pk=request.POST.get('item_id')).delete()
            messages.success(request, 'Promotion removed.')
        elif action == 'add_testimonial':
            made_by = (request.POST.get('made_by') or '').strip()
            testimony = (request.POST.get('testimony') or '').strip()
            image = request.FILES.get('image')
            if made_by and testimony and image:
                Testimonial.objects.create(made_by=made_by, testimony=testimony, image=image)
                messages.success(request, f'Added testimonial from {made_by}.')
            else:
                messages.error(request, 'Name, testimony, and photo are required.')
        elif action == 'delete_testimonial':
            get_object_or_404(Testimonial, pk=request.POST.get('item_id')).delete()
            messages.success(request, 'Testimonial removed.')
        return redirect('manage_content')

    ctx = _base_context(request, 'content')
    ctx.update({
        'events': SamajEvent.objects.all().order_by('-date_of_event'),
        'gallery_items': SamajGallery.objects.all().order_by('-created_at'),
        'promotions': Promotion.objects.all().order_by('-created_at'),
        'testimonials': Testimonial.objects.all().order_by('-created_at'),
    })
    return render(request, 'manage/content.html', ctx)


@manage_perm_required('can_manage_jobs')
def manage_jobs(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        job = get_object_or_404(JobVacancy, pk=request.POST.get('job_id'))
        if action == 'toggle_job':
            job.is_open = not job.is_open
            job.save(update_fields=['is_open'])
            messages.success(request, f'Marked "{job.role}" as {"Open" if job.is_open else "Closed"}.')
        elif action == 'delete_job':
            role = job.role
            job.delete()
            messages.success(request, f'Deleted job post "{role}".')
        return redirect('manage_jobs')

    q = (request.GET.get('q') or '').strip()
    qs = JobVacancy.objects.select_related('poster').order_by('-created_at')
    if q:
        qs = qs.filter(Q(role__icontains=q) | Q(organisation__icontains=q) | Q(location__icontains=q))

    page_obj, paginator = _paginate(qs, request.GET.get('page', 1), per_page=12)
    ctx = _base_context(request, 'jobs')
    ctx.update({
        'jobs': page_obj,
        'total_count': paginator.count,
        'elided_pages': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'ellipsis_token': paginator.ELLIPSIS,
        'search_query': q,
    })
    return render(request, 'manage/jobs.html', ctx)

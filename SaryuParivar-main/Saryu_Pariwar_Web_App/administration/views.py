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


ABOUT_OBJECTIVES = [
    'समाज में एकता, भाईचारा एवं आपसी सहयोग बढ़ाना।',
    'शिक्षा, संस्कार एवं सामाजिक जागरूकता को प्रोत्साहित करना।',
    'गरीब एवं जरूरतमंद परिवारों की सहायता करना।',
    'युवाओं एवं महिलाओं को संगठन में उचित प्रतिनिधित्व देना।',
    'वैवाहिक परिचय सम्मेलन एवं पारिवारिक मिलन आयोजित करना।',
    'सामाजिक कुरीतियों को दूर करने के लिए जागरूकता फैलाना।',
    'समाज की प्रतिभाओं एवं वरिष्ठ नागरिकों का सम्मान करना।',
    'समाज के विकास के लिए योजनाबद्ध कार्य करना।',
]

ABOUT_LEVELS = [
    {
        'id': 'level1',
        'badge': 'LEVEL 1',
        'title': 'वरिष्ठ नेतृत्व एवं केंद्रीय निर्णय समिति',
        'subtitle': 'Senior Leadership & Central Governing Body',
        'note': 'मुख्य जिम्मेदारी: संगठन की नीतियाँ बनाना, महत्वपूर्ण निर्णय लेना, संगठन का मार्गदर्शन करना और सभी इकाइयों के कार्यों की निगरानी करना।',
        'groups': [
            {
                'name': 'केंद्रीय निर्णय समिति (Posts 1–15)',
                'rows': [
                    (1, 'राष्ट्रीय संरक्षक', 'National Patron'),
                    (2, 'मुख्य संरक्षक', 'Chief Patron'),
                    (3, 'संरक्षक', 'Patron'),
                    (4, 'संस्थापक अध्यक्ष', 'Founder President'),
                    (5, 'राष्ट्रीय अध्यक्ष', 'National President'),
                    (6, 'कार्यकारी राष्ट्रीय अध्यक्ष', 'Executive National President'),
                    (7, 'राष्ट्रीय उपाध्यक्ष', 'National Vice President'),
                    (8, 'वरिष्ठ राष्ट्रीय उपाध्यक्ष', 'Senior National Vice President'),
                    (9, 'राष्ट्रीय महासचिव', 'National General Secretary'),
                    (10, 'राष्ट्रीय संगठन महामंत्री', 'National Organizing Secretary General'),
                    (11, 'राष्ट्रीय कोषाध्यक्ष', 'National Treasurer'),
                    (12, 'राष्ट्रीय मुख्य सलाहकार', 'Chief National Advisor'),
                    (13, 'राष्ट्रीय विधिक सलाहकार', 'National Legal Advisor'),
                    (14, 'राष्ट्रीय मुख्य समन्वयक', 'Chief National Coordinator'),
                    (15, 'राष्ट्रीय अनुशासन प्रमुख', 'National Discipline Head'),
                ],
            },
        ],
    },
    {
        'id': 'level2',
        'badge': 'LEVEL 2',
        'title': 'केंद्रीय कार्यकारिणी एवं विभागीय पदाधिकारी',
        'subtitle': 'Central Executive Committee & Department Heads (7 Departments)',
        'note': '',
        'groups': [
            {
                'name': 'A. केंद्रीय प्रशासन विभाग (16–25)',
                'rows': [
                    (16, 'राष्ट्रीय सचिव', 'National Secretary'),
                    (17, 'राष्ट्रीय संयुक्त सचिव', 'Joint National Secretary'),
                    (18, 'राष्ट्रीय सह सचिव', 'Assistant National Secretary'),
                    (19, 'राष्ट्रीय कार्यालय प्रभारी', 'National Office In-charge'),
                    (20, 'राष्ट्रीय प्रशासन प्रभारी', 'National Administration Head'),
                    (21, 'राष्ट्रीय सह कोषाध्यक्ष', 'Deputy National Treasurer'),
                    (22, 'राष्ट्रीय लेखा परीक्षक', 'National Auditor'),
                    (23, 'राष्ट्रीय कार्यकारिणी सदस्य', 'National Executive Member'),
                    (24, 'राष्ट्रीय विशेष आमंत्रित सदस्य', 'Special Invitee Member'),
                    (25, 'राष्ट्रीय कार्यक्रम प्रभारी', 'National Event Coordinator'),
                ],
            },
            {
                'name': 'B. संगठन विस्तार विभाग (26–35)',
                'rows': [
                    (26, 'राष्ट्रीय संगठन मंत्री', 'National Organizing Secretary'),
                    (27, 'राष्ट्रीय संगठन सचिव', 'National Organization Secretary'),
                    (28, 'सदस्यता अभियान प्रभारी', 'Membership Campaign Head'),
                    (29, 'संगठन विस्तार प्रभारी', 'Organization Expansion Head'),
                    (30, 'जनसंपर्क प्रभारी', 'Public Relations Head'),
                    (31, 'समाज संपर्क प्रभारी', 'Community Outreach Head'),
                    (32, 'राष्ट्रीय समन्वय सचिव', 'National Coordination Secretary'),
                    (33, 'राज्य प्रभारी', 'State In-charge'),
                    (34, 'संभाग प्रभारी', 'Division In-charge'),
                    (35, 'जिला संगठन प्रभारी', 'District Organization Head'),
                ],
            },
            {
                'name': 'C. शिक्षा एवं प्रतिभा विकास विभाग (36–43)',
                'rows': [
                    (36, 'राष्ट्रीय शिक्षा अध्यक्ष', 'National Education Chairman'),
                    (37, 'शिक्षा प्रकोष्ठ प्रभारी', 'Education Cell Head'),
                    (38, 'छात्र संगठन प्रभारी', 'Student Wing Head'),
                    (39, 'युवा शिक्षा प्रभारी', 'Youth Education Head'),
                    (40, 'छात्रवृत्ति प्रभारी', 'Scholarship Coordinator'),
                    (41, 'प्रतियोगी परीक्षा मार्गदर्शन प्रभारी', 'Competitive Exam Guidance Head'),
                    (42, 'प्रतिभा सम्मान प्रभारी', 'Talent Recognition Head'),
                    (43, 'कैरियर मार्गदर्शन प्रभारी', 'Career Guidance Head'),
                ],
            },
            {
                'name': 'D. युवा एवं महिला विभाग (44–53)',
                'rows': [
                    (44, 'राष्ट्रीय युवा अध्यक्ष', 'National Youth President'),
                    (45, 'राष्ट्रीय युवा उपाध्यक्ष', 'National Youth Vice President'),
                    (46, 'राष्ट्रीय युवा महासचिव', 'National Youth General Secretary'),
                    (47, 'राष्ट्रीय युवा संगठन मंत्री', 'National Youth Organizing Secretary'),
                    (48, 'राष्ट्रीय महिला अध्यक्ष', 'National Women President'),
                    (49, 'राष्ट्रीय महिला उपाध्यक्ष', 'National Women Vice President'),
                    (50, 'राष्ट्रीय महिला महासचिव', 'National Women General Secretary'),
                    (51, 'राष्ट्रीय महिला संगठन मंत्री', 'National Women Organizing Secretary'),
                    (52, 'महिला सशक्तिकरण प्रभारी', 'Women Empowerment Head'),
                    (53, 'बाल एवं संस्कार विकास प्रभारी', 'Child & Cultural Development Head'),
                ],
            },
            {
                'name': 'E. सामाजिक सेवा एवं कल्याण विभाग (54–63)',
                'rows': [
                    (54, 'राष्ट्रीय समाज सेवा अध्यक्ष', 'National Social Service Chairman'),
                    (55, 'स्वास्थ्य सेवा प्रभारी', 'Health Services Head'),
                    (56, 'चिकित्सा सहायता प्रभारी', 'Medical Assistance Head'),
                    (57, 'गरीब कल्याण प्रभारी', 'Poor Welfare Head'),
                    (58, 'विवाह परिचय सम्मेलन प्रभारी', 'Matrimonial Meet Coordinator'),
                    (59, 'सामूहिक विवाह प्रभारी', 'Mass Marriage Coordinator'),
                    (60, 'वरिष्ठ नागरिक सम्मान प्रभारी', 'Senior Citizens Welfare Head'),
                    (61, 'आपदा राहत प्रभारी', 'Disaster Relief Head'),
                    (62, 'रोजगार सहायता प्रभारी', 'Employment Assistance Head'),
                    (63, 'सामाजिक समरसता प्रभारी', 'Social Harmony Head'),
                ],
            },
            {
                'name': 'F. मीडिया एवं संचार विभाग (64–73)',
                'rows': [
                    (64, 'राष्ट्रीय मीडिया अध्यक्ष', 'National Media Chairman'),
                    (65, 'राष्ट्रीय मीडिया प्रभारी', 'National Media Head'),
                    (66, 'राष्ट्रीय प्रवक्ता', 'National Spokesperson'),
                    (67, 'सह प्रवक्ता', 'Deputy Spokesperson'),
                    (68, 'सोशल मीडिया प्रभारी', 'Social Media Head'),
                    (69, 'डिजिटल मीडिया प्रभारी', 'Digital Media Head'),
                    (70, 'वेबसाइट एवं तकनीकी प्रभारी', 'Website & Technical Head'),
                    (71, 'समाचार एवं प्रकाशन प्रभारी', 'News & Publication Head'),
                    (72, 'फोटोग्राफी एवं वीडियो प्रभारी', 'Photography & Video Head'),
                    (73, 'प्रेस एवं जनसंपर्क सचिव', 'Press & Public Relations Secretary'),
                ],
            },
            {
                'name': 'G. संस्कृति एवं धार्मिक गतिविधि विभाग (74–80)',
                'rows': [
                    (74, 'राष्ट्रीय सांस्कृतिक अध्यक्ष', 'National Cultural Chairman'),
                    (75, 'धार्मिक कार्यक्रम प्रभारी', 'Religious Events Head'),
                    (76, 'संस्कार कार्यक्रम प्रभारी', 'Values & Rituals Coordinator'),
                    (77, 'सांस्कृतिक कार्यक्रम संयोजक', 'Cultural Events Coordinator'),
                    (78, 'साहित्य एवं कला प्रभारी', 'Literature & Arts Head'),
                    (79, 'सम्मेलन एवं समारोह प्रभारी', 'Conference & Ceremony Head'),
                    (80, 'इतिहास एवं धरोहर प्रभारी', 'History & Heritage Head'),
                ],
            },
        ],
    },
    {
        'id': 'level3',
        'badge': 'LEVEL 3',
        'title': 'राज्य, संभाग, जिला, नगर, ब्लॉक एवं ग्राम इकाइयाँ',
        'subtitle': 'State, Division, District, City, Block & Village Committees',
        'note': '',
        'groups': [
            {
                'name': 'A. राज्य स्तरीय इकाई (81–90)',
                'rows': [
                    (81, 'प्रदेश संरक्षक', 'State Patron'),
                    (82, 'प्रदेश अध्यक्ष', 'State President'),
                    (83, 'प्रदेश उपाध्यक्ष', 'State Vice President'),
                    (84, 'प्रदेश महासचिव', 'State General Secretary'),
                    (85, 'प्रदेश सचिव', 'State Secretary'),
                    (86, 'प्रदेश कोषाध्यक्ष', 'State Treasurer'),
                    (87, 'प्रदेश संगठन मंत्री', 'State Organizing Secretary'),
                    (88, 'प्रदेश मीडिया प्रभारी', 'State Media Head'),
                    (89, 'प्रदेश युवा अध्यक्ष', 'State Youth President'),
                    (90, 'प्रदेश महिला अध्यक्ष', 'State Women President'),
                ],
            },
            {
                'name': 'B. संभाग एवं जिला स्तरीय इकाई (91–103)',
                'rows': [
                    (91, 'संभागीय अध्यक्ष', 'Divisional President'),
                    (92, 'संभागीय महासचिव', 'Divisional General Secretary'),
                    (93, 'संभागीय संगठन प्रभारी', 'Divisional Organization Head'),
                    (94, 'जिला संरक्षक', 'District Patron'),
                    (95, 'जिला अध्यक्ष', 'District President'),
                    (96, 'जिला उपाध्यक्ष', 'District Vice President'),
                    (97, 'जिला महासचिव', 'District General Secretary'),
                    (98, 'जिला सचिव', 'District Secretary'),
                    (99, 'जिला कोषाध्यक्ष', 'District Treasurer'),
                    (100, 'जिला संगठन मंत्री', 'District Organizing Secretary'),
                    (101, 'जिला युवा अध्यक्ष', 'District Youth President'),
                    (102, 'जिला महिला अध्यक्ष', 'District Women President'),
                    (103, 'जिला मीडिया प्रभारी', 'District Media Head'),
                ],
            },
            {
                'name': 'C. नगर, ब्लॉक एवं तहसील स्तरीय इकाई (104–111)',
                'rows': [
                    (104, 'नगर अध्यक्ष', 'City President'),
                    (105, 'नगर उपाध्यक्ष', 'City Vice President'),
                    (106, 'नगर महासचिव', 'City General Secretary'),
                    (107, 'नगर सचिव', 'City Secretary'),
                    (108, 'ब्लॉक अध्यक्ष', 'Block President'),
                    (109, 'ब्लॉक महासचिव', 'Block General Secretary'),
                    (110, 'तहसील अध्यक्ष', 'Tehsil President'),
                    (111, 'तहसील संगठन मंत्री', 'Tehsil Organizing Secretary'),
                ],
            },
            {
                'name': 'D. ग्राम एवं वार्ड स्तरीय इकाई (112–115)',
                'rows': [
                    (112, 'ग्राम अध्यक्ष', 'Village President'),
                    (113, 'ग्राम उपाध्यक्ष', 'Village Vice President'),
                    (114, 'ग्राम सचिव', 'Village Secretary'),
                    (115, 'वार्ड अध्यक्ष', 'Ward President'),
                ],
            },
        ],
    },
]

ABOUT_APPOINTMENT_RULES = [
    'सभी पदाधिकारियों की नियुक्ति संगठन के स्वीकृत नियमों के अनुसार की जाएगी।',
    'प्रत्येक पदाधिकारी को नियुक्ति पत्र प्रदान किया जाएगा।',
    'प्रत्येक पदाधिकारी अपने निर्धारित विभाग एवं क्षेत्र की जिम्मेदारी निभाएगा।',
    'सभी इकाइयाँ अपनी मासिक गतिविधियों की रिपोर्ट उच्च इकाई को प्रस्तुत करेंगी।',
    'संगठन में पारदर्शिता, अनुशासन और आपसी सम्मान बनाए रखना अनिवार्य होगा।',
    'आर्थिक लेन-देन का उचित लेखा-जोखा रखा जाएगा।',
    'किसी भी पदाधिकारी को संगठन के नाम पर व्यक्तिगत लाभ लेने की अनुमति नहीं होगी।',
    'पदों की संख्या संगठन की वास्तविक आवश्यकता और कार्यक्षमता के अनुसार घटाई या बढ़ाई जा सकती है।',
]

ABOUT_TENURE_RULES = [
    ('प्रस्तावित कार्यकाल', '3 वर्ष।'),
    ('पुनर्नियुक्ति', 'संगठन के नियमों के अनुसार।'),
    ('बैठक', 'प्रत्येक माह अथवा आवश्यकता अनुसार।'),
    ('वार्षिक सम्मेलन', 'वर्ष में कम से कम एक बार।'),
    ('वित्तीय रिपोर्ट', 'प्रतिवर्ष प्रस्तुत की जाएगी।'),
    ('निर्णय प्रक्रिया', 'सभी महत्वपूर्ण निर्णय अधिकृत कार्यकारिणी के अनुमोदन से लिए जाएंगे।'),
]


def about_us(request):
    return render(request, 'about.html', {
        'objectives': ABOUT_OBJECTIVES,
        'levels': ABOUT_LEVELS,
        'appointment_rules': ABOUT_APPOINTMENT_RULES,
        'tenure_rules': ABOUT_TENURE_RULES,
        'office_address': 'Sehore, Madhya Pradesh',
    })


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

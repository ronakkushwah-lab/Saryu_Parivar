import sys
from datetime import date
from io import BytesIO

if sys.version_info >= (3, 14):
    from django.template.context import BaseContext

    def _compat_basecontext_copy(self):
        dup = object.__new__(type(self))
        dup.__dict__.update(self.__dict__)
        dup.dicts = self.dicts[:]
        return dup

    BaseContext.__copy__ = _compat_basecontext_copy

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from PIL import Image

from administration.models import CustomUser
from .models import (
    ArticleRequest,
    CandidateProfile,
    CommunityNewspaper,
    JobApplication,
    JobQuestion,
    JobVacancy,
)


def _dummy_image(name='pic.png'):
    buf = BytesIO()
    Image.new('RGB', (20, 20), (234, 106, 26)).save(buf, format='PNG')
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type='image/png')


def _dummy_pdf(name='resume.pdf'):
    return SimpleUploadedFile(name, b'%PDF-1.4\n%Test PDF\n%%EOF', content_type='application/pdf')


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
)
class DashboardWebTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='suresh_9876500001',
            email='suresh@example.com',
            first_name='Suresh',
            last_name='Pandey',
            father_name='Dinesh Pandey',
            native_village='Ayodhya',
            district='Ayodhya',
            tehsil='Sadar',
            current_address='Indore',
            phone_number='9876500001',
            password='User@1234',
            is_profile_complete=True,
        )
        self.other_user = CustomUser.objects.create_user(
            username='priya_9876500002',
            email='priya@example.com',
            first_name='Priya',
            last_name='Dubey',
            father_name='Rakesh Dubey',
            native_village='Varanasi',
            district='Varanasi',
            tehsil='Pindra',
            current_address='Bhopal',
            phone_number='9876500002',
            password='User@1234',
            is_profile_complete=True,
        )
        self.candidate = CandidateProfile.objects.create(
            user=self.other_user,
            candidate_name='Priya Dubey',
            gender='Female',
            height='5 ft 4 in',
            education='MBA',
            occupation='Analyst',
            father_name='Rakesh Dubey',
            date_of_birth=date(1998, 5, 12),
            gotra='Kashyap',
            birth_place='Varanasi',
            father_or_guardian_occupation='Business',
            city='Bhopal',
            current_address='Bhopal MP',
            phone_number='9876500002',
            marriage_profile_pic=_dummy_image('priya.png'),
        )
        self.newspaper = CommunityNewspaper.objects.create(
            title='Saryuparin Sandesh',
            edition_name='Oct 2026',
            edition_date=date(2026, 10, 15),
            pdf_file=_dummy_pdf('oct2026.pdf'),
            is_featured=True,
            pages_count=3,
        )

    def test_unauthenticated_redirects_on_all_dashboard_routes(self):
        routes = [
            '/dashboard/',
            '/dashboard/matrimonial/',
            '/dashboard/my_profile/',
            '/dashboard/directory/',
            '/dashboard/newspaper/',
            '/dashboard/jobs/',
            '/dashboard/jobs/new/',
            '/dashboard/onboarding/',
        ]
        for route in routes:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 302, f'{route} did not redirect')
            self.assertTrue(resp.url.startswith('/?next='), f'{route} redirected to {resp.url}')

    def test_dashboard_home_renders(self):
        self.client.force_login(self.user)
        resp = self.client.get('/dashboard/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Suresh')
        self.assertContains(resp, 'data-lang-toggle')

    def test_matrimonial_list_filter_and_profile_create(self):
        self.client.force_login(self.user)

        # List page
        resp = self.client.get('/dashboard/matrimonial/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Priya Dubey')

        # Filter count_only JSON
        resp = self.client.post('/dashboard/matrimonial/', {
            'gender': 'Female',
            'count_only': '1',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['total_profiles'], 1)

        # Create own matrimonial profile
        resp = self.client.get('/dashboard/my_profile/')
        self.assertEqual(resp.status_code, 200)
        resp = self.client.post('/dashboard/my_profile/', {
            'candidate_name': 'Suresh Pandey',
            'gender': 'Male',
            'height': '5 ft 9 in',
            'education': 'B.Tech',
            'occupation': 'Engineer',
            'father_name': 'Dinesh Pandey',
            'date_of_birth': '1997-04-10',
            'gotra': 'Bharadwaj',
            'birth_place': 'Ayodhya',
            'father_or_guardian_occupation': 'Teacher',
            'city': 'Indore',
            'current_address': 'Indore MP',
            'phone_number': '9876500001',
            'marriage_profile_pic': _dummy_image('suresh.png'),
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(CandidateProfile.objects.filter(user=self.user).exists())

    def test_directory_search_and_filters(self):
        self.client.force_login(self.user)
        resp = self.client.get('/dashboard/directory/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Priya Dubey')

        resp = self.client.get('/dashboard/directory/', {'q': 'Priya'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Priya Dubey')

        resp = self.client.get('/dashboard/directory/', {'village': self.other_user.native_village})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Priya Dubey')

    def test_newspaper_reader_download_and_article_request(self):
        self.client.force_login(self.user)
        resp = self.client.get('/dashboard/newspaper/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'openPaperReader')
        self.assertContains(resp, 'pdf.min.js')

        # Submit article request
        resp = self.client.post('/dashboard/newspaper/', {
            'action': 'article_request',
            'topic': 'Samaj Youth Meet',
            'details': 'Details about upcoming youth conference.',
        })
        self.assertEqual(resp.status_code, 200)
        art = ArticleRequest.objects.get(author=self.user, topic='Samaj Youth Meet')

        # Reply to article request
        resp = self.client.post('/dashboard/newspaper/', {
            'action': 'article_reply',
            'request_id': art.id,
            'message': 'Please publish in next edition.',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(art.comments.count(), 1)

    def test_jobs_create_apply_duplicate_guard_and_applicants(self):
        self.client.force_login(self.user)

        # Create job with custom question
        resp = self.client.post('/dashboard/jobs/new/', {
            'role': 'Accountant',
            'organisation': 'Saryu Trust',
            'location': 'Indore',
            'job_type': 'Full time',
            'description': 'Manage trust accounts.',
            'question_label': ['Years of experience'],
            'question_type': ['text'],
            'question_choices': [''],
            'question_required': ['1'],
        })
        self.assertEqual(resp.status_code, 302)
        vacancy = JobVacancy.objects.get(poster=self.user, role='Accountant')
        question = JobQuestion.objects.get(vacancy=vacancy)

        # Other user views & applies
        self.client.force_login(self.other_user)
        resp = self.client.get(f'/dashboard/jobs/{vacancy.id}/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Accountant')

        resp = self.client.post(f'/dashboard/jobs/{vacancy.id}/apply/', {
            'full_legal_name': 'Priya Dubey',
            'contact_number': '9876543210',
            'current_address': 'Vijay Nagar, Indore',
            'permanent_address': 'Civil Lines, Gorakhpur',
            'online_profile': 'https://linkedin.com/in/priya',
            'total_experience': '3 Years',
            'relevant_experience': '2 Years',
            'expected_salary': '₹25,000 / month',
            'notice_period': 'Immediate',
            'academics': 'B.Com',
            'resume': _dummy_pdf('priya_cv.pdf'),
            f'answer_{question.id}': '3 years',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(JobApplication.objects.filter(vacancy=vacancy, applicant=self.other_user).count(), 1)

        # Duplicate application prevented
        resp = self.client.post(f'/dashboard/jobs/{vacancy.id}/apply/', {
            'full_legal_name': 'Priya Dubey',
            'contact_number': '9876543210',
            'current_address': 'Vijay Nagar, Indore',
            'permanent_address': 'Civil Lines, Gorakhpur',
            'total_experience': '3 Years',
            'relevant_experience': '2 Years',
            'expected_salary': '₹25,000 / month',
            'notice_period': 'Immediate',
            'academics': 'B.Com',
            'resume': _dummy_pdf('priya_cv2.pdf'),
            f'answer_{question.id}': '3 years',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(JobApplication.objects.filter(vacancy=vacancy, applicant=self.other_user).count(), 1)

        # Non-owner cannot view applicants
        resp = self.client.get(f'/dashboard/jobs/{vacancy.id}/applicants/')
        self.assertEqual(resp.status_code, 302)

        # Owner views applicants & closes job
        self.client.force_login(self.user)
        resp = self.client.get(f'/dashboard/jobs/{vacancy.id}/applicants/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Priya Dubey')

        resp = self.client.post(f'/dashboard/jobs/{vacancy.id}/applicants/', {'is_open': '0'})
        self.assertEqual(resp.status_code, 302)
        vacancy.refresh_from_db()
        self.assertFalse(vacancy.is_open)

    def test_onboarding_invite_creation_and_duplicate_rejection(self):
        self.client.force_login(self.user)
        resp = self.client.get('/dashboard/onboarding/')
        self.assertEqual(resp.status_code, 200)

        # Valid referral invite
        resp = self.client.post('/dashboard/onboarding/', {
            'name': 'Rohan Sharma',
            'phone_number': '9876500099',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Rohan Sharma')
        self.assertTrue(CustomUser.objects.filter(phone_number='9876500099', referred_by=self.user).exists())

        # Duplicate phone rejected
        resp = self.client.post('/dashboard/onboarding/', {
            'name': 'Duplicate Person',
            'phone_number': '9876500099',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'already registered')

    def test_onboarding_with_photo_preloads_on_complete_profile(self):
        buf = BytesIO()
        Image.new('RGB', (20, 20), color='orange').save(buf, format='PNG')
        pic = SimpleUploadedFile('onboard.png', buf.getvalue(), content_type='image/png')

        self.client.force_login(self.user)
        resp = self.client.post('/dashboard/onboarding/', {
            'name': 'Suresh Mishra',
            'phone_number': '9876500088',
            'profile_pic': pic,
        })
        self.assertEqual(resp.status_code, 200)
        invited = CustomUser.objects.get(phone_number='9876500088')
        self.assertTrue(bool(invited.profile_pic))

        # Invited user sees preloaded photo and can complete profile without re-uploading
        self.client.force_login(invited)
        get_resp = self.client.get('/complete-profile/')
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, invited.profile_pic.url)

        post_resp = self.client.post('/complete-profile/', {
            'first_name': 'Suresh',
            'last_name': 'Mishra',
            'father_name': 'Ramesh Mishra',
            'native_village': 'Basti',
            'district': 'Basti',
            'tehsil': 'Harraiya',
            'current_address': 'Indore MP',
            'phone_number': '9876500088',
        })
        self.assertEqual(post_resp.status_code, 302)
        invited.refresh_from_db()
        self.assertTrue(invited.is_profile_complete)
        self.assertTrue(bool(invited.profile_pic))

    def test_directory_pii_hidden_for_regular_user_and_visible_with_permission(self):
        self.other_user.current_address = '123 Secret Lane, Indore'
        self.other_user.save(update_fields=['current_address'])

        # Normal user cannot see PII in HTML or JSON
        self.client.force_login(self.user)
        resp = self.client.get('/dashboard/directory/')
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, 'Contact &amp; Address Protected')
        self.assertNotContains(resp, '123 Secret Lane, Indore')
        self.assertNotContains(resp, self.other_user.phone_number)

        json_resp = self.client.get('/dashboard/directory/?format=json')
        self.assertEqual(json_resp.status_code, 200)
        payload = json_resp.json()
        self.assertFalse(payload['can_view_pii'])
        for m in payload['members']:
            self.assertEqual(m['phone_number'], '')
            self.assertEqual(m['current_address'], '')

        # Grant can_view_directory_pii -> PII becomes visible
        self.user.can_view_directory_pii = True
        self.user.save(update_fields=['can_view_directory_pii'])
        resp = self.client.get('/dashboard/directory/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '123 Secret Lane, Indore')
        self.assertContains(resp, self.other_user.phone_number)

    def test_about_us_page_public_and_authenticated(self):
        # Anonymous visitor (from login page)
        resp = self.client.get('/about/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'SARYU BRAHMIN SAMAJ PARIVAR')
        self.assertContains(resp, 'Sehore, Madhya Pradesh')
        self.assertContains(resp, 'Ward President')

        # Logged-in member
        self.client.force_login(self.user)
        resp = self.client.get('/about/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Back to Dashboard')

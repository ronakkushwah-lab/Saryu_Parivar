import json
import sys
from datetime import timedelta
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
from django.utils import timezone
from PIL import Image

from .models import AppRelease, CustomUser, SamajEvent, UserOTP


def _dummy_image(name='test.png'):
    buf = BytesIO()
    Image.new('RGB', (20, 20), (234, 106, 26)).save(buf, format='PNG')
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type='image/png')


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
)
class AdministrationWebTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.password = 'Saryu@1234'
        self.member = CustomUser.objects.create_user(
            username='rahul_9876543210',
            email='rahul@example.com',
            first_name='Rahul',
            last_name='Tiwari',
            phone_number='9876543210',
            password=self.password,
            is_profile_complete=True,
        )
        self.first_time_user = CustomUser.objects.create(
            username='amit_9123456789',
            first_name='Amit',
            last_name='Shukla',
            phone_number='9123456789',
            is_profile_complete=False,
        )
        self.first_time_user.ensure_invite_token()
        self.first_time_user.set_unusable_password()
        self.first_time_user.save()

    def test_homepage_renders_login_and_language_toggle(self):
        SamajEvent.objects.create(title='Annual Meet', date_of_event=timezone.now().date())
        SamajEvent.objects.create(title='Past Event', date_of_event=timezone.now().date() - timedelta(days=5))
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'data-lang-toggle')
        self.assertContains(resp, 'Forgot password?')
        self.assertContains(resp, 'First-time OTP')
        self.assertContains(resp, 'Annual Meet')
        self.assertNotContains(resp, 'Past Event')

    def test_password_login_success_and_failures(self):
        # Unregistered phone
        resp = self.client.post('/login-password/', {'phone_number': '9999999999', 'password': self.password})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/')

        # Wrong password
        resp = self.client.post('/login-password/', {'phone_number': '9876543210', 'password': 'WrongPassword1!'})
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

        # User with no password yet -> redirects to /?login=otp
        resp = self.client.post('/login-password/', {'phone_number': '9123456789', 'password': self.password})
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login=otp', resp.url)

        # Valid login -> /dashboard/
        resp = self.client.post('/login-password/', {'phone_number': '9876543210', 'password': self.password})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/dashboard/')

    def test_send_otp_validations_and_default_otp(self):
        # Invalid phone
        resp = self.client.post(
            '/send_otp/',
            data=json.dumps({'phone_number': '123', 'purpose': 'first'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)

        # Unregistered phone
        resp = self.client.post(
            '/send_otp/',
            data=json.dumps({'phone_number': '9998887776', 'purpose': 'first'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 404)

        # First-time OTP for user who already has password -> 400
        resp = self.client.post(
            '/send_otp/',
            data=json.dumps({'phone_number': '9876543210', 'purpose': 'first'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)

        # Valid First-time OTP request
        resp = self.client.post(
            '/send_otp/',
            data=json.dumps({'phone_number': '9123456789', 'purpose': 'first'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()['success'])
        self.assertTrue(UserOTP.objects.filter(user=self.first_time_user, otp_code='123456').exists())

    def test_verify_otp_and_set_password_flow(self):
        UserOTP.generate_otp(self.first_time_user)

        # Wrong OTP -> redirects to / with error message
        resp = self.client.post('/verify_otp/', {
            'otp_phone_number': '9123456789',
            'otp': '000000',
            'purpose': 'first',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/')
        self.assertNotIn('_auth_user_id', self.client.session)

        # Correct OTP -> /set-password/
        resp = self.client.post('/verify_otp/', {
            'otp_phone_number': '9123456789',
            'otp': '123456',
            'purpose': 'first',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/set-password/')

        # Set password -> logs in and redirects to /complete-profile/ (since incomplete)
        resp = self.client.post('/set-password/', {
            'password': 'NewUser@123',
            'confirm_password': 'NewUser@123',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/complete-profile/')

    def test_expired_otp_rejected(self):
        otp = UserOTP.generate_otp(self.member)
        otp.expires_at = timezone.now() - timedelta(minutes=1)
        otp.save()
        resp = self.client.post('/verify_otp/', {
            'otp_phone_number': '9876543210',
            'otp': '123456',
            'purpose': 'forgot',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invite_link_and_profile_completion_middleware(self):
        # Invite page renders
        resp = self.client.get(f'/invite/{self.first_time_user.invite_token}/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '9123456789')

        # Incomplete user logged in is redirected from /dashboard/ to /complete-profile/
        self.client.force_login(self.first_time_user)
        resp = self.client.get('/dashboard/')
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/complete-profile/', resp.url)

        # /app-version/ remains accessible even for incomplete profile
        resp = self.client.get('/app-version/')
        self.assertEqual(resp.status_code, 200)

        # Submitting without profile_pic must fail and keep is_profile_complete=False
        no_pic_resp = self.client.post('/complete-profile/', {
            'first_name': 'Amit',
            'last_name': 'Shukla',
            'father_name': 'Ramesh Shukla',
            'native_village': 'Rampur',
            'district': 'Indore',
            'tehsil': 'Indore',
            'current_address': 'Vijay Nagar, Indore',
            'phone_number': '9123456789',
        })
        self.assertEqual(no_pic_resp.status_code, 200)
        self.first_time_user.refresh_from_db()
        self.assertFalse(self.first_time_user.is_profile_complete)

        # Complete profile -> unlocks /dashboard/
        resp = self.client.post('/complete-profile/', {
            'first_name': 'Amit',
            'last_name': 'Shukla',
            'father_name': 'Ramesh Shukla',
            'native_village': 'Rampur',
            'district': 'Indore',
            'tehsil': 'Indore',
            'current_address': 'Vijay Nagar, Indore',
            'phone_number': '9123456789',
            'profile_pic': _dummy_image(),
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/dashboard/')
        self.first_time_user.refresh_from_db()
        self.assertTrue(self.first_time_user.is_profile_complete)

    def test_edit_account_and_logout(self):
        self.client.force_login(self.member)
        resp = self.client.get('/account/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Edit Account Profile')

        resp = self.client.post('/account/', {
            'first_name': 'Rahul',
            'last_name': 'Tiwari',
            'father_name': 'Mahesh Tiwari',
            'native_village': 'Rewa',
            'district': 'Rewa',
            'tehsil': 'Huzur',
            'current_address': 'Indore MP',
            'phone_number': '9876543210',
        })
        self.assertEqual(resp.status_code, 302)
        self.member.refresh_from_db()
        self.assertEqual(self.member.district, 'Rewa')

        resp = self.client.get('/logout/')
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_app_version_endpoint(self):
        resp = self.client.get('/app-version/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {'version_code': 0})

        AppRelease.objects.create(
            version_code=2,
            version_name='1.1',
            apk_url='https://example.com/app-v1.1.apk',
            release_notes='Bug fixes',
            is_active=True,
        )
        resp = self.client.get('/app-version/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['version_code'], 2)
        self.assertEqual(data['version_name'], '1.1')

    def test_branded_admin_login_and_dashboard(self):
        resp = self.client.get('/admin/login/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'custom_admin.css')

        admin_user = CustomUser.objects.create_superuser(
            username='superadmin',
            email='admin@example.com',
            password='AdminPassword@123',
        )
        self.client.force_login(admin_user)
        resp = self.client.get('/admin/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Saryu Pariwar')


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
)
class AdminPortalTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.superuser = CustomUser.objects.create_superuser(
            username='admin_root',
            email='root@example.com',
            password='AdminPassword@123',
        )
        self.regular_user = CustomUser.objects.create_user(
            username='member_9876543211',
            email='member@example.com',
            first_name='Mahesh',
            last_name='Tiwari',
            phone_number='9876543211',
            password='User@1234',
            is_profile_complete=True,
        )

    def test_non_staff_blocked_and_superuser_allowed(self):
        # Regular member cannot access /admin/
        self.client.force_login(self.regular_user)
        resp = self.client.get('/admin/')
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/admin/login/', resp.url)

        # Superuser can access /admin/ with branded CSS & portal link
        self.client.force_login(self.superuser)
        resp = self.client.get('/admin/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'custom_admin.css')
        self.assertContains(resp, '/dashboard/')

    def test_all_admin_changelists_and_add_views_load(self):
        self.client.force_login(self.superuser)
        admin_urls = [
            '/admin/administration/customuser/',
            '/admin/administration/customuser/add/',
            '/admin/administration/customuser/bulk-register/',
            '/admin/administration/apprelease/',
            '/admin/administration/apprelease/add/',
            '/admin/administration/samajevent/',
            '/admin/administration/samajevent/add/',
            '/admin/administration/samajgallery/',
            '/admin/administration/promotion/',
            '/admin/administration/testimonial/',
            '/admin/dashboard/candidateprofile/',
            '/admin/dashboard/communitynewspaper/',
            '/admin/dashboard/communitynewspaper/add/',
            '/admin/dashboard/articlerequest/',
            '/admin/dashboard/jobvacancy/',
            '/admin/dashboard/jobapplication/',
        ]
        for url in admin_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f'{url} returned {resp.status_code}')

    def test_admin_user_create_and_referral_filter(self):
        self.client.force_login(self.superuser)

        # Create member via AdminMemberForm (with ReferralInline management form)
        resp = self.client.post('/admin/administration/customuser/add/', {
            'first_name': 'Karan',
            'last_name': 'Sharma',
            'phone_number': '9876501234',
            'referred_by': self.regular_user.id,
            'is_profile_complete': '',
            'referrals-TOTAL_FORMS': '0',
            'referrals-INITIAL_FORMS': '0',
            'referrals-MIN_NUM_FORMS': '0',
            'referrals-MAX_NUM_FORMS': '1000',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(CustomUser.objects.filter(phone_number='9876501234', referred_by=self.regular_user).exists())

        # Referral filter works
        resp_ref = self.client.get('/admin/administration/customuser/', {'referral': 'referred'})
        self.assertEqual(resp_ref.status_code, 200)
        self.assertContains(resp_ref, 'Karan')

    def test_admin_bulk_csv_register(self):
        self.client.force_login(self.superuser)
        csv_bytes = (
            b'name,phone_number,district\n'
            b'Anil Mishra,9876509988,Indore\n'
        )
        csv_file = SimpleUploadedFile('members.csv', csv_bytes, content_type='text/csv')
        resp = self.client.post('/admin/administration/customuser/bulk-register/', {'csv_file': csv_file})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(CustomUser.objects.filter(phone_number='9876509988', first_name='Anil').exists())

    def test_admin_bulk_xlsx_register_with_password(self):
        import io
        import openpyxl

        self.client.force_login(self.superuser)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Admin Bulk CSV Format'
        ws.append(['name', 'phone_number', 'father_name', 'district', 'current_address', 'password', 'referred_by_id', 'profile_pic'])
        ws.append(['Ramesh Tiwari', '9876507766', 'Suresh Tiwari', 'Ayodhya', 'Civil Lines', 'Saryu@1234', str(self.regular_user.id), 'user_profile_pics/member_001.png'])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)

        xlsx_file = SimpleUploadedFile(
            'members.xlsx',
            buf.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        resp = self.client.post('/admin/administration/customuser/bulk-register/', {'csv_file': xlsx_file})
        self.assertEqual(resp.status_code, 200)
        created_user = CustomUser.objects.get(phone_number='9876507766')
        self.assertTrue(created_user.check_password('Saryu@1234'))
        self.assertTrue(created_user.is_profile_complete)
        self.assertEqual(created_user.referred_by_id, self.regular_user.id)
        self.assertEqual(str(created_user.profile_pic), 'user_profile_pics/member_001.png')

    def test_bulk_pdf_register(self):
        self.client.force_login(self.superuser)
        stream = b'BT /F1 12 Tf 50 750 Td (name,phone_number) Tj 0 -20 Td (Mohan Dubey,9876508899) Tj ET'
        objs = [
            b'1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n',
            b'2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n',
            b'3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n',
            f'4 0 obj << /Length {len(stream)} >> stream\n'.encode() + stream + b'\nendstream endobj\n',
            b'5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n',
        ]
        pdf_bytes = b'%PDF-1.4\n'
        offsets = []
        for obj in objs:
            offsets.append(len(pdf_bytes))
            pdf_bytes += obj
        xref_pos = len(pdf_bytes)
        pdf_bytes += f'xref\n0 {len(objs) + 1}\n0000000000 65535 f \n'.encode()
        for off in offsets:
            pdf_bytes += f'{off:010d} 00000 n \n'.encode()
        pdf_bytes += f'trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF'.encode()

        pdf_file = SimpleUploadedFile('members.pdf', pdf_bytes, content_type='application/pdf')
        resp = self.client.post('/dashboard/manage/users/', {'action': 'bulk_upload', 'csv_file': pdf_file})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(CustomUser.objects.filter(phone_number='9876508899', first_name='Mohan').exists())

    def test_admin_app_release_updates_app_version_endpoint(self):
        self.client.force_login(self.superuser)
        resp = self.client.post('/admin/administration/apprelease/add/', {
            'version_code': 5,
            'version_name': '1.4',
            'apk_url': 'https://github.com/ronakkushwah-lab/Saryu_Parivar/releases/download/v1.4/app-release.apk',
            'release_notes': 'Admin test release',
            'is_active': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        ver_resp = self.client.get('/app-version/')
        self.assertEqual(ver_resp.status_code, 200)
        self.assertEqual(ver_resp.json()['version_code'], 5)

    def test_client_admin_portal_login_and_role_permissions(self):
        client_admin = CustomUser.objects.create_user(
            username='client_admin',
            email='client_admin@example.com',
            first_name='Client',
            last_name='Admin',
            password='Client@1234',
            is_staff=True,
            is_superuser=False,
            is_profile_complete=False,
        )

        # Superuser cannot log in via User Portal
        su_resp = self.client.post('/login-password/', {
            'phone_number': self.superuser.username,
            'password': 'Admin@1234',
        })
        self.assertEqual(su_resp.status_code, 302)
        self.assertEqual(su_resp.url, '/')

        # Client Admin logs in via User Portal with username and stays in /dashboard/
        ca_resp = self.client.post('/login-password/', {
            'phone_number': 'client_admin',
            'password': 'Client@1234',
        })
        self.assertEqual(ca_resp.status_code, 302)
        self.assertEqual(ca_resp.url, '/dashboard/')

        # Client Admin sees Manage link on /dashboard/ and can open all /dashboard/manage/ pages
        dash_resp = self.client.get('/dashboard/')
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, '/dashboard/manage/')
        for m_url in (
            '/dashboard/manage/',
            '/dashboard/manage/users/',
            '/dashboard/manage/matrimonial/',
            '/dashboard/manage/newspaper/',
            '/dashboard/manage/content/',
            '/dashboard/manage/jobs/',
        ):
            self.assertEqual(self.client.get(m_url).status_code, 200, f'{m_url} failed')

        # Regular member cannot access /dashboard/manage/
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.get('/dashboard/manage/').status_code, 403)
        self.assertNotContains(self.client.get('/dashboard/'), '/dashboard/manage/')

        # Granting can_manage_users unlocks ONLY Members & Bulk Upload
        self.regular_user.can_manage_users = True
        self.regular_user.save(update_fields=['can_manage_users'])
        self.assertContains(self.client.get('/dashboard/'), '/dashboard/manage/')
        self.assertEqual(self.client.get('/dashboard/manage/users/').status_code, 200)
        self.assertEqual(self.client.get('/dashboard/manage/jobs/').status_code, 403)

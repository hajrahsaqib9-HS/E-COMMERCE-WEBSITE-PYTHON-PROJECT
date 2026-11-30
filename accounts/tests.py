
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.auth import get_user
from django.http import HttpResponse

from .models import UserProfile
from .forms import SignupForm, UserProfileForm


class AccountsModuleTests(TestCase):

    def setUp(self):
        """Create a customer for testing."""

        self.user = User.objects.create_user(
            username='testcustomer',
            password='StrongPass123!xyz',
            email='customer@example.com',
            first_name='Test',
            last_name='Customer'
        )

        self.profile = UserProfile.objects.create(
            user=self.user,
            phone_number='03001234567',
            address='Lahore, Pakistan'
        )

    # ==========================================
    # 1. SIGNUP TESTS
    # ==========================================

    def test_signup_page_opens(self):
        response = self.client.get(
            reverse('accounts:signup')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/signup.html')

    def test_signup_success(self):
        response = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'newcustomer',
                'first_name': 'New',
                'last_name': 'Customer',
                'email': 'new@example.com',
                'password1': 'StrongPass123!xyz',
                'password2': 'StrongPass123!xyz',
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            User.objects.filter(username='newcustomer').exists()
        )
        self.assertTrue(
            UserProfile.objects.filter(
                user__username='newcustomer'
            ).exists()
        )

    def test_signup_duplicate_email(self):
        form = SignupForm(data={
            'username': 'anothercustomer',
            'first_name': 'Another',
            'last_name': 'Customer',
            'email': 'CUSTOMER@example.com',
            'password1': 'StrongPass123!xyz',
            'password2': 'StrongPass123!xyz',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_signup_password_mismatch(self):
        form = SignupForm(data={
            'username': 'passwordtest',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'password@example.com',
            'password1': 'StrongPass123!xyz',
            'password2': 'DifferentPass123!xyz',
        })

        self.assertFalse(form.is_valid())

    # ==========================================
    # 2. LOGIN TESTS
    # ==========================================

    def test_login_page_opens(self):
        response = self.client.get(
            reverse('accounts:login')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_login_success(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testcustomer',
                'password': 'StrongPass123!xyz',
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            self.user.pk
        )

    def test_login_invalid_password(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testcustomer',
                'password': 'WrongPassword123!',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            self.client.session.get('_auth_user_id')
        )

    
    # ==========================================
    # 3. LOGOUT TESTS
    # ==========================================

    def test_logout_success(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:logout')
        )

        self.assertRedirects(
            response,
            reverse('home')
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_logout_get_not_allowed(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('accounts:logout')
        )

        self.assertEqual(response.status_code, 405)

    # ==========================================
    # 4. PROFILE TESTS
    # ==========================================

    def test_profile_requires_login(self):
        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            reverse('accounts:login'),
            response.url
        )

    def test_profile_page_displays(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/profile.html'
        )

        self.assertContains(response, 'testcustomer')
        self.assertContains(response, 'customer@example.com')

    # ==========================================
    # 5. UPDATE PROFILE TESTS
    # ==========================================

    def test_update_profile_success(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'phone_number': '03111234567',
                'address': 'Islamabad, Pakistan',
            }
        )

        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.phone_number,
            '03111234567'
        )

        self.assertEqual(
            self.profile.address,
            'Islamabad, Pakistan'
        )

    def test_update_profile_invalid_phone(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'phone_number': 'ABC123',
                'address': 'Lahore, Pakistan',
            }
        )

        self.assertEqual(response.status_code, 200)

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.phone_number,
            '03001234567'
        )

    def test_update_profile_requires_login(self):
        response = self.client.get(
            reverse('accounts:update_profile')
        )

        self.assertEqual(response.status_code, 302)

    # ==========================================
    # 4. PROFILE TESTS
    # ==========================================

    def test_profile_requires_login(self):
        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            reverse('accounts:login'),
            response.url
        )

    def test_profile_page_displays(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/profile.html'
        )

        self.assertContains(response, 'testcustomer')
        self.assertContains(response, 'customer@example.com')

    # ==========================================
    # 5. UPDATE PROFILE TESTS
    # ==========================================

    def test_update_profile_success(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'phone_number': '03111234567',
                'address': 'Islamabad, Pakistan',
            }
        )

        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.phone_number,
            '03111234567'
        )

        self.assertEqual(
            self.profile.address,
            'Islamabad, Pakistan'
        )

    def test_update_profile_invalid_phone(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'phone_number': 'ABC123',
                'address': 'Lahore, Pakistan',
            }
        )

        self.assertEqual(response.status_code, 200)

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.phone_number,
            '03001234567'
        )

    def test_update_profile_requires_login(self):
        response = self.client.get(
            reverse('accounts:update_profile')
        )

        self.assertEqual(response.status_code, 302)

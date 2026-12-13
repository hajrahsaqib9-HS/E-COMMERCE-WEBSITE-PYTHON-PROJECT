"""Unit tests for the customer accounts application."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import UserProfile
from .forms import SignupForm
# pylint: disable=no-member
User = get_user_model()


class AccountsModuleTests(TestCase):
    """Test customer signup, login, logout, and profile functionality."""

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
        """Test that the signup page loads successfully."""
        response = self.client.get(
            reverse('accounts:signup')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/signup.html'
        )

    def test_signup_success(self):
        """Test successful customer registration."""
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
            User.objects.filter(
                username='newcustomer'
            ).exists()
        )

        self.assertTrue(
            UserProfile.objects.filter(
                user__username='newcustomer'
            ).exists()
        )

    def test_signup_duplicate_email(self):
        """Test that duplicate email addresses are rejected."""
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
        """Test that mismatched passwords are rejected."""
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
        """Test that the login page loads successfully."""
        response = self.client.get(
            reverse('accounts:login')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/login.html'
        )

    def test_login_success(self):
        """Test successful customer login."""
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
        """Test login rejection with an incorrect password."""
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
        """Test successful customer logout."""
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
        """Test that GET requests cannot log out customers."""
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('accounts:logout')
        )

        self.assertEqual(response.status_code, 405)

    # ==========================================
    # 4. PROFILE TESTS
    # ==========================================

    def test_profile_requires_login(self):
        """Test that customer profiles require authentication."""
        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse('accounts:login'),
            response.url
        )

    def test_profile_page_displays(self):
        """Test that the profile page displays customer details."""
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
        """Test successful customer profile updates."""
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'first_name': 'Updated',
                'last_name': 'Customer',
                'phone_number': '03111234567',
                'address': 'Islamabad, Pakistan',
            }
        )

        if response.status_code == 200:
            print(
                "PROFILE FORM ERRORS:",
                response.context['form'].errors
            )

        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

        self.profile.refresh_from_db()
        self.user.refresh_from_db()

        self.assertEqual(
            self.profile.phone_number,
            '03111234567'
        )

        self.assertEqual(
            self.profile.address,
            'Islamabad, Pakistan'
        )

        self.assertEqual(
            self.user.first_name,
            'Updated'
        )

        self.assertEqual(
            self.user.last_name,
            'Customer'
        )

    def test_update_profile_invalid_phone(self):
        """Test that invalid phone numbers are rejected."""
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:update_profile'),
            {
                'first_name': 'Test',
                'last_name': 'Customer',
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
        """Test that profile updates require authentication."""
        response = self.client.get(
            reverse('accounts:update_profile')
        )

        self.assertEqual(response.status_code, 302)

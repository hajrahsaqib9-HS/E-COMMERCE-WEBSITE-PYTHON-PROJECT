
"""Forms for customer registration and profile management."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


User = get_user_model()


class SignupForm(UserCreationForm):
    """Handle customer registration with email and personal details."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email',
            'class': 'form-control'
        })
    )

    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Choose a username',
            'class': 'form-control'
        })
    )

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'First name',
            'class': 'form-control'
        })
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Last name',
            'class': 'form-control'
        })
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2'
        )

    def clean_email(self):
        """Validate email uniqueness and normalize its format."""

        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_username(self):
        """Validate username uniqueness."""

        username = self.cleaned_data['username'].strip()

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "This username is already taken. Please choose another."
            )

        return username

    def save(self, commit=True):
        """Save the registered customer."""

        user = super().save(commit=False)

        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()

        return user


class UserProfileForm(forms.ModelForm):
    """Allow customers to update their personal profile information."""

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter first name',
            'class': 'form-control'
        })
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter last name',
            'class': 'form-control'
        })
    )

    class Meta:
        model = UserProfile
        fields = ['phone_number', 'address']

        widgets = {
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter phone number',
                'class': 'form-control'
            }),

            'address': forms.Textarea(attrs={
                'placeholder': 'Enter delivery address',
                'class': 'form-control',
                'rows': 3
            })
        }

    def __init__(self, *args, **kwargs):
        """Initialize the form with the customer's existing details."""

        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name

    def clean_phone_number(self):
        """Validate the customer's phone number."""

        phone = self.cleaned_data.get('phone_number', '').strip()

        if phone and not phone.replace('+', '').replace(' ', '').isdigit():
            raise forms.ValidationError(
                "Please enter a valid phone number."
            )

        return phone

    def save(self, commit=True):
        """Save profile details and update the linked user account."""

        profile = super().save(commit=commit)

        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']

            if commit:
                self.user.save(
                    update_fields=['first_name', 'last_name']
                )

        return profile

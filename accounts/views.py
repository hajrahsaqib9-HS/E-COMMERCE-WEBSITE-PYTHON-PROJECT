"""Views for VELORA customer accounts."""

# pylint: disable=no-member
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.db import transaction, IntegrityError
from store.models import Product
from .models import UserProfile, WishlistItem
from .forms import SignupForm, UserProfileForm


# 1. CUSTOMER SIGNUP
def signup_view(request):
    """Register a new VELORA customer."""

    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
                    UserProfile.objects.create(user=user)

                login(request, user)
                messages.success(
                    request,
                    "Your VELORA account has been created successfully!"
                )

                if request.session.pop("cart_pending_login", False):
                    return redirect("cart:complete_pending_add")

                return redirect('accounts:profile')

            except IntegrityError:
                messages.error(
                    request,
                    "We could not create your account. Please try again."
                )

    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})

# 2. CUSTOMER LOGIN
def login_view(request):
    """Authenticate an existing customer."""

    if request.user.is_authenticated:
        if request.session.get("cart_pending_login"):
            return redirect("cart:complete_pending_add")
        return redirect("accounts:profile")

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.first_name or user.username}!"
            )

            if request.session.pop("cart_pending_login", False):
                return redirect("cart:complete_pending_add")

            return redirect('accounts:profile')

        messages.error(
            request,
            "Invalid username or password. Please try again."
        )

    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})

# 3. CUSTOMER LOGOUT
@login_required
@require_POST
def logout_view(request):
    """Log out the current customer."""

    logout(request)

    messages.success(
        request,
        "You have successfully logged out."
    )

    return redirect('home')


# 4. VIEW USER PROFILE
@login_required
def profile_view(request):
    """Display the current customer's profile."""

    profile, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        'accounts/profile.html',
        {'profile': profile}
    )



# 5. UPDATE USER PROFILE
@login_required
def update_profile_view(request):
    """Allow the customer to update profile information."""

    profile, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        profile_form = UserProfileForm(
            request.POST,
            instance=profile,
            user=request.user
        )

        if profile_form.is_valid():
            profile_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully!"
            )

            return redirect('accounts:profile')

    else:
        profile_form = UserProfileForm(
            instance=profile,
            user=request.user
        )

    return render(
        request,
        'accounts/update_profile.html',
        {'form': profile_form}
    )

@login_required
def wishlist_view(request):
    """Display the logged-in user's wishlist."""
    wishlist_items = WishlistItem.objects.filter(
        user=request.user
    ).select_related('product')

    return render(
        request,
        'accounts/wishlist.html',
        {'wishlist_items': wishlist_items}
    )


@login_required
@require_POST
def add_to_wishlist(request, product_id):
    """Add a product to the user's wishlist."""

    product = get_object_or_404(Product, id=product_id)

    WishlistItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    messages.success(request, "Product added to your wishlist!")
    return redirect('accounts:wishlist')


@login_required
@require_POST
def remove_from_wishlist(request, item_id):
    """Remove a product from the user's wishlist."""
    item = get_object_or_404(
        WishlistItem,
        id=item_id,
        user=request.user
    )

    item.delete()
    messages.success(request, "Product removed from your wishlist!")
    return redirect('accounts:wishlist')

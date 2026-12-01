
"""Views for the VELORA store."""

from django.shortcuts import render, get_object_or_404
from django.db.models import Q

from .models import Product
from cart.cart_logic import get_cart

# pylint: disable=no-member


def home(request):
    """Display homepage and filter or search products."""

    selected_category = request.GET.get('category', '').strip()
    search_query = request.GET.get('q', '').strip()

    products = Product.objects.filter(is_available=True)

    if selected_category:
        products = products.filter(
            category__iexact=selected_category
        )
    elif not search_query:
        products = products.filter(is_featured=True)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(category__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    categories = Product.objects.filter(
        is_available=True
    ).values_list('category', flat=True).distinct()

    # Calculate total quantity of products in the session cart.
    session_cart = get_cart(request)
    cart_count = 0

    if isinstance(session_cart, dict):
        for item in session_cart.values():
            if isinstance(item, dict):
                try:
                    quantity = int(item.get('quantity', 0))
                    if quantity > 0:
                        cart_count += quantity
                except (ValueError, TypeError):
                    continue

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
        'cart_count': cart_count,
    }

    return render(request, 'home.html', context)


def product_detail(request, product_id):
    """Display details of a selected available product."""

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    return render(
        request,
        'product_detail.html',
        {'product': product}
    )

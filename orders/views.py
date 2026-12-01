
"""Views for handling customer orders."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Order

# Django ORM members are sometimes not recognized by Pylint.
# pylint: disable=no-member

def order_confirmation(request, order_number):
    """Display the order confirmation page."""

    order = get_object_or_404(
        Order,
        order_number=order_number,
    )

    return render(
        request,
        "orders/order_confirmation.html",
        {"order": order},
    )


@login_required
def order_history(request):
    """Display the logged-in user's order history."""

    orders = Order.objects.filter(user=request.user)

    return render(
        request,
        "orders/order_history.html",
        {"orders": orders},
    )


@login_required
def order_details(request, order_number):
    """Display the logged-in user's order details."""

    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user,
    )

    return render(
        request,
        "orders/order_details.html",
        {"order": order},
    )

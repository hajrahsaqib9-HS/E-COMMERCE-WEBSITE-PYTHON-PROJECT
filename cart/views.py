
"""Views for the VELORA shopping cart and checkout."""

import logging
from decimal import Decimal

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import DatabaseError, transaction
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order, OrderItem
from store.models import Product

from .cart_logic import calculate_cart_total, get_cart, save_cart

# Django ORM members are sometimes not recognized by Pylint.
# pylint: disable=no-member

logger = logging.getLogger(__name__)


def prepare_cart(cart):
    """Prepare cart items using current product information from the database."""
    prepared_cart = {}

    if not isinstance(cart, dict):
        return prepared_cart

    for product_id, item in cart.items():
        try:
            if not isinstance(item, dict):
                continue

            product = Product.objects.get(
                pk=int(product_id),
                is_available=True,
            )

            quantity = int(item.get("quantity", 1))

            if quantity < 1:
                continue

            price = product.price

            prepared_cart[str(product.id)] = {
                "name": product.name,
                "price": price,
                "image": product.image_url,
                "quantity": quantity,
                "subtotal": price * quantity,
                "available_stock": product.stock,
                "stock_limit_exceeded": (
                    quantity > product.stock or product.stock < 1
                ),
            }

        except (
            Product.DoesNotExist,
            ValueError,
            TypeError,
            AttributeError,
        ):
            continue

    return prepared_cart


def add_to_cart(request, product_id):
    """Add an available store product to the shopping cart."""

    if request.method != "POST":
        return redirect("home")

    product = get_object_or_404(
        Product,
        pk=product_id,
        is_available=True,
    )

    if product.stock < 1:
        messages.error(request, "This product is currently out of stock.")
        return redirect("home")

    cart = get_cart(request)

    if not isinstance(cart, dict):
        cart = {}

    product_id = str(product.id)

    try:
        current_quantity = int(
            cart.get(product_id, {}).get("quantity", 0)
        )
    except (AttributeError, TypeError, ValueError):
        current_quantity = 0

    if current_quantity >= product.stock:
        messages.warning(
            request,
            "Sorry, the available stock limit has been reached.",
        )
    else:
        cart[product_id] = {
            "quantity": current_quantity + 1,
        }

        save_cart(request, cart)
        messages.success(request, "Product added to your cart!")

    return redirect("cart:cart")


def cart_view(request):
    """Display the shopping cart."""

    cart = prepare_cart(get_cart(request))
    total = calculate_cart_total(cart)

    return render(
        request,
        "cart/cart.html",
        {
            "cart": cart,
            "total": total,
        },
    )


def update_quantity(request, product_id):
    """Update the quantity of a cart product."""

    if request.method != "POST":
        return redirect("cart:cart")

    cart = get_cart(request)

    if not isinstance(cart, dict):
        cart = {}

    product_id = str(product_id)

    if product_id not in cart:
        messages.error(request, "Product not found in your cart.")
        return redirect("cart:cart")

    try:
        quantity = int(request.POST.get("quantity", 1))

        product = Product.objects.get(
            pk=int(product_id),
            is_available=True,
        )

        if quantity < 1:
            messages.error(request, "Quantity must be at least 1.")

        elif quantity > product.stock:
            messages.error(
                request,
                f"Only {product.stock} items are available.",
            )

        else:
            cart[product_id]["quantity"] = quantity
            save_cart(request, cart)

            messages.success(request, "Cart quantity updated.")

    except (
        ValueError,
        TypeError,
        Product.DoesNotExist,
        AttributeError,
    ):
        messages.error(
            request,
            "Unable to update this product quantity.",
        )

    return redirect("cart:cart")


def remove_from_cart(request, product_id):
    """Remove a product from the shopping cart."""

    if request.method != "POST":
        return redirect("cart:cart")

    cart = get_cart(request)

    if not isinstance(cart, dict):
        cart = {}

    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]
        save_cart(request, cart)

        messages.success(request, "Product removed from your cart.")
    else:
        messages.error(request, "Product not found in your cart.")

    return redirect("cart:cart")


def checkout_view(request):
    """Validate checkout details and create a customer order."""

    cart = prepare_cart(get_cart(request))

    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("cart:cart")

    total = calculate_cart_total(cart)
    checkout_details = request.session.get("checkout_details", {})

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        payment_method = request.POST.get("payment_method", "").strip()

        checkout_details = {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "address": address,
            "city": city,
            "payment_method": payment_method,
        }

        request.session["checkout_details"] = checkout_details

        if not all([
            full_name,
            email,
            phone,
            address,
            city,
            payment_method,
        ]):
            messages.error(request, "Please fill in all required fields.")
            return render(
                request,
                "cart/checkout.html",
                {
                    "cart": cart,
                    "total": total,
                    "checkout_details": checkout_details,
                },
            )

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Please enter a valid email address.")
            return render(
                request,
                "cart/checkout.html",
                {
                    "cart": cart,
                    "total": total,
                    "checkout_details": checkout_details,
                },
            )

        if payment_method != "Cash on Delivery":
            messages.error(request, "Please select a valid payment method.")
            return render(
                request,
                "cart/checkout.html",
                {
                    "cart": cart,
                    "total": total,
                    "checkout_details": checkout_details,
                },
            )

        try:
            with transaction.atomic():
                current_cart = get_cart(request)

                if not isinstance(current_cart, dict):
                    raise ValueError("Your cart is empty.")

                order_products = []
                order_total = Decimal("0.00")

                for product_id, item in current_cart.items():
                    if not isinstance(item, dict):
                        raise ValueError("Invalid cart item.")

                    product = Product.objects.select_for_update().filter(
                        pk=product_id,
                        is_available=True,
                    ).first()

                    if product is None:
                        raise ValueError(
                            "A product in your cart is no longer available."
                        )

                    try:
                        quantity = int(item.get("quantity", 0))
                    except (ValueError, TypeError) as exc:
                        raise ValueError(
                            "Invalid product quantity."
                        ) from exc

                    if quantity < 1:
                        raise ValueError("Invalid product quantity.")

                    if quantity > product.stock:
                        raise ValueError(
                            f"Not enough stock available for {product.name}."
                        )

                    order_products.append((product, quantity))
                    order_total += product.price * quantity

                if not order_products:
                    raise ValueError("Your cart is empty.")

                order = Order.objects.create(
                    user=(
                        request.user
                        if request.user.is_authenticated
                        else None
                    ),
                    customer_name=full_name,
                    email=email,
                    phone=phone,
                    address=address,
                    city=city,
                    payment_method=payment_method,
                    total_amount=order_total,
                )

                for product, quantity in order_products:
                    OrderItem.objects.create(
                        order=order,
                        product_name=product.name,
                        quantity=quantity,
                        price=product.price,
                    )

                    product.stock -= quantity
                    product.save(update_fields=["stock"])

            save_cart(request, {})
            request.session.pop("checkout_details", None)
            request.session.pop("checkout_summary", None)

            messages.success(
                request,
                "Your order has been placed successfully!",
            )

            return redirect(
                "order_confirmation",
                order_number=order.order_number,
            )

        except ValueError as error:
            messages.error(request, str(error))

        except DatabaseError:
            logger.exception("Database error while placing an order.")
            messages.error(
                request,
                "Something went wrong while placing your order. Please try again.",
            )

    return render(
        request,
        "cart/checkout.html",
        {
            "cart": cart,
            "total": total,
            "checkout_details": checkout_details,
        },
    )

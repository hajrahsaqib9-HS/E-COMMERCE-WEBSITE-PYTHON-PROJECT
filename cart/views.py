
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from store.models import Product
from .cart_logic import get_cart, save_cart, calculate_cart_total


def prepare_cart(cart):
    """Prepare cart items for displaying on the cart page."""

    prepared_items = []

    if not isinstance(cart, dict):
        cart = {}

    for product_id, item in cart.items():
        product = Product.objects.filter(
            pk=product_id,
            is_available=True
        ).first()

        if product is None:
            continue

        try:
            quantity = int(item.get("quantity", 1))
        except (AttributeError, TypeError, ValueError):
            quantity = 1

        if quantity < 1:
            continue

        prepared_items.append({
            "id": product.id,
            "product_id": product.id,
            "name": product.name,
            "price": product.price,
            "image": product.image,
            "quantity": quantity,
            "subtotal": product.price * quantity,
            "stock": product.stock,
            "stock_limit_exceeded": quantity > product.stock,
        })

    return prepared_items


def _add_product_to_cart(request, product):
    """Add a product to the current session cart."""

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


def add_to_cart(request, product_id):
    """Add a product, requesting login if the user is a guest."""

    if request.method != "POST":
        return redirect("home")

    product = get_object_or_404(
        Product,
        pk=product_id,
        is_available=True,
    )

    if not request.user.is_authenticated:
        request.session["pending_cart_product_id"] = str(product.id)
        request.session["cart_pending_login"] = True
        request.session.modified = True

        return redirect("accounts:login")

    return _add_product_to_cart(request, product)


def complete_pending_add(request):
    """Add the previously selected product after successful login."""

    if not request.user.is_authenticated:
        return redirect("accounts:login")

    product_id = request.session.pop(
        "pending_cart_product_id",
        None,
    )

    request.session.pop("cart_pending_login", None)
    request.session.modified = True

    if not product_id:
        return redirect("cart:cart")

    product = Product.objects.filter(
        pk=product_id,
        is_available=True,
    ).first()

    if product is None:
        messages.error(
            request,
            "The selected product is no longer available.",
        )
        return redirect("home")

    return _add_product_to_cart(request, product)


def cart_view(request):
    """Display the shopping cart."""

    cart = get_cart(request)
    prepared_items = prepare_cart(cart)
    total = calculate_cart_total(cart)

    return render(request, "cart/cart.html", {
        "cart": prepared_items,
        "total": total,
    })


@require_POST
def update_quantity(request, product_id):
    """Update the quantity of a cart item."""

    cart = get_cart(request)
    product = get_object_or_404(Product, pk=product_id)

    if not isinstance(cart, dict) or str(product_id) not in cart:
        return redirect("cart:cart")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Please enter a valid quantity.")
        return redirect("cart:cart")

    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")

    elif quantity > product.stock:
        messages.error(
            request,
            f"Only {product.stock} items are available."
        )

    else:
        cart[str(product_id)]["quantity"] = quantity
        save_cart(request, cart)
        messages.success(request, "Cart quantity updated.")

    return redirect("cart:cart")


@require_POST
def remove_from_cart(request, product_id):
    """Remove an item from the cart."""

    cart = get_cart(request)

    if isinstance(cart, dict) and str(product_id) in cart:
        del cart[str(product_id)]
        save_cart(request, cart)
        messages.success(request, "Product removed from your cart.")

    return redirect("cart:cart")


def checkout_view(request):
    """Display checkout and delivery details."""

    cart = get_cart(request)
    prepared_items = prepare_cart(cart)

    if not prepared_items:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart:cart")

    total = calculate_cart_total(cart)

    if request.method == "POST":
        delivery_details = {
            "full_name": request.POST.get("full_name", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
            "address": request.POST.get("address", "").strip(),
            "city": request.POST.get("city", "").strip(),
        }

        if not all(delivery_details.values()):
            messages.error(request, "Please complete all delivery details.")
            return render(request, "cart/checkout.html", {
                "cart": prepared_items,
                "total": total,
                "delivery_details": delivery_details,
            })

        request.session["delivery_details"] = delivery_details
        request.session.modified = True

        return redirect("orders:checkout")

    return render(request, "cart/checkout.html", {
        "cart": prepared_items,
        "total": total,
    })

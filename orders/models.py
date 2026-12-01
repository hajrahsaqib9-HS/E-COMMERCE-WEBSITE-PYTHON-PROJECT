
"""Models for the VELORA orders application."""

import uuid

from django.conf import settings
from django.db import models


class Order(models.Model):
    """Store customer order details and order status."""

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Processing", "Processing"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    order_number = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )
    customer_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    payment_method = models.CharField(max_length=50)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="Pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Define default ordering for customer orders."""

        ordering = ["-created_at"]

    @property
    def short_number(self):
        """Return the first eight characters of the order number."""
        return str(self.order_number)[:8].upper()

    def __str__(self):
        """Return a readable order representation."""
        return f"Order {self.short_number} - {self.customer_name}"


class OrderItem(models.Model):
    """Store individual products belonging to a customer order."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def get_total(self):
        """Calculate the total price for this order item."""
        return self.quantity * self.price

    def __str__(self):
        """Return the product name and quantity."""
        return f"{self.product_name} x {self.quantity}"

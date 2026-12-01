
from decimal import Decimal
import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Order, OrderItem


User = get_user_model()


class OrderModelTests(TestCase):
    """Test Order and OrderItem models."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testcustomer",
            password="testpassword123"
        )

        self.order = Order.objects.create(
            user=self.user,
            customer_name="Test Customer",
            email="test@example.com",
            phone="03001234567",
            address="House 10, Main Street",
            city="Lahore",
            payment_method="Cash on Delivery",
            total_amount=Decimal("3000.00"),
        )

    def test_order_creation(self):
        """Check that an order is created successfully."""
        self.assertIsNotNone(self.order.id)
        self.assertEqual(self.order.customer_name, "Test Customer")
        self.assertEqual(self.order.status, "Pending")

    def test_order_number_is_unique(self):
        """Check that every order has a unique order number."""
        another_order = Order.objects.create(
            user=self.user,
            customer_name="Another Customer",
            email="another@example.com",
            phone="03001112222",
            address="Street 2",
            city="Lahore",
            payment_method="Cash on Delivery",
            total_amount=Decimal("1500.00"),
        )

        self.assertNotEqual(
            self.order.order_number,
            another_order.order_number
        )

    def test_order_short_number(self):
        """Check the short order number."""
        self.assertEqual(
            self.order.short_number,
            str(self.order.order_number)[:8].upper()
        )

    def test_order_string_representation(self):
        """Check the order string representation."""
        self.assertIn("Test Customer", str(self.order))

    def test_order_item_total(self):
        """Check the total price of an order item."""
        item = OrderItem.objects.create(
            order=self.order,
            product_name="Test Product",
            quantity=2,
            price=Decimal("1500.00"),
        )

        self.assertEqual(
            item.get_total(),
            Decimal("3000.00")
        )


class OrderViewTests(TestCase):
    """Test Order Management views."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="customer1",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="customer2",
            password="testpassword123"
        )

        self.order = Order.objects.create(
            user=self.user,
            customer_name="Test Customer",
            email="test@example.com",
            phone="03001234567",
            address="House 10, Main Street",
            city="Lahore",
            payment_method="Cash on Delivery",
            total_amount=Decimal("3000.00"),
        )

    def test_order_confirmation(self):
        """Check that the order confirmation page opens."""
        response = self.client.get(
            reverse(
                "order_confirmation",
                kwargs={"order_number": self.order.order_number}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["order"], self.order)

    def test_order_confirmation_invalid_order(self):
        """Check that an invalid order returns 404."""
        response = self.client.get(
            reverse(
                "order_confirmation",
                kwargs={"order_number": uuid.uuid4()}
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_order_history_requires_login(self):
        """Check that login is required for order history."""
        response = self.client.get(
            reverse("order_history")
        )

        self.assertEqual(response.status_code, 302)

    def test_order_history(self):
        """Check that a logged-in user can view order history."""
        self.client.login(
            username="customer1",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("order_history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.order, response.context["orders"])

    def test_order_history_shows_only_own_orders(self):
        """Check that users cannot see other customers' orders."""
        self.client.login(
            username="customer2",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("order_history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(self.order, response.context["orders"])

    def test_order_details_requires_login(self):
        """Check that login is required for order details."""
        response = self.client.get(
            reverse(
                "order_details",
                kwargs={"order_number": self.order.order_number}
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_order_details(self):
        """Check that the owner can view order details."""
        self.client.login(
            username="customer1",
            password="testpassword123"
        )

        response = self.client.get(
            reverse(
                "order_details",
                kwargs={"order_number": self.order.order_number}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["order"], self.order)

    def test_user_cannot_view_another_users_order(self):
        """Check that another user cannot access order details."""
        self.client.login(
            username="customer2",
            password="testpassword123"
        )

        response = self.client.get(
            reverse(
                "order_details",
                kwargs={"order_number": self.order.order_number}
            )
        )

        self.assertEqual(response.status_code, 404)

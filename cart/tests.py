
from decimal import Decimal

from django.test import TestCase, RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware

from .cart_logic import get_cart, save_cart, calculate_cart_total


class CartLogicTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()
        self.request = self.factory.get("/")

        middleware = SessionMiddleware(lambda request: None)
        middleware.process_request(self.request)
        self.request.session.save()

    def test_get_empty_cart(self):
        self.assertEqual(get_cart(self.request), {})

    def test_save_cart(self):
        cart = {
            "1": {"price": "100", "quantity": 2}
        }
        save_cart(self.request, cart)
        self.assertEqual(get_cart(self.request), cart)

    def test_calculate_cart_total(self):
        cart = {
            "1": {"price": "100", "quantity": 2},
            "2": {"price": "50", "quantity": 3}
        }
        self.assertEqual(
            calculate_cart_total(cart),
            Decimal("350.00")
        )

    def test_empty_cart_total(self):
        self.assertEqual(
            calculate_cart_total({}),
            Decimal("0.00")
        )

    def test_invalid_price_is_ignored(self):
        cart = {
            "1": {"price": "invalid", "quantity": 2},
            "2": {"price": "100", "quantity": 1}
        }
        self.assertEqual(
            calculate_cart_total(cart),
            Decimal("100.00")
        )

    def test_zero_quantity_is_ignored(self):
        cart = {
            "1": {"price": "100", "quantity": 0}
        }
        self.assertEqual(
            calculate_cart_total(cart),
            Decimal("0.00")
        )

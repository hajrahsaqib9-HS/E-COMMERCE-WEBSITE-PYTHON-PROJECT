"""Unit tests for the VELORA home and product browsing module."""
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import Product


class HomePageTests(TestCase):
    """Unit tests for the VELORA homepage and product browsing."""

    def setUp(self):
        self.featured_product = Product.objects.create(
            name="Pink Handbag",
            category="Accessories",
            description="A beautiful pink handbag.",
            price="2500.00",
            stock=10,
            is_available=True,
            is_featured=True,
        )

        self.non_featured_product = Product.objects.create(
            name="Blue Dress",
            category="Fashion",
            description="A stylish blue dress.",
            price="3500.00",
            stock=5,
            is_available=True,
            is_featured=False,
        )

        self.unavailable_product = Product.objects.create(
            name="Old Perfume",
            category="Beauty",
            description="An unavailable perfume.",
            price="1500.00",
            stock=0,
            is_available=False,
            is_featured=True,
        )

    def test_homepage_returns_200(self):
        """Homepage should load successfully."""
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)

    def test_homepage_displays_featured_available_products(self):
        """Homepage should display only featured and available products."""
        response = self.client.get(reverse("home"))

        self.assertContains(response, "Pink Handbag")
        self.assertNotContains(response, "Blue Dress")
        self.assertNotContains(response, "Old Perfume")

    def test_category_filter_displays_matching_products(self):
        """Category filtering should work without case sensitivity."""
        response = self.client.get(
            reverse("home"),
            {"category": "accessories"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pink Handbag")
        self.assertNotContains(response, "Blue Dress")
        self.assertEqual(
            response.context["selected_category"],
            "accessories"
        )

    def test_categories_exclude_unavailable_products(self):
        """Category list should contain only available product categories."""
        response = self.client.get(reverse("home"))

        categories = list(response.context["categories"])

        self.assertIn("Accessories", categories)
        self.assertIn("Fashion", categories)
        self.assertNotIn("Beauty", categories)

    @patch("store.views.get_cart")
    def test_homepage_calculates_cart_count(self, mock_get_cart):
        """Homepage should calculate total valid cart quantities."""
        mock_get_cart.return_value = {
            "1": {"quantity": "2"},
            "2": {"quantity": 3},
            "3": {"quantity": "invalid"},
            "4": {"quantity": -1},
        }

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cart_count"], 5)

    def test_search_by_product_name(self):
        """Search should find products by name."""
        response = self.client.get(
            reverse("home"),
            {"q": "Pink Handbag"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pink Handbag")
        self.assertNotContains(response, "Blue Dress")

    def test_search_by_category(self):
        """Search should find products by category."""
        response = self.client.get(
            reverse("home"),
            {"q": "Fashion"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Blue Dress")

    def test_search_by_description(self):
        """Search should find products by description."""
        response = self.client.get(
            reverse("home"),
            {"q": "beautiful pink"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pink Handbag")

    def test_product_detail_page_returns_200(self):
        """Product detail page should load successfully."""
        response = self.client.get(
            reverse(
                "store:product_detail",
                args=[self.featured_product.id]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pink Handbag")

    def test_product_detail_displays_product_information(self):
        """Product detail page should display product information."""
        response = self.client.get(
            reverse(
                "store:product_detail",
                args=[self.featured_product.id]
            )
        )

        self.assertContains(response, "Accessories")
        self.assertContains(response, "A beautiful pink handbag.")
        self.assertContains(response, "2500")

    def test_unavailable_product_detail_returns_404(self):
        """Unavailable products should not have accessible detail pages."""
        response = self.client.get(
            reverse(
                "store:product_detail",
                args=[self.unavailable_product.id]
            )
        )
        self.assertEqual(response.status_code, 404)

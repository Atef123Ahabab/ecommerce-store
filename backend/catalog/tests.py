from django.contrib.auth import get_user_model
from users.models import Profile
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Category, Brand, Product, ProductVariant

User = get_user_model()


class CatalogTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", password="pass1234")
        Profile.objects.get_or_create(user=self.admin)
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

        self.dealer = User.objects.create_user(username="dealer", password="pass1234")
        Profile.objects.get_or_create(user=self.dealer)
        self.dealer.profile.role = "DEALER"
        self.dealer.profile.save()

        self.customer = User.objects.create_user(username="customer", password="pass1234")
        Profile.objects.get_or_create(user=self.customer)
        self.customer.profile.role = "CUSTOMER"
        self.customer.profile.save()

        self.cat = Category.objects.create(name="Lighting")
        self.sub = Category.objects.create(name="LED Bulbs", parent=self.cat)
        self.brand = Brand.objects.create(name="Luxmate")
        self.product = Product.objects.create(
            category=self.cat, subcategory=self.sub, brand=self.brand,
            sku="LM-001", name="LED Bulb 12W", status="APPROVED",
            is_featured=True, is_new_arrival=True,
        )
        self.variant = ProductVariant.objects.create(
            product=self.product, sku="LM-001-V1",
            watt="12W", voltage="220V", price=250, dealer_price=180, stock=50,
        )
        self.product2 = Product.objects.create(
            category=self.cat, brand=self.brand,
            sku="LM-002", name="LED Tube 18W", status="APPROVED",
        )
        ProductVariant.objects.create(
            product=self.product2, sku="LM-002-V1",
            watt="18W", voltage="220V", price=400, dealer_price=320, stock=20,
        )

    def test_list_public(self):
        r = self.client.get("/api/catalog/products/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["total"], 2)

    def test_filter_by_category(self):
        r = self.client.get("/api/catalog/products/?category=led-bulbs")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["total"], 1)

    def test_filter_by_variant_watt(self):
        r = self.client.get("/api/catalog/products/?watt=12W")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["total"], 1)

    def test_filter_by_price(self):
        r = self.client.get("/api/catalog/products/?minPrice=300")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["total"], 1)

    def test_featured_filter(self):
        r = self.client.get("/api/catalog/products/?featured=true")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["total"], 1)

    def test_dealer_price_for_dealer(self):
        self.client.force_authenticate(self.dealer)
        r = self.client.get(f"/api/catalog/products/{self.product.slug}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data["variants"][0]["effective_price"]), 180.0)

    def test_retail_price_for_customer(self):
        self.client.force_authenticate(self.customer)
        r = self.client.get(f"/api/catalog/products/{self.product.slug}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data["variants"][0]["effective_price"]), 250.0)

    def test_moderation_requires_admin(self):
        pending = Product.objects.create(
            category=self.cat, sku="LM-P", name="Pending", status="PENDING"
        )
        self.client.force_authenticate(self.customer)
        r = self.client.patch(f"/api/catalog/products/{pending.pk}/moderate/", {"status": "APPROVED"})
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderation_admin_can_approve(self):
        pending = Product.objects.create(
            category=self.cat, sku="LM-P", name="Pending", status="PENDING"
        )
        self.client.force_authenticate(self.admin)
        r = self.client.patch(f"/api/catalog/products/{pending.pk}/moderate/", {"status": "APPROVED"})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        pending.refresh_from_db()
        self.assertEqual(pending.status, "APPROVED")

    def test_pending_list_admin_only(self):
        self.client.force_authenticate(self.customer)
        r = self.client.get("/api/catalog/admin/products/pending/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_categories_tree(self):
        r = self.client.get("/api/catalog/categories/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        lighting = next(c for c in r.data if c["name"] == "Lighting")
        self.assertGreaterEqual(len(lighting["children"]), 1)


class DuplicateWishlistReviewTests(APITestCase):
    """Verify duplicate wishlist/review returns 400, not 500."""

    def setUp(self):
        from django.contrib.auth import get_user_model
        from catalog.models import Category, Product
        User = get_user_model()
        self.user = User.objects.create_user(username="dupe_user", email="dupe@test.com", password="pw")
        self.client.force_authenticate(user=self.user)
        cat, _ = Category.objects.get_or_create(slug="testcat2", defaults={"name": "TestCat2"})
        self.product = Product.objects.create(
            name="Test Product", slug="test-product",
            category=cat, status="APPROVED",
        )

    def test_duplicate_wishlist_returns_400(self):
        payload = {"product": self.product.id}
        r1 = self.client.post("/api/catalog/wishlist/", payload, format="json")
        self.assertIn(r1.status_code, (200, 201))
        r2 = self.client.post("/api/catalog/wishlist/", payload, format="json")
        self.assertEqual(r2.status_code, 400)
        self.assertIn("error", r2.data)

    def test_duplicate_review_returns_400(self):
        url = f"/api/catalog/products/{self.product.id}/reviews/"
        payload = {"rating": 5, "title": "Great", "description": "Works well"}
        r1 = self.client.post(url, payload, format="json")
        self.assertIn(r1.status_code, (200, 201))
        r2 = self.client.post(url, payload, format="json")
        self.assertEqual(r2.status_code, 400)

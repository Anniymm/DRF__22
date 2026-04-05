
# function(1) / class(1) ---- > "hello"
# Unittest(classebtan), pytest ---- assert(1,)->"hello", mock

# QA testers - 

from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User

from .models import Category, Item, Review, Cart, CartEntry


class BaseTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="user", password="pass123")
        self.admin = User.objects.create_user(username="admin", password="pass123", is_staff=True)

        self.category = Category.objects.create(name="Electronics", slug="electronics")

        self.item = Item.objects.create(
            name="Phone",
            price=1000,
            category=self.category,
            brief_description="Nice phone"
        )


# --------------------
# Category Tests
# --------------------
class CategoryTests(BaseTestCase):

    def test_list_categories(self):
        url = reverse("category-list")  # adjust name if needed
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


# --------------------
# Item Tests
# --------------------
class ItemTests(BaseTestCase):

    def test_list_items(self):
        url = reverse("item-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_item_detail(self):
        url = reverse("item-detail", args=[self.item.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.item.id)


# --------------------
# Review Tests
# --------------------
class ReviewTests(BaseTestCase):

    def test_list_reviews(self):
        Review.objects.create(item=self.item, user=self.user, rating=5, comment="Great")

        url = reverse("review-list-create", args=[self.item.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_create_review_requires_auth(self):
        url = reverse("review-list-create", args=[self.item.id])
        data = {"rating": 5, "comment": "Nice"}

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_review_authenticated(self):
        self.client.login(username="user", password="pass123")

        url = reverse("review-list-create", args=[self.item.id])
        data = {"rating": 4, "comment": "Good"}

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_delete_review_only_admin(self):
        review = Review.objects.create(item=self.item, user=self.user, rating=5)

        url = reverse("review-detail", args=[review.id])

        self.client.login(username="user", password="pass123")
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.login(username="admin", password="pass123")
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


# --------------------
# Cart Tests
# --------------------
class CartTests(BaseTestCase):

    def test_get_cart_requires_auth(self):
        url = reverse("cart")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_cart_authenticated(self):
        self.client.login(username="user", password="pass123")

        url = reverse("cart")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_add_to_cart(self):
        self.client.login(username="user", password="pass123")

        url = reverse("cart-add")
        data = {"item": self.item.id, "quantity": 2}

        response = self.client.post(url, data)
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.entries.count(), 1)

    def test_update_cart_entry(self):
        self.client.login(username="user", password="pass123")

        cart = Cart.objects.create(user=self.user)
        entry = CartEntry.objects.create(cart=cart, item=self.item, quantity=1)

        url = reverse("cart-entry-detail", args=[entry.id])
        data = {"quantity": 5}

        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        entry.refresh_from_db()
        self.assertEqual(entry.quantity, 5)

    def test_delete_cart_entry(self):
        self.client.login(username="user", password="pass123")

        cart = Cart.objects.create(user=self.user)
        entry = CartEntry.objects.create(cart=cart, item=self.item, quantity=1)

        url = reverse("cart-entry-detail", args=[entry.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)




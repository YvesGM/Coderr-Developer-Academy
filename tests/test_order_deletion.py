"""Administrative order removal and access-control regression tests."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from rest_framework.authtoken.models import Token

from apps.orders_app.models import Order

from .base import ApiCase


class OrderDeletionTests(ApiCase):
    """Keep order deletion administrative and the old API routes intact."""

    def staff_actor(self, is_staff=True, can_delete=True):
        """Create a token-authenticated actor with controlled permissions."""
        user = get_user_model().objects.create_user(
            username="staff_actor", is_staff=is_staff,
        )
        if can_delete:
            permission = Permission.objects.get(
                content_type__app_label="orders_app",
                codename="delete_order",
            )
            user.user_permissions.add(permission)
        Token.objects.create(user=user)
        return user

    def test_marketplace_actors_cannot_delete(self):
        """Reject deletion by customers, providers and anonymous clients."""
        order = self.create_order()
        url = f"/api/orders/{order['id']}/"
        for user, code in [
            (None, 401), (self.customer, 403),
            (self.business, 403), (self.other, 403),
        ]:
            self.authenticate(user)
            self.expect_status(self.client.delete(url), code)
        self.assertTrue(Order.objects.filter(pk=order["id"]).exists())

    def test_staff_without_permission_cannot_delete(self):
        """Require the actual Django delete permission, not only staff."""
        order = self.create_order()
        self.authenticate(self.staff_actor(can_delete=False))
        self.expect_status(
            self.client.delete(f"/api/orders/{order['id']}/"), 403,
        )

    def test_nonstaff_with_permission_cannot_delete(self):
        """Reject a non-staff account even if granted the permission."""
        order = self.create_order()
        self.authenticate(self.staff_actor(is_staff=False))
        self.expect_status(
            self.client.delete(f"/api/orders/{order['id']}/"), 403,
        )

    def test_staff_can_delete_and_counts_update(self):
        """Delete as authorized staff and verify the provider count."""
        order = self.create_order()
        self.authenticate(self.staff_actor())
        url = f"/api/orders/{order['id']}/"
        response = self.expect_status(self.client.delete(url), 204)
        self.assertEqual(response.content, b"")
        self.assertFalse(Order.objects.filter(pk=order["id"]).exists())
        self.expect_status(self.client.delete(url), 404)
        count = self.client.get(f"/api/order-count/{self.business.pk}/")
        self.assertEqual(count.data, {"order_count": 0})

    def test_order_detail_has_no_unrequested_read_or_put(self):
        """Keep GET detail and PUT disabled despite the ModelViewSet."""
        order = self.create_order()
        self.authenticate(self.business)
        url = f"/api/orders/{order['id']}/"
        self.expect_status(self.client.get(url), 405)
        self.expect_status(self.client.put(url, {}), 405)

    def test_admin_can_delete_order(self):
        """Verify Django admin itself can delete an existing order."""
        order = self.create_order()
        admin = get_user_model().objects.create_superuser(
            username="admin_delete", password="Secure-test-246!",
        )
        self.authenticate()
        self.client.force_login(admin)
        url = reverse("admin:orders_app_order_delete", args=[order["id"]])
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {"post": "yes"})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Order.objects.filter(pk=order["id"]).exists())

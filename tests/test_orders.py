"""Order snapshots, access control, and count contracts."""
from .base import ApiCase


class OrderTests(ApiCase):
    """Exercise customer ordering and provider-only state management."""

    def test_order_parties_and_status(self):
        """Derive the parties and initial status from a purchase."""
        order = self.create_order()
        self.assertEqual(order["status"], "in_progress")
        self.assertEqual(order["customer_user"], self.customer.pk)
        self.assertEqual(order["business_user"], self.business.pk)

    def test_order_and_counts(self):
        """Verify status transitions update both provider counts."""
        order = self.create_order()
        url = f"/api/order-count/{self.business.pk}/"
        self.assertEqual(self.client.get(url).data, {"order_count": 1})
        self.authenticate(self.business)
        response = self.client.patch(
            f"/api/orders/{order['id']}/", {"status": "completed"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(url).data, {"order_count": 0})
        completed = f"/api/completed-order-count/{self.business.pk}/"
        count = self.client.get(completed).data
        self.assertEqual(count, {"completed_order_count": 1})

    def test_order_visibility(self):
        """Show orders only to their customer or provider."""
        self.create_order()
        for user, count in [
            (self.customer, 1), (self.business, 1), (self.other, 0),
        ]:
            self.authenticate(user)
            self.assertEqual(len(self.client.get("/api/orders/").data), count)
        self.authenticate()
        self.assertEqual(self.client.get("/api/orders/").status_code, 401)

    def test_create_validation(self):
        """Enforce customer creation and a valid package identifier."""
        self.authenticate(self.business)
        self.assertEqual(self.client.post("/api/orders/", {}).status_code, 403)
        self.authenticate(self.customer)
        self.assertEqual(self.client.post("/api/orders/", {}).status_code, 400)
        self.assertEqual(self.client.post("/api/orders/", {
            "offer_detail_id": 999999,
        }).status_code, 404)

    def test_patch_permissions(self):
        """Reject status changes by customers and other providers."""
        order = self.create_order()
        url = f"/api/orders/{order['id']}/"
        for user in [self.customer, self.other]:
            self.authenticate(user)
            self.expect_status(
                self.client.patch(url, {"status": "completed"}), 403,
            )

    def test_patch_validation(self):
        """Reject invalid states and non-status update fields."""
        order = self.create_order()
        url = f"/api/orders/{order['id']}/"
        self.authenticate(self.business)
        for data in [
            {"status": "invalid"}, {"price": 1},
            {"status": "completed", "price": 1}, {},
        ]:
            self.assertEqual(self.client.patch(url, data).status_code, 400)
        self.expect_status(
            self.client.patch(url, {"status": "cancelled"}), 200,
        )

    def test_order_snapshot_survives_offer_changes(self):
        """Keep purchased terms after changes to the original offer."""
        order = self.create_order()
        self.authenticate(self.business)
        offer_id = self.client.get("/api/offers/").data["results"][0]["id"]
        url = f"/api/offers/{offer_id}/"
        self.expect_status(self.client.patch(url, {
            "details": [{"offer_type": "basic", "price": 999}],
        }, format="json"), 200)
        self.expect_status(self.client.delete(url), 204)
        self.assertEqual(
            self.client.get("/api/orders/").data[0]["price"], order["price"],
        )

    def test_count_unknown_or_customer(self):
        """Return 404 when a count target is not a provider."""
        self.authenticate(self.customer)
        for pk in [self.customer.pk, 999999]:
            self.expect_status(self.client.get(f"/api/order-count/{pk}/"), 404)

    def test_count_requires_token(self):
        """Require authentication for both order count endpoints."""
        for endpoint in ["order-count", "completed-order-count"]:
            self.expect_status(
                self.client.get(f"/api/{endpoint}/{self.business.pk}/"), 401,
            )

    def test_missing_order(self):
        """Return 404 when an order does not exist."""
        self.authenticate(self.business)
        self.expect_status(
            self.client.patch("/api/orders/999999/", {"status": "completed"}),
            404,
        )

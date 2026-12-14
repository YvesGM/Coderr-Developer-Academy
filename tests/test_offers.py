"""Offer API contracts including nested updates and filtering."""
from .base import ApiCase


class OfferTests(ApiCase):
    """Verify public lists, authenticated details and owner-only mutations."""

    def test_public_list(self):
        """Verify the public offer list and its response fields."""
        offer = self.create_offer()
        self.authenticate()
        response = self.client.get("/api/offers/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        item = response.data["results"][0]
        self.assertEqual(item["min_price"], 100)
        self.assertEqual(item["min_delivery_time"], 5)
        self.assertEqual(item["id"], offer["id"])
        self.assertEqual(item["user_details"]["username"], "business")
        self.assertEqual(item["details"][0]["url"],
                         f"/offerdetails/{offer['details'][0]['id']}/")

    def test_filters(self):
        """Verify supported offer filters and ordering parameters."""
        self.create_offer()
        for query, count in [
            ("search=django", 1), ("search=missing", 0),
            ("min_price=101", 0), ("max_delivery_time=4", 0),
            (f"creator_id={self.business.pk}", 1),
            ("ordering=-min_price&page_size=1", 1),
        ]:
            with self.subTest(query=query):
                result = self.client.get(f"/api/offers/?{query}")
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.data["count"], count)

    def test_invalid_filter(self):
        """Reject a malformed price filter."""
        self.assertEqual(self.client.get(
            "/api/offers/?min_price=invalid",
        ).status_code, 400)

    def test_create_permissions(self):
        """Reject offer creation by anonymous users and customers."""
        for actor, code in [(None, 401), (self.customer, 403)]:
            self.authenticate(actor)
            response = self.client.post(
                "/api/offers/", self.offer_payload(), format="json",
            )
            self.assertEqual(response.status_code, code)

    def test_three_distinct_packages_required(self):
        """Require one package of each supported type."""
        self.authenticate(self.business)
        for details in [
            [self.package("basic")],
            [self.package("basic")] * 3,
        ]:
            payload = self.offer_payload()
            payload["details"] = details
            response = self.client.post("/api/offers/", payload, format="json")
            self.assertEqual(response.status_code, 400)

    def test_detail_links(self):
        """Verify offer details include the package URLs."""
        offer = self.create_offer()
        url = f"/api/offers/{offer['id']}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("url", response.data["details"][0])

    def test_partial_package_update(self):
        """Preserve package identifiers and omitted fields on PATCH."""
        offer = self.create_offer()
        url = f"/api/offers/{offer['id']}/"
        updated = self.client.patch(url, {
            "details": [{"offer_type": "basic", "price": 125}],
        }, format="json")
        self.assertEqual(updated.status_code, 200, updated.data)
        self.assertEqual(
            updated.data["details"][0]["id"], offer["details"][0]["id"],
        )
        self.assertEqual(updated.data["details"][0]["price"], 125)
        self.assertEqual(len(updated.data["details"]), 3)

    def test_offer_detail_access(self):
        """Require a valid token to read a package."""
        offer = self.create_offer()
        url = f"/api/offerdetails/{offer['details'][0]['id']}/"
        self.authenticate()
        self.assertEqual(self.client.get(url).status_code, 401)
        self.authenticate(self.customer)
        self.assertEqual(self.client.get(url).data["offer_type"], "basic")
        self.expect_status(self.client.get("/api/offerdetails/999999/"), 404)

    def test_owner_only_and_delete(self):
        """Restrict offer mutations and deletion to the owner."""
        offer = self.create_offer()
        url = f"/api/offers/{offer['id']}/"
        self.authenticate(self.other)
        self.expect_status(self.client.patch(url, {"title": "No"}), 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.authenticate(self.business)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_unlimited_revisions(self):
        """Accept the documented unlimited-revision value."""
        payload = self.offer_payload()
        payload["details"][2]["revisions"] = -1
        self.authenticate(self.business)
        response = self.client.post("/api/offers/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["details"][2]["revisions"], -1)

    def test_frontend_empty_filter_parameters(self):
        """Accept empty filter strings emitted by the frontend."""
        self.create_offer()
        self.authenticate()
        response = self.client.get(
            "/api/offers/?creator_id=&search=&ordering=&page=1"
            "&max_delivery_time=",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_pagination_and_ordering(self):
        """Verify page size, ordering and next-page links."""
        self.create_offer()
        payload = self.offer_payload()
        payload["title"] = "Second"
        payload["details"][0]["price"] = 20
        self.client.post("/api/offers/", payload, format="json")
        response = self.client.get(
            "/api/offers/?page_size=1&ordering=min_price",
        )
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(response.data["results"][0]["min_price"], 20)
        self.assertIsNotNone(response.data["next"])

    def test_offer_image_upload(self):
        """Verify valid offer images can be uploaded."""
        offer = self.create_offer()
        response = self.upload_test_image(
            f"/api/offers/{offer['id']}/", "image",
        )
        self.expect_status(response, 200)
        self.assertTrue(response.data["image"].endswith(".png"))

    def test_invalid_package_values(self):
        """Reject invalid revision, delivery, price and feature data."""
        self.authenticate(self.business)
        for field, value in [
            ("revisions", -2), ("delivery_time_in_days", 0),
            ("price", -1), ("features", "not a list"),
        ]:
            with self.subTest(field=field):
                payload = self.offer_payload()
                payload["details"][0][field] = value
                self.expect_status(self.client.post(
                    "/api/offers/", payload, format="json",
                ), 400)

    def test_invalid_patch_package_type(self):
        """Require a valid package type for nested updates."""
        offer = self.create_offer()
        url = f"/api/offers/{offer['id']}/"
        for details in [[], [{"price": 5}], [{"offer_type": "unknown"}]]:
            self.expect_status(self.client.patch(
                url, {"details": details}, format="json",
            ), 400)

    def test_invalid_pagination(self):
        """Reject invalid page and page-size values."""
        for query in ["page=0", "page=bad", "page_size=0"]:
            self.expect_status(self.client.get(f"/api/offers/?{query}"), 400)

    def test_public_list_ignores_stale_token(self):
        """Ignore stale tokens only on public offer reads."""
        offer = self.create_offer()
        self.client.credentials(HTTP_AUTHORIZATION="Token invalid")
        response = self.expect_status(self.client.get("/api/offers/"), 200)
        self.assertEqual(response.data["count"], 1)
        self.expect_status(
            self.client.get(f"/api/offers/{offer['id']}/"), 401,
        )
        self.expect_status(self.client.post(
            "/api/offers/", self.offer_payload(), format="json",
        ), 401)

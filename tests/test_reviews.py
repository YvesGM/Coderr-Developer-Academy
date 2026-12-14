"""Review contracts and public aggregate statistics."""
from .base import ApiCase


class ReviewTests(ApiCase):
    """Validate review ownership, uniqueness, filters and statistics."""

    def test_review_and_filters(self):
        """Verify review lists filter by provider and author."""
        review = self.create_review()
        self.authenticate(self.business)
        for query in [
            f"business_user_id={self.business.pk}",
            f"reviewer_id={self.customer.pk}", "ordering=-rating",
        ]:
            response = self.client.get(f"/api/reviews/?{query}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data[0]["id"], review["id"])

    def test_duplicate_and_rating(self):
        """Reject duplicate reviews and ratings outside the range."""
        review = self.create_review()
        payload = {
            "business_user": self.business.pk, "rating": 5,
            "description": "Again",
        }
        self.expect_status(self.client.post("/api/reviews/", payload), 400)
        url = f"/api/reviews/{review['id']}/"
        self.expect_status(self.client.patch(url, {"rating": 6}), 400)
        self.expect_status(self.client.patch(url, {"rating": 0}), 400)
        self.expect_status(self.client.patch(url, {"rating": 5}), 200)

    def test_review_permissions(self):
        """Restrict review changes and deletion to the author."""
        review = self.create_review()
        url = f"/api/reviews/{review['id']}/"
        self.authenticate(self.business)
        self.expect_status(self.client.post("/api/reviews/", {}), 403)
        self.expect_status(self.client.patch(url, {"rating": 1}), 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.authenticate(self.customer)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_public_statistics(self):
        """Verify public aggregates before and after creating data."""
        self.authenticate()
        empty = self.client.get("/api/base-info/")
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(empty.data["average_rating"], 0)
        self.create_offer()
        self.create_review()
        self.authenticate()
        self.assertEqual(self.client.get("/api/base-info/").data, {
            "review_count": 1, "average_rating": 4.0,
            "business_profile_count": 2, "offer_count": 1,
        })

    def test_review_requires_authentication(self):
        """Reject anonymous review reads and writes."""
        self.assertEqual(self.client.get("/api/reviews/").status_code, 401)
        self.expect_status(self.client.post("/api/reviews/", {}), 401)

    def test_review_target_must_be_business(self):
        """Reject customer accounts as review targets."""
        self.authenticate(self.customer)
        response = self.client.post("/api/reviews/", {
            "business_user": self.customer.pk, "rating": 4,
            "description": "No",
        })
        self.assertEqual(response.status_code, 400)

    def test_review_immutable_fields_and_missing(self):
        """Reject provider changes and missing review identifiers."""
        review = self.create_review()
        self.expect_status(self.client.patch(
            f"/api/reviews/{review['id']}/",
            {"business_user": self.other.pk},
        ), 400)
        self.expect_status(
            self.client.patch("/api/reviews/999999/", {"rating": 4}), 404,
        )

    def test_review_sort_order(self):
        """Verify rating ordering with two different reviews."""
        self.create_review()
        second = self.actor("second", "customer")
        self.authenticate(second)
        self.expect_status(self.client.post("/api/reviews/", {
            "business_user": self.business.pk, "rating": 2,
            "description": "Second",
        }), 201)
        response = self.client.get(
            f"/api/reviews/?business_user_id={self.business.pk}"
            "&ordering=rating",
        )
        self.assertEqual([item["rating"] for item in response.data], [2, 4])

    def test_empty_review_filters(self):
        """Accept empty optional review filter values."""
        self.create_review()
        response = self.expect_status(self.client.get(
            "/api/reviews/?business_user_id=&reviewer_id=&ordering=",
        ), 200)
        self.assertEqual(len(response.data), 1)

    def test_invalid_review_filter(self):
        """Reject malformed reviewer identifiers."""
        self.authenticate(self.customer)
        self.expect_status(
            self.client.get("/api/reviews/?reviewer_id=invalid"), 400,
        )

    def test_public_statistics_ignore_stale_token(self):
        """Allow public statistics with an invalid session token."""
        self.client.credentials(HTTP_AUTHORIZATION="Token invalid")
        response = self.expect_status(
            self.client.get("/api/base-info/"), 200,
        )
        self.assertEqual(response.data["review_count"], 0)

    def test_review_detail_has_no_unrequested_read_or_put(self):
        """Keep review GET detail and PUT outside the public contract."""
        review = self.create_review()
        url = f"/api/reviews/{review['id']}/"
        self.expect_status(self.client.get(url), 405)
        self.expect_status(self.client.put(url, {}), 405)

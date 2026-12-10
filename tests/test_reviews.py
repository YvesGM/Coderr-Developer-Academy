"""Review contracts and public aggregate statistics."""
from .base import ApiCase


class ReviewTests(ApiCase):
    """Validate review ownership, uniqueness, filters and statistics."""

    def test_review_and_filters(self):
        review = self.create_review()
        self.authenticate(self.business)
        for query in [f"business_user_id={self.business.pk}", f"reviewer_id={self.customer.pk}", "ordering=-rating"]:
            response = self.client.get(f"/api/reviews/?{query}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data[0]["id"], review["id"])

    def test_duplicate_and_rating(self):
        review = self.create_review()
        payload = {"business_user": self.business.pk, "rating": 5, "description": "Again"}
        self.assertEqual(self.client.post("/api/reviews/", payload).status_code, 400)
        url = f"/api/reviews/{review['id']}/"
        self.assertEqual(self.client.patch(url, {"rating": 6}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"rating": 0}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"rating": 5}).status_code, 200)

    def test_review_permissions(self):
        review = self.create_review()
        url = f"/api/reviews/{review['id']}/"
        self.authenticate(self.business)
        self.assertEqual(self.client.post("/api/reviews/", {}).status_code, 403)
        self.assertEqual(self.client.patch(url, {"rating": 1}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.authenticate(self.customer)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_public_statistics(self):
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
        self.assertEqual(self.client.get("/api/reviews/").status_code, 401)
        self.assertEqual(self.client.post("/api/reviews/", {}).status_code, 401)

    def test_review_target_must_be_business(self):
        self.authenticate(self.customer)
        response = self.client.post("/api/reviews/", {
            "business_user": self.customer.pk, "rating": 4, "description": "No",
        })
        self.assertEqual(response.status_code, 400)

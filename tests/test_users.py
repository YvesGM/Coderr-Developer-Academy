"""Authentication and profile API contracts."""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile

from .base import ApiCase


class UserTests(ApiCase):
    """Exercise registration, authentication and profile permissions."""

    def registration(self):
        """Return valid registration data for a new customer."""
        return {
            "username": "new_customer", "email": "new@example.test",
            "password": "Secure-test-246!",
            "repeated_password": "Secure-test-246!", "type": "customer",
        }

    def test_registration_and_login(self):
        """Verify registration and login return matching credentials."""
        payload = self.registration()
        response = self.client.post("/api/registration/", payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(set(response.data), {
            "token", "username", "email", "user_id",
        })
        login = self.client.post("/api/login/", {
            "username": payload["username"], "password": payload["password"],
        })
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.data, response.data)

    def test_invalid_registration(self):
        """Reject invalid roles, passwords, usernames and email data."""
        for field, value in [
            ("type", "admin"), ("repeated_password", "mismatch"),
            ("username", self.customer.username), ("email", "invalid"),
        ]:
            with self.subTest(field=field):
                payload = self.registration()
                payload[field] = value
                self.assertEqual(self.client.post(
                    "/api/registration/", payload,
                ).status_code, 400)

    def test_invalid_login(self):
        """Reject an incorrect password."""
        self.assertEqual(self.client.post("/api/login/", {
            "username": self.customer.username, "password": "wrong",
        }).status_code, 400)

    def test_profile_requires_authentication(self):
        """Require authentication for reads and ownership for writes."""
        url = f"/api/profile/{self.customer.pk}/"
        self.assertEqual(self.client.get(url).status_code, 401)
        self.authenticate(self.business)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {
            "first_name": "No",
        }).status_code, 403)

    def test_profile_patch(self):
        """Verify profile and linked user fields update together."""
        self.authenticate(self.business)
        url = f"/api/profile/{self.business.pk}/"
        response = self.client.patch(url, {
            "first_name": "Max", "email": "changed@example.test",
            "location": "Berlin",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["first_name"], "Max")
        self.assertEqual(response.data["email"], "changed@example.test")
        self.assertEqual(response.data["working_hours"], "")

    def test_profile_lists(self):
        """Verify authenticated lists contain only the requested role."""
        for role, expected in [("business", 2), ("customer", 1)]:
            url = f"/api/profiles/{role}/"
            self.authenticate()
            self.assertEqual(self.client.get(url).status_code, 401)
            self.authenticate(self.customer)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data), expected)
            self.assertTrue(all(x["type"] == role for x in response.data))

    def test_profile_missing(self):
        """Return 404 for a nonexistent profile."""
        self.authenticate(self.customer)
        self.expect_status(self.client.get("/api/profile/999999/"), 404)

    def test_image_upload(self):
        """Verify valid profile images can be uploaded."""
        self.authenticate(self.customer)
        response = self.upload_test_image(
            f"/api/profile/{self.customer.pk}/", "file",
        )
        self.expect_status(response, 200)
        self.assertTrue(response.data["file"].endswith(".png"))

    def test_registration_business(self):
        """Verify a registered provider has the business role."""
        payload = self.registration()
        payload["type"] = "business"
        data = self.expect_status(
            self.client.post("/api/registration/", payload), 201,
        ).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {data['token']}")
        profile = self.client.get(f"/api/profile/{data['user_id']}/")
        self.assertEqual(profile.data["type"], "business")

    def test_invalid_token(self):
        """Reject an invalid token on a protected profile."""
        self.client.credentials(HTTP_AUTHORIZATION="Token invalid")
        self.expect_status(
            self.client.get(f"/api/profile/{self.customer.pk}/"), 401,
        )

    def test_profile_role_cannot_be_changed(self):
        """Keep profile roles immutable during profile updates."""
        self.authenticate(self.customer)
        response = self.expect_status(self.client.patch(
            f"/api/profile/{self.customer.pk}/", {"type": "business"},
        ), 200)
        self.assertEqual(response.data["type"], "customer")

    def test_invalid_profile_image(self):
        """Reject invalid image content during profile updates."""
        self.authenticate(self.customer)
        upload = SimpleUploadedFile("bad.png", b"invalid", "image/png")
        self.expect_status(self.client.patch(
            f"/api/profile/{self.customer.pk}/",
            {"file": upload}, format="multipart",
        ), 400)

    def test_admin_without_marketplace_profile_cannot_login(self):
        """Reject admin-only accounts at the marketplace login."""
        get_user_model().objects.create_superuser(
            username="admin_only", password="Secure-test-246!",
        )
        self.expect_status(self.client.post("/api/login/", {
            "username": "admin_only", "password": "Secure-test-246!",
        }), 400)

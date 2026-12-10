"""Authentication and profile API contracts."""
from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from .base import ApiCase


class UserTests(ApiCase):
    """Exercise registration, authentication and profile permissions."""

    def registration(self):
        return {
            "username": "new_customer", "email": "new@example.test",
            "password": "Secure-test-246!",
            "repeated_password": "Secure-test-246!", "type": "customer",
        }

    def test_registration_and_login(self):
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
        self.assertEqual(self.client.post("/api/login/", {
            "username": self.customer.username, "password": "wrong",
        }).status_code, 400)

    def test_profile_requires_authentication(self):
        url = f"/api/profile/{self.customer.pk}/"
        self.assertEqual(self.client.get(url).status_code, 401)
        self.authenticate(self.business)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {
            "first_name": "No",
        }).status_code, 403)

    def test_profile_patch(self):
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
        self.authenticate(self.customer)
        self.expect_status(self.client.get("/api/profile/999999/"), 404)

    def test_image_upload(self):
        self.authenticate(self.customer)
        stream = BytesIO()
        Image.new("RGB", (4, 4)).save(stream, "PNG")
        upload = SimpleUploadedFile(
            "avatar.png", stream.getvalue(), "image/png",
        )
        with TemporaryDirectory() as media:
            with override_settings(MEDIA_ROOT=media):
                response = self.client.patch(
                    f"/api/profile/{self.customer.pk}/",
                    {"file": upload}, format="multipart",
                )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["file"].endswith(".png"))

    def test_registration_business(self):
        payload = self.registration()
        payload["type"] = "business"
        data = self.expect_status(
            self.client.post("/api/registration/", payload), 201,
        ).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {data['token']}")
        profile = self.client.get(f"/api/profile/{data['user_id']}/")
        self.assertEqual(profile.data["type"], "business")

    def test_invalid_token(self):
        self.client.credentials(HTTP_AUTHORIZATION="Token invalid")
        self.expect_status(
            self.client.get(f"/api/profile/{self.customer.pk}/"), 401,
        )

    def test_profile_role_cannot_be_changed(self):
        self.authenticate(self.customer)
        response = self.expect_status(self.client.patch(
            f"/api/profile/{self.customer.pk}/", {"type": "business"},
        ), 200)
        self.assertEqual(response.data["type"], "customer")

    def test_invalid_profile_image(self):
        self.authenticate(self.customer)
        upload = SimpleUploadedFile("bad.png", b"invalid", "image/png")
        self.expect_status(self.client.patch(
            f"/api/profile/{self.customer.pk}/",
            {"file": upload}, format="multipart",
        ), 400)

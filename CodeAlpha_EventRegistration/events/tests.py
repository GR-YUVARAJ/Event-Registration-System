from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Event, Registration

PASSWORD = "S3cure-pass!42"


class EventApiTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password=PASSWORD)
        self.bob = User.objects.create_user("bob", password=PASSWORD)
        self.event = Event.objects.create(
            title="PyCon",
            description="Python conference",
            location="Chennai",
            start_time=timezone.now() + timedelta(days=3),
            capacity=1,
        )

    def test_public_can_list_and_view_events(self):
        self.assertEqual(self.client.get("/api/events/").status_code, 200)
        res = self.client.get(f"/api/events/{self.event.id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["spots_left"], 1)

    def test_register_requires_login(self):
        res = self.client.post(f"/api/events/{self.event.id}/register/")
        self.assertEqual(res.status_code, 401)

    def test_signup_and_login_return_token(self):
        res = self.client.post(
            "/api/auth/signup/", {"username": "carol", "password": PASSWORD}
        )
        self.assertEqual(res.status_code, 201)
        self.assertIn("token", res.data)
        res = self.client.post(
            "/api/auth/login/", {"username": "carol", "password": PASSWORD}
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.data)

    def test_register_then_duplicate_is_rejected(self):
        self.client.force_authenticate(self.alice)
        url = f"/api/events/{self.event.id}/register/"
        self.assertEqual(self.client.post(url).status_code, 201)
        self.assertEqual(self.client.post(url).status_code, 409)

    def test_full_event_rejects_new_registration(self):
        self.client.force_authenticate(self.alice)
        self.client.post(f"/api/events/{self.event.id}/register/")
        self.client.force_authenticate(self.bob)
        res = self.client.post(f"/api/events/{self.event.id}/register/")
        self.assertEqual(res.status_code, 400)

    def test_cancel_frees_spot_and_allows_reregister(self):
        self.client.force_authenticate(self.alice)
        reg_id = self.client.post(f"/api/events/{self.event.id}/register/").data["id"]
        res = self.client.delete(f"/api/registrations/{reg_id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["status"], "cancelled")
        self.assertEqual(self.event.spots_left, 1)
        self.assertEqual(
            self.client.post(f"/api/events/{self.event.id}/register/").status_code, 201
        )

    def test_user_sees_only_own_registrations(self):
        reg = Registration.objects.create(user=self.alice, event=self.event)
        self.client.force_authenticate(self.bob)
        self.assertEqual(len(self.client.get("/api/registrations/").data), 0)
        self.assertEqual(self.client.delete(f"/api/registrations/{reg.id}/").status_code, 404)

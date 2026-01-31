from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class UsersTestCase(APITestCase):
    def setUp(self):
        self.user_credits = {"username": "user", "password": "userpass"}
        self.admin_credits = {"username": "admin", "password": "adminpass"}

        self.admin = User.objects.create_superuser(**self.admin_credits)
        self.user = User.objects.create(**self.user_credits)

    def test_profile_view(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], "user")
        self.assertEqual(response.data["balance"], "0.00")

    def test_promote_view(self):
        self.client.force_authenticate(self.admin)
        ## Invalid user id scenario
        response = self.client.post(
            reverse("promote"), data={"user": 123123123}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        ## Valid user id scenario
        response = self.client.post(
            reverse("promote"), data={"user": self.user.pk}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # refresh_from_db() is required since were using force_authenticate which
        # directly passes the given user object as request.user so the endpoint so
        # the view is gonna recieve the old data which is not synced with db
        # (its just a weird problem with api tests, this wouldn't happen in a
        # real scenario or if we just authenticate correctly)
        self.user.refresh_from_db()
        # Check user status after promoting
        self.client.force_authenticate(self.user)
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "manager")

    def test_charge_view(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["balance"], "0.00")

        response = self.client.post(reverse("charge"), data={"amount": 10})
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse("charge"), data={"amount": 2})
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["balance"], "12.00")

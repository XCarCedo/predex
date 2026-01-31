from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, force_authenticate

from .models import User


class UsersTestCase(APITestCase):
    def setUp(self):
        self.user_credits = {"username": "user", "password": "userpass"}
        self.admin_credits = {"username": "admin", "password": "adminpass"}

        self.admin = User.objects.create_superuser(**self.admin_credits)
        self.user = User.objects.create(**self.user_credits)
        self.urls = {
            "profile-view": reverse("profile"),
            "promote-view": reverse("promote"),
        }

    def test_profile_view(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(self.urls["profile-view"])
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], "user")
        self.assertEqual(response.data["balance"], "0.00")

    def test_promote_view(self):
        self.client.force_authenticate(self.admin)
        ## Invalid user id scenario
        response = self.client.post(
            self.urls["promote-view"], data={"user": 123123123}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        ## Valid user id scenario
        response = self.client.post(
            self.urls["promote-view"], data={"user": self.user.pk}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        # Check user status after promoting
        self.client.force_authenticate(self.user)
        response = self.client.get(self.urls["profile-view"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "manager")

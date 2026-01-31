from django.contrib.auth.models import AnonymousUser
from django.db.models import F
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from users import models

from . import serializers


class ProfileView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = serializers.ProfileSerializer

    def get_object(self):
        # Always return the logged-in user, ignore URL parameters
        return self.request.user


class PromoteToManagerView(generics.GenericAPIView):
    serializer_class = serializers.PromoteToManagerSerializer
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        requested_user = serializer.validated_data["user"]
        if requested_user.is_manager:
            return Response(
                {
                    "status": True,
                    "message": "Requested user is already a manager",
                }
            )
        else:
            requested_user.is_manager = True
            requested_user.save()
            return Response(
                {
                    "status": True,
                    "message": "Changed requested user's role to manager",
                }
            )


class ChargeView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = serializers.ChargeSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data["amount"]
        self.request.user.balance = F("balance") + amount  # type: ignore
        self.request.user.save()
        return Response(
            {
                "status": True,
                "message": "successfully increased user's balance",
                "new_balance": self.request.user.balance,  # type: ignore
            }
        )

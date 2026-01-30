from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import serializers


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "balance": request.user.balance,
                "role": "manager" if request.user.is_manager else "user",
            }
        )


class PromoteToManagerView(APIView):
    serializer_class = serializers.PromoteToManagerSerializer
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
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

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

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

from django.contrib.auth.models import AnonymousUser
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsManagerOrReadOnlyPermission(BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:
        if request.method in SAFE_METHODS:
            return True

        return not isinstance(request.user, AnonymousUser) and (
            request.user.is_manager or request.user.is_staff  # type: ignore
        )


class IsManagerOrStaff(BasePermission):
    def has_permission(self, request: Request, view: APIView):
        return not isinstance(request.user, AnonymousUser) and (
            request.user.is_manager or request.user.is_staff  # type: ignore
        )

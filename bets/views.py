from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework import permissions as drf_permissions
from rest_framework.response import Response

from . import models, permissions, serializers


class BetListView(generics.ListCreateAPIView):
    queryset = models.Bet.objects.all()
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BetDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Bet.objects.all()
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]


class BuySharesView(generics.GenericAPIView):
    serializer_class = serializers.BuyShareSerializer
    permission_classes = [drf_permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        requested_bet: models.Bet = get_object_or_404(
            models.Bet, pk=kwargs.get("pk")
        )
        return Response(
            {
                "id": requested_bet.pk,
                "yes_share_price": requested_bet.yes_share_price,
                "no_share_price": requested_bet.no_share_price,
            }
        )

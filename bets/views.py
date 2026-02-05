from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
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

    def _bet_is_valid(self, bet: models.Bet):
        if not bet.active:
            return Response(
                {"detail": "No Bet matches the given query."},
                status.HTTP_404_NOT_FOUND,
            )

    def get(self, request, *args, **kwargs):
        requested_bet: models.Bet = get_object_or_404(
            models.Bet, pk=kwargs.get("pk")
        )
        self._bet_is_valid(requested_bet)
        return Response(
            {
                "id": requested_bet.pk,
                "yes_share_price": requested_bet.yes_share_price,
                "no_share_price": requested_bet.no_share_price,
            }
        )

    def post(self, request, *args, **kwargs):
        requested_bet: models.Bet = get_object_or_404(
            models.Bet, pk=kwargs.get("pk")
        )
        self._bet_is_valid(requested_bet)
        # Validate data
        serializer = self.get_serializer(data=request.POST or None)
        serializer.is_valid(raise_exception=True)
        # Check the cost of this transaction
        cost = {
            "yes": serializer.validated_data["amount"]
            * requested_bet.yes_share_price,
            "no": serializer.validated_data["amount"]
            * requested_bet.no_share_price,
        }[serializer.validated_data["side"]]
        # Check if balance is enough
        if request.user.balance < cost:
            return Response(
                {"status": False, "detail": "Balance isn't enough."},
                status.HTTP_409_CONFLICT,
            )
        # Buy the shares and decrease user balance accordingly
        with transaction.atomic():
            request.user.balance = F("balance") - cost
            share = models.Share.objects.create(
                buyer=request.user,
                bet=requested_bet,
                side=serializer.validated_data["side"].upper(),
                count=serializer.validated_data["amount"],
                bought_for=cost,
            )

            request.user.save()
            share.save()
        return Response(
            {"status": True, "message": "Successfuly bought shares."}
        )

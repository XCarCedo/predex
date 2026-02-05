from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework import permissions as drf_permissions
from rest_framework.response import Response

from . import models, permissions, serializers
from .utils import bet_is_valid


class BetListView(generics.ListCreateAPIView):
    queryset = models.Bet.objects.filter(active=True)
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BetDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Bet.objects.filter(active=True)
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]


class EndBetView(generics.GenericAPIView):
    permission_classes = [permissions.IsManagerOrStaff]
    serializer_class = serializers.EmptySerializer

    @extend_schema(
        responses={
            "200": OpenApiResponse(
                description="Success response",
                response={
                    "type": "object",
                    "properties": {
                        "total_money": {"type": "number", "format": "decimal"},
                        "jackpot": {"type": "number", "format": "decimal"},
                        "message": {"type": "string"},
                    },
                },
            ),
            "404": OpenApiResponse(description="Not found"),
        }
    )
    def get(self, request, *args, **kwargs):
        # Get the bet object and verify that its not soft deleted
        requested_bet: models.Bet = get_object_or_404(
            models.Bet.objects.prefetch_related("shares"), pk=kwargs.get("pk")
        )
        bet_is_valid(requested_bet)
        # Calculate the total amount of money spent on this bet by shares
        related_shares = requested_bet.shares  # type: ignore
        jackpot = requested_bet.jackpot
        total = Decimal("0.00")
        for share in related_shares.all():
            total += share.bought_for
        # Calculate the profit
        profit = total - jackpot
        return Response(
            {
                "total_money": total,
                "jackpot": requested_bet.jackpot,
                "message": f"There's a total of {total}$ spent on this bet"
                f" and with the jackpot of {jackpot}$ there will be a "
                f"{'gain' if profit > 0 else 'loss'} of {profit}$",
            }
        )

    @extend_schema(
        responses={
            "200": OpenApiResponse(
                description="Success response",
                response={
                    "type": "object",
                    "properties": {
                        "status": {"type": "boolean"},
                        "message": {"type": "string"},
                    },
                },
            ),
            "404": OpenApiResponse(description="Not found"),
        }
    )
    def post(self, request, *args, **kwargs):
        # Get the bet object and verify that its not soft deleted
        requested_bet: models.Bet = get_object_or_404(
            models.Bet.objects.prefetch_related("shares__buyer"),
            pk=kwargs.get("pk"),
        )
        bet_is_valid(requested_bet)
        # Iterate over the shares and give the users their won shares
        with transaction.atomic():
            related_shares = requested_bet.shares  # type: ignore
            for share in related_shares.all():
                share_buyer = share.buyer
                share_buyer.balance = F("balance") + (
                    share.count * requested_bet.base_share_price
                )
                share_buyer.save()
            requested_bet.active = False
            requested_bet.save()
        return Response(
            {
                "status": True,
                "message": "Successfully ended the bet and gave winning share holders their prizes",
            }
        )


class BuySharesView(generics.GenericAPIView):
    serializer_class = serializers.BuyShareSerializer
    permission_classes = [drf_permissions.IsAuthenticated]

    @extend_schema(
        responses={
            "200": OpenApiResponse(
                description="Success response",
                response={
                    "type": "object",
                    "properties": {
                        "id": {"type": "number", "format": "int"},
                        "yes_share_price": {
                            "type": "number",
                            "format": "decimal",
                        },
                        "no_share_price": {
                            "type": "number",
                            "format": "decimal",
                        },
                    },
                },
            ),
            "404": OpenApiResponse(description="Not found"),
        }
    )
    def get(self, request, *args, **kwargs):
        requested_bet: models.Bet = get_object_or_404(
            models.Bet, pk=kwargs.get("pk")
        )
        bet_is_valid(requested_bet)
        return Response(
            {
                "id": requested_bet.pk,
                "yes_share_price": requested_bet.yes_share_price,
                "no_share_price": requested_bet.no_share_price,
            }
        )

    @extend_schema(
        responses={
            "200": OpenApiResponse(
                description="Success response",
                response={
                    "type": "object",
                    "properties": {
                        "status": {"type": "boolean"},
                        "message": {"type": "string"},
                    },
                },
            ),
            "404": OpenApiResponse(description="Not found"),
        }
    )
    def post(self, request, *args, **kwargs):
        requested_bet: models.Bet = get_object_or_404(
            models.Bet, pk=kwargs.get("pk")
        )
        bet_is_valid(requested_bet)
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

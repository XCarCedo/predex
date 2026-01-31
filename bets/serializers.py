from rest_framework import serializers

from . import models


class BetSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Bet
        fields = (
            "title",
            "description",
            "base_share_price",
            "yes_shares_sold",
            "no_shares_sold",
        )
        read_only_fields = (
            "base_share_price",
            "yes_shares_sold",
            "no_shares_sold",
        )

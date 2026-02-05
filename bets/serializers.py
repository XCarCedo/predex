from rest_framework import serializers

from . import models


class BetSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Bet
        fields = (
            "id",
            "title",
            "description",
            "jackpot",
            "base_share_price",
            "yes_shares_sold",
            "no_shares_sold",
        )
        read_only_fields = (
            "yes_shares_sold",
            "no_shares_sold",
        )


class BuyShareSerializer(serializers.Serializer):
    side = serializers.ChoiceField(("yes", "no"))
    amount = serializers.IntegerField()


class EmptySerializer(serializers.Serializer):
    pass

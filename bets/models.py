from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from .utils import calculate_price


class Bet(models.Model):
    title = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )

    base_share_price = models.DecimalField(
        default=Decimal("1"), decimal_places=2, max_digits=10
    )
    jackpot = models.IntegerField(default=1000)

    yes_shares_sold = models.IntegerField(default=0)
    no_shares_sold = models.IntegerField(default=0)

    no_share_price = models.DecimalField(
        decimal_places=2, max_digits=10, blank=True, null=True
    )
    yes_share_price = models.DecimalField(
        decimal_places=2, max_digits=10, blank=True, null=True
    )
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    def _update_prices(self):
        """
        Calculates share prices for bets. Called by signals in two scenarios:

        1. Initial creation: Uses jackpot and base_share_price only (no shares sold yet).
        2. Share purchase: Recalculates using current share counts plus base values.
        """
        _prices = calculate_price(
            self.yes_shares_sold,
            self.no_shares_sold,
            self.base_share_price,
            self.jackpot,
        )

        self.yes_share_price = _prices["no"]
        self.no_share_price = _prices["yes"]
        self.save()


class Share(models.Model):
    class ShareSideChoices(models.TextChoices):
        YES = "YES", _("yes")
        NO = "NO", _("no")

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shares",
    )
    bet = models.ForeignKey(
        Bet, on_delete=models.CASCADE, related_name="shares"
    )
    side = models.CharField(max_length=3, choices=ShareSideChoices)
    count = models.IntegerField()
    bought_for = models.DecimalField(max_digits=10, decimal_places=2)

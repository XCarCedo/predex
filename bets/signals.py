from django.db.models import Sum
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Bet, Share


@receiver([post_save, post_delete], sender=Share)
def update_bet_prices_on_new_share(sender, instance, **kwargs):
    bet = instance.bet
    bet._update_prices()


@receiver([post_save], sender=Bet)
def create_bet_prices_at_start(sender, instance, **kwargs):
    instance._update_prices()

from django.db.models.signals import post_delete, post_init, post_save
from django.dispatch import receiver

from .models import Bet, Share


@receiver([post_delete], sender=Share)
def update_bet_prices_on_share_delete(sender, instance, **kwargs):
    """
    Decreases x_shares_sold by the amount that was deleted.
    Updates the share prices by accessing the related bet
    through the deleted instance since there's new data
    """
    if instance.side == instance.ShareSideChoices.YES:
        instance.bet.yes_shares_sold -= instance.count
    else:
        instance.bet.no_shares_sold -= instance.count
    instance.bet.save()
    instance.bet._update_prices()


@receiver([post_save], sender=Share)
def update_bet_prices_on_new_share(sender, instance, created, **kwargs):
    """
    Increases x_shares_sold by the amount that was created.
    Updates the share prices by accessing the related bet
    through the created instance since there's new data.
    """
    if not created:
        return
    if instance.side == instance.ShareSideChoices.YES:
        instance.bet.yes_shares_sold += instance.count
    else:
        instance.bet.no_shares_sold += instance.count
    instance.bet.save()

    instance.bet._update_prices()


@receiver([post_save], sender=Bet)
def create_bet_prices_at_start(sender, instance, created, **kwargs):
    if not created:
        return
    instance._update_prices()

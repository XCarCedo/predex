from decimal import Decimal

from django.http import Http404

from . import models


def calculate_price(
    yes_shares, no_shares, base_share_price=Decimal(1), jackpot=100
):
    """
    Calculate live YES and NO share prices for a binary prediction market.

    Parameters:
        yes_shares (float): Total YES shares sold
        no_shares (float): Total NO shares sold
        base_share_price (float): Max price per share (default 1)
        jackpot (float): Initial liquidity to stabilize early prices

    Returns:
        dict: {'yes': yes_price, 'no': no_price}
    """
    effective_yes = yes_shares + jackpot
    effective_no = no_shares + jackpot

    total = effective_yes + effective_no

    yes_price = Decimal(effective_yes / total) * base_share_price
    no_price = Decimal(effective_no / total) * base_share_price

    return {"yes": round(yes_price, 4), "no": round(no_price, 4)}


def bet_is_valid(bet: models.Bet):
    if not bet.active:
        raise Http404({"detail": "No Bet matches the given query."})

import random


def calculate_price(yes_shares, no_shares, base_share_price=1, jackpot=100):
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

    yes_price = (effective_yes / total) * base_share_price
    no_price = (effective_no / total) * base_share_price

    return {"yes": round(yes_price, 4), "no": round(no_price, 4)}


for x in range(10):
    yes_shares = random.randint(5000, 10000)
    no_shares = random.randint(1, 5000)
    base_share_price = 1

    calculated_price = calculate_price(yes_shares, no_shares, base_share_price)
    yes_price, no_price = calculated_price["yes"], calculated_price["no"]

    print(
        f"Yes shares: {yes_shares}\n"
        f"No shares: {no_shares}\n"
        f"price for yes and no shares: {yes_price}, {no_price}\n"
        "--------------------------------\n"
    )

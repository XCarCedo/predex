# Predex
**Predex** (Prediction Exchange) is a Polymarket-like binary prediction market API built with Django REST Framework (DRF).

## Ideology
In simple terms, admins create bets with a default jackpot of $1000 to stabilize predictions and incentivize users to participate by buying shares. users can buy any amount of x shares they want (x meaning YES or NO shares) When an admin ends a bet, all winning shareholders receive `base_share_price` (default: $1) multiplied by their share count. for example:
1) Managers create a bet named 'x' with a jackpot of $1000
2) User y buys 30 shares and because the jackpot doesn't affect prices yes and no shares are worth exactly base_share_price/2 (0.5 by default), so the user spends approximately $15
3) Share prices update in real-time. While small purchases have minimal impact, prices fluctuate (e.g., ~$0.51 YES | ~$0.49 NO).
4) When managers end the bet, winning shareholders receive `share_count × base_share_price`. In our scenario, User Y would win $30 if on the winning side.

If you care to understand how the live pricing algorithm works check <a href="example.py">example.py</a>

## Setup

```bash
git clone https://github.com/XCarCedo/predex.git
cd predex

pip install uv
# Skip if uv is already installed

uv sync
uv run manage.py migrate
uv run manage.py runserver
```

## Features
- Fully test driven
- JWT based authentication
- Documented (schema, redoc, swagger)
- Customizable

## Docs
Documentation endpoints:

Schema: /api/v1/schema/

Swagger: /api/v1/schema/swagger/

Redoc: /api/v1/docs/redoc/
from decimal import Decimal

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    balance = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal()
    )
    # Managers can review/verify bets that have expired and also create new ones
    # without having access to django's admin panel
    is_manager = models.BooleanField(default=False)

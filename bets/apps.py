from django.apps import AppConfig


class BetsConfig(AppConfig):
    name = "bets"

    def ready(self):
        from . import signals

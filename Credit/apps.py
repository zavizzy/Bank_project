from django.apps import AppConfig


class CreditConfig(AppConfig):
    name = 'Credit'

    def ready(self):
        from .tasks import loan_percents


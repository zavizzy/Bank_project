# transaction/apps.py
from django.apps import AppConfig


class TransactionConfig(AppConfig):
    """
    Конфигурация приложения transaction.

    Поля:
        default_auto_field: str — тип автоматического первичного ключа по умолчанию
        name: str — имя приложения
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'transaction'

    def ready(self):
        """
        Метод вызывается при готовности приложения.

        Импортирует модуль signal для регистрации сигналов Django.
        Сигналы из transaction.signal будут подключены при старте приложения.
        """
        import transaction.signal
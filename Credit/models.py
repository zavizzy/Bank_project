from django.db import models
from django.contrib.auth import get_user_model
from transaction.models import Transactions

User = get_user_model()


class CreditInfo(models.Model):
    """
    Модель информации о кредите пользователя.

    Хранит полные данные о выданном кредите: сумму, процентную ставку,
    срок, остаток долга, статус и историю начисления процентов.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name='Имя пользователя',
        related_name='credit_username'
    )
    """Заёмщик. PROTECT — запрет удаления пользователя с активным кредитом."""

    count = models.DecimalField(
        decimal_places=2,
        max_digits=10,
        verbose_name='Сумма кредита '
    )
    """Начальная сумма выданного кредита (без процентов)."""

    issue_transaction = models.ForeignKey(
        Transactions,
        on_delete=models.PROTECT,
        related_name='loan_transaction'
    )
    """Транзакция выдачи кредита (связь с операцией в системе)."""

    start_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата выдачи'
    )
    """Дата и время оформления кредита. Заполняется автоматически."""

    count_of_time = models.PositiveIntegerField(
        verbose_name='Срок (месяцев)'
    )
    """Срок кредита в месяцах."""

    status = models.CharField(
        max_length=20,
        default='Active',
        verbose_name='Статус кредит'
    )
    """
    Статус кредита.
    Возможные значения: 'Active' (активен), 'Closed' (закрыт), 'Overdue' (просрочен).
    """

    percent = models.DecimalField(
        decimal_places=2,
        max_digits=5,
        verbose_name='Процент по кредиту'
    )
    """Годовая процентная ставка по кредиту."""

    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Остаток долга'
    )
    """Текущий остаток долга с учётом начисленных процентов и внесённых платежей."""

    last_interest_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата последнего начисления процентов'
    )
    """Дата последнего начисления процентов. Используется для расчёта следующего начисления."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

user = get_user_model()


class Profile(models.Model):
    """
    Модель профиля пользователя для хранения дополнительной информации.

    Поля:
        balance: PositiveIntegerField — текущий баланс пользователя
    """
    balance = models.PositiveIntegerField(verbose_name='Баланс пользователя')


class Transactions(models.Model):
    """
    Модель финансовой транзакции между пользователями.

    Хранит информацию о переводе средств: отправитель, получатель,
    сумма, дата/время и криптографический хеш для проверки целостности.

    Поля:
        from_who: ForeignKey — отправитель средств (ссылка на User)
        to_who: ForeignKey — получатель средств (ссылка на User)
        count: PositiveIntegerField — сумма перевода
        date_time: DateTimeField — дата и время совершения транзакции
        hash_code: CharField — хеш-код транзакции для верификации
    """
    from_who = models.ForeignKey(
        user,
        on_delete=models.PROTECT,
        verbose_name='Поступление средств',
        related_name='transactions_from_who'
    )
    to_who = models.ForeignKey(
        user,
        on_delete=models.PROTECT,
        verbose_name='Отправка средств',
        related_name='transactions_to_who'
    )
    count = models.PositiveIntegerField(verbose_name='Сумма перевода')
    date_time = models.DateTimeField(default=timezone.now, verbose_name='Дата и время')
    hash_code = models.CharField(verbose_name='Хеш транзакции')

    def __str__(self):
        """Строковое представление транзакции."""
        return f'{self.from_who_id, self.to_who_id, self.count, self.hash_code}'


class Crystalpay(models.Model):
    """
    Модель для отслеживания платежей через Crystal Pay.

    Хранит информацию о платежах, их статусе и времени создания.

    Поля:
        user: ForeignKey — пользователь, инициировавший платёж
        id_payment: CharField — уникальный идентификатор транзакции в Crystal Pay
        amount: PositiveIntegerField — сумма платежа
        state: CharField — статус платежа (по умолчанию 'notpayed')
        created_at: DateTimeField — дата и время создания записи (автоматически)
    """
    user = models.ForeignKey(user, on_delete=models.PROTECT, verbose_name='Юзер')
    id_payment = models.CharField(verbose_name='ID транзакции')
    amount = models.PositiveIntegerField(verbose_name='Сумма перевода')
    state = models.CharField(default='notpayed', verbose_name='Статус транзакции')
    created_at = models.DateTimeField(auto_now=True, verbose_name='Дата и время транзакции')

    def __str__(self):
        """Строковое представление платежа."""
        return f'{self.id_payment, self.state}'
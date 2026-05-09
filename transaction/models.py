from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

user = get_user_model()

class Profile(models.Model):
    balance = models.PositiveIntegerField(verbose_name='Баланс пользователя')

class Transactions(models.Model):
    from_who = models.ForeignKey(user, on_delete=models.PROTECT, verbose_name='Поступление средств',
                                 related_name='transactions_from_who')
    to_who = models.ForeignKey(user, on_delete=models.PROTECT, verbose_name='Отправка средств',
                               related_name='transactions_to_who')
    count = models.PositiveIntegerField(verbose_name='Сумма перевода')
    date_time = models.DateTimeField(default=timezone.now, verbose_name='Дата и время')
    hash_code = models.CharField(verbose_name='Хеш транзакции')



    def __str__(self):
        return f'{self.from_who_id, self.to_who_id, self.count, self.hash_code}'

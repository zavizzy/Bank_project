from django.db import models
from django.contrib.auth import get_user_model
from transaction.models import Transactions

User = get_user_model()

class CreditInfo(models.Model):
    user = models.ForeignKey(User,
                             on_delete=models.PROTECT,
                             verbose_name='Имя пользователя',
                             related_name='credit_username'
                             )
    count = models.DecimalField(decimal_places=2,
                                max_digits=10,
                                verbose_name='Сумма кредита '
                                )
    issue_transaction = models.ForeignKey(Transactions,
                                          on_delete=models.PROTECT,
                                          related_name='loan_transaction'
                                          )
    start_date = models.DateTimeField(auto_now_add=True,
                                      verbose_name='Дата выдачи'
                                      )
    count_of_time = models.PositiveIntegerField(verbose_name='Срок (месяцев)')
    status = models.CharField(max_length=20,
                              default='Active',
                              verbose_name='Статус кредит'
                              )
    percent = models.DecimalField(decimal_places=2,
                                  max_digits=5,
                                  verbose_name='Процент по кредиту'
                                  )
    balance = models.DecimalField(max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Остаток долга'
    )
    last_interest_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата последнего начисления процентов'
    )
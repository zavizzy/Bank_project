from datetime import timedelta
from django.tasks import task
from django_scheduled_tasks import periodic_task
from .models import CreditInfo
from decimal import Decimal
from django.utils import timezone
from .credit_payment import calculate_interest


@periodic_task(interval=timedelta(minutes=1))
@task
def loan_percents():
    """
    Периодическая задача для начисления процентов по кредитам.

    Запускается каждую минуту.
    В текущей реализации закомментирована и не выполняет действий.

    Исходная логика (закомментирована):
    - Получает все кредиты из CreditInfo
    - Проверяет разницу между текущей датой и start_date
    - Если количество дней кратно 1 (каждый день), начисляет проценты
    - Округляет сумму до 2 знаков и добавляет к остатку loan.count

    Параметры:
        Нет

    Возвращает:
        None
    """
    pass
    # loans = CreditInfo.objects.all()
    # for loan in loans:
    #     date = timezone.now() - loan.start_date
    #     if date.days % 1 == 0:
    #         new_count = calculate_interest(float(loan.percent), float(loan.count), float(loan.count_of_time))
    #         loan.count += round(Decimal(new_count), 2)
    #         loan.save()
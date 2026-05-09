from datetime import timedelta
from django.tasks import task
from django_scheduled_tasks import periodic_task
from .models import CreditInfo
from decimal import Decimal
from django.utils import timezone
from .credit_payment import calc_interest


@periodic_task(interval=timedelta(minutes=1))
@task
def loan_percents():
    loans = CreditInfo.objects.all()
    for loan in loans:
        date = timezone.now() - loan.start_date
        if date.days % 1 == 0:
            new_count = calc_interest(float(loan.percent), float(loan.count), float(loan.count_of_time))
            loan.count += round(Decimal(new_count), 2)
            loan.save()

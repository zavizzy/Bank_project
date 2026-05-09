from .models import CreditInfo
from transaction.finance_operations import hash_code
from django.utils import timezone
from transaction.models import Transactions


def repayments(*args):
    loan = CreditInfo.objects.get(user=args[0])
    loan.count -= int(args[1])
    loan.save()
    current_datetime = timezone.now()

    hashcode = hash_code(args[0], 27, int(args[1]), current_datetime)
    transaction = Transactions(from_who_id=args[0],
                               to_who_id=27,
                               count=int(args[1]),
                               date_time=current_datetime,
                               hash_code=hashcode)
    transaction.save()


def calc_interest(percent, count, long):
    new_count = count * (percent / 100) * (long / 12)
    return new_count



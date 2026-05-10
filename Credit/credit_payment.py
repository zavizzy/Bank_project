from decimal import Decimal
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import CreditInfo
from .interest_utils import calculate_interest
from transaction.models import Transactions
from transaction.finance_operations import hash_code

User = get_user_model()


def repay_credit(user, payment_amount):
    try:
        credit = CreditInfo.objects.get(user=user, status='Active')
    except CreditInfo.DoesNotExist:
        return None

    payment = Decimal(str(payment_amount))
    current_date = timezone.now()
    days = (current_date - credit.last_interest_date).days

    if days < 0:
        days = 0
    interest = calculate_interest(credit.balance, credit.percent, days)

    print(f"\n📊 Платёж: {payment} руб")
    print(f"📆 Дней с прошлого платежа: {days}")
    print(f"📈 Начислено процентов: {interest} руб")

    if payment >= interest:
        interest_paid = interest
        principal_paid = payment - interest
    else:
        interest_paid = payment
        principal_paid = Decimal('0.00')

    new_balance = credit.balance - principal_paid

    if new_balance < 0:
        new_balance = Decimal('0.00')

    print(f"💸 Погашено процентов: {interest_paid} руб")
    print(f"💰 Погашено тела кредита: {principal_paid} руб")
    print(f"📉 Новый остаток долга: {new_balance} руб")

    credit.balance = new_balance
    credit.last_interest_date = current_date

    if new_balance <= 0:
        credit.status = 'Closed'
        print(f"🎉 КРЕДИТ ПОЛНОСТЬЮ ПОГАШЕН! 🎉")

    credit.save()
    bank = User.objects.get(username='BANK1')
    hashcode = hash_code(user.id, bank.id, float(payment), current_date)

    transaction = Transactions.objects.create(
        from_who=user,
        to_who=bank,
        count=payment,
        date_time=current_date,
        hash_code=hashcode
    )

    return {
        'interest_paid': float(interest_paid),
        'principal_paid': float(principal_paid),
        'new_balance': float(new_balance),
        'is_closed': new_balance <= 0,
        'transaction_id': transaction.id
    }


def get_credit_info(user):

    try:
        credit = CreditInfo.objects.get(user=user, status='Active')
    except CreditInfo.DoesNotExist:
        return None

    current_date = timezone.now()
    days = (current_date - credit.last_interest_date).days

    if days < 0:
        days = 0

    accrued_interest = calculate_interest(credit.balance, credit.percent, days)

    return {
        'credit_id': credit.id,
        'original_amount': float(credit.count),
        'balance': float(credit.balance),
        'percent': float(credit.percent),
        'months_total': credit.count_of_time,
        'start_date': credit.start_date,
        'last_interest_date': credit.last_interest_date,
        'accrued_interest': float(accrued_interest),
        'total_debt': float(credit.balance + accrued_interest),
        'status': credit.status
    }
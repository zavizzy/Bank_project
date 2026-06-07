from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from transaction.models import Transactions
from django.utils import timezone
from transaction.finance_operations import hash_code
from .models import User, CreditInfo
from .credit_payment import repay_credit, get_credit_info


@login_required
def get_credit(request):
    """
    Оформление кредита пользователем.

    GET: показывает страницу оформления кредита.
    POST: создаёт кредит, если у пользователя нет активного.
          Создаёт транзакцию от BANK1 к пользователю.
          Сохраняет CreditInfo со статусом 'Active'.

    Параметры:
        request: HttpRequest — объект HTTP-запроса

    Возвращает:
        HttpResponse: рендер страницы Credit/index.html с сообщением об успехе или ошибке
    """
    username = request.user

    if request.method == 'POST':
        count = request.POST.get('count')
        count_of_time = request.POST.get('count_of_time')
        percent = request.POST.get('percent')
        current_datetime = timezone.now()

        bank = User.objects.get(username='BANK1')

        if CreditInfo.objects.filter(user=username, status='Active').exists():
            return render(request, 'Credit/index.html', {
                'username': username.username,
                'error': 'У вас уже есть активный кредит!'
            })

        hashcode = hash_code(bank.id, username.id, int(count), current_datetime)
        transaction = Transactions.objects.create(
            from_who=bank,
            to_who=username,
            count=count,
            date_time=current_datetime,
            hash_code=hashcode
        )

        credit = CreditInfo.objects.create(
            user=username,
            count=count,
            balance=count,
            percent=percent,
            count_of_time=count_of_time,
            start_date=current_datetime,
            last_interest_date=current_datetime,
            issue_transaction=transaction,
            status='Active'
        )

        return render(request, 'Credit/index.html', {
            'username': username.username,
            'success': f'Кредит {count} руб выдан!'
        })

    return render(request, 'Credit/index.html', {'username': username.username})


@login_required
def loan_repayment(request):
    """
    Погашение кредита.

    GET: показывает информацию об активном кредите.
    POST: выполняет платёж через repay_credit.
          При успехе показывает остаток долга или сообщение о полном погашении.
          При ошибке показывает предупреждение.

    Параметры:
        request: HttpRequest — объект HTTP-запроса

    Возвращает:
        HttpResponse: рендер страницы Credit/loan_repayment.html с данными кредита или сообщением
    """
    username = request.user

    if request.method == 'GET':
        credit_info = get_credit_info(username)

        if credit_info is None:
            return render(request, 'Credit/loan_repayment.html', {
                'username': username.username,
                'error': 'У вас нет активного кредита'
            })

        return render(request, 'Credit/loan_repayment.html', {
            'username': username.username,
            'count_of_loan': credit_info['balance'],
            'percent': credit_info['percent'],
            'count_of_time': credit_info['months_total'],
            'accrued_interest': credit_info['accrued_interest'],
            'total_debt': credit_info['total_debt'],
            'original_amount': credit_info['original_amount']
        })

    if request.method == 'POST':
        count = request.POST.get('count')

        if not count or float(count) <= 0:
            credit_info = get_credit_info(username)
            return render(request, 'Credit/loan_repayment.html', {
                'username': username.username,
                'error': 'Введите корректную сумму',
                'count_of_loan': credit_info['balance'] if credit_info else 0,
                'percent': credit_info['percent'] if credit_info else 0,
                'count_of_time': credit_info['months_total'] if credit_info else 0,
                'accrued_interest': credit_info['accrued_interest'] if credit_info else 0,
                'total_debt': credit_info['total_debt'] if credit_info else 0
            })

        result = repay_credit(username, count)

        if result is None:
            return render(request, 'Credit/loan_repayment.html', {
                'username': username.username,
                'error': 'Нет активного кредита'
            })

        if result['is_closed']:
            return render(request, 'Credit/loan_repayment.html', {
                'username': username.username,
                'success': f'🎉 Кредит полностью погашен! Спасибо!'
            })

        return render(request, 'Credit/loan_repayment.html', {
            'username': username.username,
            'success': f'✅ Платёж на {count} руб принят. Остаток долга: {result["new_balance"]} руб'
        })

    credit_info = get_credit_info(username)
    return render(request, 'Credit/loan_repayment.html', {
        'username': username.username,
        'count_of_loan': credit_info['balance'],
        'percent': credit_info['percent'],
        'count_of_time': credit_info['months_total'],
        'accrued_interest': credit_info['accrued_interest'],
        'total_debt': credit_info['total_debt'],
        'original_amount': credit_info['original_amount']
    })
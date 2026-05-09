from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from transaction.models import Transactions
from django.utils import timezone
from transaction.finance_operations import hash_code
from .models import User, CreditInfo
from .credit_payment import repayments


@login_required
def get_credit(request):
    username = request.user
    if request.method == 'POST':
        username = request.user
        count = request.POST.get('count')
        count_of_time = request.POST.get('count_of_time')
        percent = request.POST.get('percent')
        current_datetime = timezone.now()
        bank = User.objects.get(username='BANK1')
        print(f'КОЛИЧЕСТВО{count}')
        hashcode = hash_code(bank.id, username.id, count, current_datetime)
        transaction = Transactions(from_who=bank,
                                   to_who=username,
                                   count=count,
                                   date_time=current_datetime,
                                   hash_code=hashcode)
        transaction.save()
        credit = CreditInfo(user=username,
                            count=count,
                            issue_transaction=transaction,
                            count_of_time=count_of_time,
                            percent=percent)
        credit.save()
        return render(request, 'Credit/index.html', {'username': username.username})


    return render(request, 'Credit/index.html', {'username': username})

@login_required()
def loan_repayment(request):
    if request.method == 'POST':
        user_id = request.user.id
        username = request.user
        count = request.POST.get('count')
        repayments(user_id, count)
        loan = CreditInfo.objects.get(user=request.user)
        return redirect('repayment')
    if request.method == 'GET':
        username = request.user
        loan = CreditInfo.objects.get(user=request.user)
        print(type(timezone.now().day - loan.start_date.day))
        return render(request, 'Credit/loan_repayment.html',
                      {'username': username,
                       'count_of_loan': loan.count,
                       'percent': loan.percent,
                       'count_of_time': loan.count_of_time})



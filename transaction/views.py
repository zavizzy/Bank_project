from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib.auth import get_user_model
from .models import Transactions
from django.contrib.auth.models import User
from .finance_operations import operations, hash_code
from django.utils import timezone

# Create your views here.
def test(request):
    return render(request, 'transaction/index.html')

@login_required
def transaction(request):
    if request.method == 'POST':
        users = get_user_model()
        data = users.objects.all()
        count = request.POST.get('count')
        s_name = request.POST.get('second_name')
        try:
            from_user = request.user
            balance_info = operations(from_user.id)
            if balance_info[0] + balance_info[1] < int(count):
                return render(request, 'transaction/transaction.html', context={'users': data,
                                                                            'from_user': from_user,
                                                                            'balance_info': balance_info,
                                                                            'message': 'Недостаточно денег на балансе'})

            to_user = User.objects.get(username=s_name)

            current_datetime = timezone.now()

            hashcode = hash_code(from_user.id, to_user.id, count, current_datetime)
            transaction = Transactions(from_who_id=from_user,
                                       to_who_id=to_user,
                                       count=count,
                                       date_time=current_datetime,
                                       hash_code=hashcode)

            transaction.save()


            balance_info[0] -= int(count)

            return render(request, 'transaction/transaction.html', context={'users': data,
                                                                            'from_user': from_user,
                                                                            'balance_info': balance_info})
        except User.DoesNotExist:
            return render(request, 'transaction/transaction.html',
                          {'error': 'Один из пользователпей не найден в базе данных'})

    if request.method == 'GET':
        from_user = request.user
        users = get_user_model()
        data = users.objects.all()
        return render(request, 'transaction/transaction.html', context={'users': data, 'from_user': from_user})
    else:
        return render(request, 'transaction/transaction.html')
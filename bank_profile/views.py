from django.contrib.auth import authenticate, login
from django.shortcuts import render
from django.utils import timezone
from .models import User
from transaction.models import Transactions
from transaction.finance_operations import hash_code
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import User

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        conf_password = request.POST.get('conf_password')

        # Проверка совпадения паролей
        if password != conf_password:
            return render(request, 'bank_profile/register.html', {'error': 'Пароли не совпадают'})

        # Создаём пользователя (сигнал сам создаст нулевую транзакцию)
        user = User.objects.create_user(username=username, email=email, password=password)

        # Специальный случай: создание BANK1 (банка)
        if username == 'BANK1':
            # Здесь можно добавить специальную логику для банка, если нужно
            # Но транзакция для BANK1 тоже создастся через сигнал
            return redirect('some_url')  # или render

        # Обычный пользователь
        return redirect('login_user')  # Перенаправляем на страницу входа

    return render(request, 'bank_profile/register.html')

# def register(request):
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         email = request.POST.get('email')
#         password = request.POST.get('password')
#         conf_password = request.POST.get('conf_password')
#         user = User.objects.create_user(username, email, password)
#         user.save()
#         current_datetime = timezone.now()
#         if username == 'BANK1':
#             hashcode = hash_code(25, 27, 100000000000, current_datetime, 'РЕГ')
#             transaction = Transactions(from_who_id=25,
#                                        to_who_id=27,
#                                        count=100000000000,
#                                        date_time=current_datetime,
#                                        hash_code=hashcode)
#             transaction.save()
#             return render(request, 'bank_profile/register.html')
#         user = User.objects.get(username=username)
#         bank = User.objects.get(username='BANK1')
#         hashcode = hash_code(user.id, bank.id, 0, current_datetime, 'REG')
#         transaction = Transactions(from_who=bank,
#                                    to_who=User.objects.get(username=username),
#                                    count=0,
#                                    date_time=current_datetime,
#                                    hash_code=hashcode)
#         transaction.save()
#     return render(request, 'bank_profile/register.html')

def login_user(request):
    if request.method == 'POST':
        login_username = request.POST.get('login')
        password = request.POST.get('password')
        user = authenticate(username=login_username, password=password)
        if user is not None:
            login(request, user)
    return render(request, 'bank_profile/login.html')

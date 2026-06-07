from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import User
from transaction.models import Transactions
from transaction.finance_operations import hash_code


def register(request):
    """
    Регистрация нового пользователя.

    GET: показывает форму регистрации.
    POST: проверяет пароли, создаёт пользователя через create_user.
          Если username == 'BANK1' — редирект на 'some_url'.
          Иначе — редирект на 'login_user'.

    Параметры:
        request: HttpRequest — объект HTTP-запроса.

    Возвращает:
        HttpResponse: рендер страницы регистрации или редирект.
    """
    if request.method == 'POST':
        username: str = request.POST.get('username')
        email: str = request.POST.get('email')
        password: str = request.POST.get('password')
        conf_password: str = request.POST.get('conf_password')

        if password != conf_password:
            return render(request, 'bank_profile/register.html', {'error': 'Пароли не совпадают'})

        user: User = User.objects.create_user(username=username, email=email, password=password)

        if username == 'BANK1':
            return redirect('some_url')

        return redirect('login_user')

    return render(request, 'bank_profile/register.html')


def login_user(request):
    """
    Аутентификация и вход пользователя.

    GET: показывает форму входа.
    POST: получает логин и пароль, вызывает authenticate.
          При успехе — login(request, user).
          Всегда возвращает страницу входа.

    Параметры:
        request: HttpRequest — объект HTTP-запроса.

    Возвращает:
        HttpResponse: рендер страницы login.html.
    """
    if request.method == 'POST':
        login_username: str = request.POST.get('login')
        password: str = request.POST.get('password')
        user: User | None = authenticate(username=login_username, password=password)
        if user is not None:
            login(request, user)
    return render(request, 'bank_profile/login.html')
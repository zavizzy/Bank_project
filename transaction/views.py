from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from .models import Transactions
from django.contrib.auth.models import User
from .finance_operations import operations, hash_code, crystal_payment
from django.utils import timezone


# Create your views here.
def test(request):
    """
    Тестовая страница для проверки работы приложения транзакций.

    Параметры:
        request: HttpRequest — объект HTTP-запроса

    Возвращает:
        HttpResponse: рендер страницы transaction/index.html
    """
    return render(request, 'transaction/index.html')


def test_crystal_payment(request):
    """
    Обработка платежа через Crystal Pay.

    GET: отображает страницу с формой Crystal Pay.
    POST: получает сумму, вызывает crystal_payment и перенаправляет на URL оплаты
          или возвращает страницу с результатом.

    Параметры:
        request: HttpRequest — объект HTTP-запроса

    Возвращает:
        HttpResponse: редирект на URL оплаты или рендер страницы crystalpay.html
    """
    if request.method == 'POST':
        count = request.POST.get('count')
        answer = crystal_payment(request.user, count)
        if answer:
            return redirect(answer['url'])
        return render(request, 'transaction/crystalpay.html', {'answer': answer})
    return render(request, 'transaction/crystalpay.html')


@login_required
def transaction(request):
    """
    Выполнение перевода средств между пользователями.

    GET: отображает страницу перевода со списком всех пользователей
         и информацией о балансе текущего пользователя.

    POST: выполняет перевод:
        1. Проверяет достаточно ли средств у отправителя
        2. Находит получателя по имени пользователя
        3. Создаёт транзакцию с хеш-кодом
        4. Сохраняет транзакцию и обновляет информацию о балансе

    Параметры:
        request: HttpRequest — объект HTTP-запроса

    Возвращает:
        HttpResponse: рендер страницы transaction/transaction.html с контекстом:
            - users: QuerySet — все пользователи системы
            - from_user: User — текущий авторизованный пользователь
            - balance_info: tuple — информация о балансе (приход/расход)
            - message/error: str — сообщение об ошибке (при наличии)
    """
    if request.method == 'POST':
        users = get_user_model()
        data = users.objects.all()
        count = request.POST.get('count')
        s_name = request.POST.get('second_name')

        try:
            from_user = request.user
            balance_info = operations(from_user.id)

            # Проверка достаточности средств
            if balance_info[0] + balance_info[1] < int(count):
                return render(request, 'transaction/transaction.html', context={
                    'users': data,
                    'from_user': from_user,
                    'balance_info': balance_info,
                    'message': 'Недостаточно денег на балансе'
                })

            to_user = User.objects.get(username=s_name)

            current_datetime = timezone.now()

            hashcode = hash_code(from_user.id, to_user.id, count, current_datetime)
            transaction = Transactions(
                from_who_id=from_user.id,
                to_who_id=to_user.id,
                count=count,
                date_time=current_datetime,
                hash_code=hashcode
            )
            transaction.save()

            balance_info[0] -= int(count)

            return render(request, 'transaction/transaction.html', context={
                'users': data,
                'from_user': from_user,
                'balance_info': balance_info
            })

        except User.DoesNotExist:
            return render(request, 'transaction/transaction.html',
                          {'error': 'Один из пользователпей не найден в базе данных'})

    if request.method == 'GET':
        from_user = request.user
        users = get_user_model()
        data = users.objects.all()
        return render(request, 'transaction/transaction.html', context={
            'users': data,
            'from_user': from_user
        })
    else:
        return render(request, 'transaction/transaction.html')
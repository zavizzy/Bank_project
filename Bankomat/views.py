from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .bankomat_logic import bankomat_transaction, bankomat_balance


@login_required
def add_money(request):
    """
    Пополнение счета через банкомат.

    GET: отображает страницу пополнения.
    POST: получает сумму, вызывает bankomat_transaction с кодом '43',
          затем рендерит index.html (результат не возвращается в шаблон).

    Параметры:
        request: HttpRequest — объект HTTP-запроса.

    Возвращает:
        HttpResponse: рендер страницы index.html
    """
    if request.method == 'POST':
        user = request.user
        count = request.POST.get('count')
        bankomat_transaction('43', user, count)
        render(request, 'Bankomat/index.html')
    return render(request, 'Bankomat/index.html')


@login_required
def withdraw_money(request):
    """
    Снятие денег через банкомат.

    GET: отображает страницу снятия.
    POST: получает сумму, вызывает bankomat_balance с кодом '43' и id пользователя,
          передает результат в шаблон withdraw.html.

    Параметры:
        request: HttpRequest — объект HTTP-запроса.

    Возвращает:
        HttpResponse: рендер страницы withdraw.html с переменной 'answer'
    """
    if request.method == 'POST':
        user = request.user
        count = request.POST.get('count')
        answer = bankomat_balance('43', user.id, count)
        return render(request, 'Bankomat/withdraw.html', {'answer': answer})
    return render(request, 'Bankomat/withdraw.html')
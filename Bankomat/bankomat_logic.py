from transaction.finance_operations import hash_code, operations
from django.utils import timezone
from transaction.models import Transactions
from django.contrib.auth import get_user_model

User = get_user_model()


def bankomat_transaction(bankomat, user, count):
    """
    Создание транзакции пополнения через банкомат.

    Создаёт две транзакции:
    1. От банкомата (bankomat) к пользователю (user) на сумму count.
    2. От BANK1 к банкомату на сумму count * 2 (комиссия?).

    Параметры:
        bankomat: str/int — идентификатор банкомата
        user: User — объект пользователя, который пополняет счёт
        count: str/int — сумма пополнения

    Возвращает:
        None
    """
    current_datetime = timezone.now()

    hashcode = hash_code(bankomat, user.id, count, current_datetime)
    transaction = Transactions(from_who_id=bankomat,
                               to_who_id=user.id,
                               count=count,
                               date_time=current_datetime,
                               hash_code=hashcode)
    transaction.save()
    bank_user = User.objects.get(username='BANK1')
    hashcode = hash_code(bank_user.id, bankomat, int(count) * 2, current_datetime)
    transaction = Transactions(from_who_id=bank_user.id,
                               to_who_id=bankomat,
                               count=int(count) * 2,
                               date_time=current_datetime,
                               hash_code=hashcode)
    transaction.save()


def bankomat_balance(bankomat_id, user_id, count):
    """
    Проверка баланса и снятие денег через банкомат.

    Проверяет достаточно ли средств в банкомате и у пользователя.
    Если достаточно — создаёт транзакцию списания в burnmoney.
    Если нет — возвращает предупреждение.

    Параметры:
        bankomat_id: str/int — идентификатор банкомата
        user_id: int — ID пользователя
        count: str/int — запрашиваемая сумма снятия

    Возвращает:
        str: сообщение о результате операции ('Деньги сняты' или предупреждение)
    """
    summ_bankomat = operations(bankomat_id)
    if int(count) > int(summ_bankomat[0]) + int(summ_bankomat[1]):
        print(int(summ_bankomat[0]) + int(summ_bankomat[1]))
        warning = 'В банкомате недостаточно средств'
        return warning
    summ_user = operations(user_id)
    if int(count) > int(summ_user[0]) + int(summ_user[1]):
        warning = 'У вас недостаточно средств'
        return warning
    else:
        current_datetime = timezone.now()
        burn_money = User.objects.get(username='burnmoney')
        hashcode = hash_code(43, burn_money.id, count, current_datetime)

        transaction = Transactions(from_who_id=43,
                               to_who_id=burn_money.id,
                               count=count,
                               date_time=current_datetime,
                               hash_code=hashcode)
        transaction.save()
        warning = 'Деньги сняты'
        return warning
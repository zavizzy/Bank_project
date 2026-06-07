import time
import threading

from .models import Transactions, Crystalpay
from hashlib import sha256
from django.db.models import Q
from .crystalpay_sdk import *
from django.utils import timezone

crystalpayAPI = CrystalPAY(
    "bankaccountapp",
    "3aef57ce95dab1b0c6dfa2b5231266bd0b1f8536",
    "0be7d36e8e6cd668f777220cb7670ab138b8c08c"
)


def check_state():
    """
    Фоновая проверка статуса платежей Crystal Pay.

    Запускается в отдельном потоке. Каждые 10 секунд проверяет все записи Crystalpay.
    Если платёж оплачен (state == 'payed'), создаёт транзакцию пополнения
    (от отправителя с id=27 к пользователю) и удаляет запись.

    Параметры:
        Нет

    Возвращает:
        None
    """
    while True:
        crystalpay = Crystalpay.objects.all()
        for pays in crystalpay:
            payment_info = crystalpayAPI.Invoice.getinfo(pays.id_payment)
            if payment_info['state'] == 'payed':
                current_datetime = timezone.now()

                hashcode = hash_code(27, pays.user.pk, pays.amount, current_datetime)
                transaction = Transactions(
                    from_who_id=27,
                    to_who_id=pays.user.pk,
                    count=pays.amount,
                    date_time=current_datetime,
                    hash_code=hashcode
                )
                transaction.save()
                pays.delete()
        time.sleep(10)


# Запуск фонового потока для проверки платежей
thread = threading.Thread(target=check_state)
thread.start()


def crystal_payment(user, count):
    """
    Создание платежа через Crystal Pay.

    Параметры:
        user: User — пользователь, инициирующий платёж
        count: int|str — сумма платежа

    Возвращает:
        dict — ответ от Crystal Pay API с информацией о созданном инвойсе
    """
    answer = crystalpayAPI.Invoice.create(int(count), InvoiceType.purchase, 15)
    crystalpay = Crystalpay(
        user=user,
        id_payment=answer['id'],
        amount=answer['amount']
    )
    crystalpay.save()
    return answer


def operations(user_id):
    """
    Расчёт баланса пользователя на основе всех его транзакций.

    Параметры:
        user_id: int — ID пользователя

    Возвращает:
        list[float, float] — список из двух элементов:
            [0] — сумма всех исходящих транзакций (отрицательная)
            [1] — сумма всех входящих транзакций (положительная)
    """
    balance_minus = Transactions.objects.filter(from_who_id=user_id)
    balance_plus = Transactions.objects.filter(to_who_id=user_id)
    summ_minus = 0
    summ_plus = 0
    for item in balance_minus:
        summ_minus -= item.count
    for item in balance_plus:
        summ_plus += item.count
    return [summ_minus, summ_plus]


def hash_code(*args):
    """
    Генерация хеш-кода для транзакции.

    Для регистрации (args[4] == 'REG'): использует 4 аргумента.
    Для обычной транзакции: проверяет целостность цепочки отправителя,
    находит последнюю транзакцию и формирует хеш на её основе.

    Параметры:
        *args: tuple — аргументы для формирования хеша
            Обычный режим: (from_user_id, to_user_id, count, datetime)
            Регистрация: (from_user_id, to_user_id, count, datetime, 'REG')

    Возвращает:
        str|None — хеш-код транзакции или None если проверка целостности не пройдена
    """
    if len(args) == 5 and args[4] == 'REG':
        text = str(args[0]) + str(args[1]) + str(args[2]) + str(args[3])
        print(f'Регистрация пользователя {args[1]}, строка: {text}')
        hash_object = sha256(text.encode('utf-8'))
        hex_digest = hash_object.hexdigest()
        return hex_digest

    # Проверяем целостность цепочки отправителя
    if not check_hash_code(args[0]):
        print('Проверка целостности не пройдена')
        return None

    # Получаем последнюю транзакцию отправителя
    transactions = Transactions.objects.filter(
        Q(from_who_id=args[0]) | Q(to_who_id=args[0])
    ).order_by('date_time')
    last_transaction = transactions.last()

    if last_transaction:
        last_hash = last_transaction.hash_code
        print(f'Последняя транзакция отправителя {args[0]}, хэш: {last_hash}')
    else:
        # У отправителя нет транзакций?!
        # Для обычного перевода так быть не должно, но на всякий случай:
        print(f'ВНИМАНИЕ: У отправителя {args[0]} нет транзакций!')
        return None

    # Формируем строку для новой транзакции
    text = str(args[1]) + str(args[0]) + str(args[2]) + str(last_hash) + str(args[3])
    print(f'Строка для хэша: {text}')

    hash_object = sha256(text.encode('utf-8'))
    hex_digest = hash_object.hexdigest()
    return hex_digest


def check_hash_code(user_id):
    """
    Проверка целостности всей цепочки транзакций пользователя.

    Перебирает все транзакции пользователя и проверяет соответствие хешей.

    Параметры:
        user_id: int — ID пользователя

    Возвращает:
        bool — True если все проверки пройдены, False если есть ошибка
    """
    transactions = (Transactions.objects.filter(
        Q(from_who_id=user_id) | Q(to_who_id=user_id)
    ).order_by('-id'))
    print(f'FBRBRETERTRT -- {transactions}')
    flag = False

    for transaction in transactions:
        print(f'transaction from who id - {transaction.from_who_id}')
        print(f'user_id - {user_id}')

        if transaction.from_who_id != user_id:
            print(f'Первый случай - {transaction.id}')
            transactions_second_user_id = transaction.from_who_id
            print(f'от кого транзакция - {transactions_second_user_id}')
            transactions_second_user = Transactions.objects.filter(
                Q(from_who_id=transactions_second_user_id) | Q(to_who_id=transactions_second_user_id)
            ).order_by('id')

            for i in range(1, len(transactions_second_user)):
                print(f'transactions_second_user id - {transactions_second_user[i].id}')
                if transactions_second_user[i].id == transaction.id:
                    previous_hash = transactions_second_user[i - 1].hash_code
                    print(f'Предыдущий хэш - {previous_hash}')
                    computed_hash = generate_hash_transaction(transaction, previous_hash)

                    if transaction.hash_code == computed_hash:
                        print('Проверка для данной транзакции пройдена')
                        flag = True
                    else:
                        print('В транзакции ошибка')
                        flag = False
                    print(f'\n ------------------- \n')
                    break

        if transaction.count == 0:
            computed_hash = generate_hash_transaction(transaction)
            if transaction.hash_code == computed_hash:
                print(f'id transaction {transaction.id}')
                print('Проверка для данной транзакции пройдена')
                flag = True
            else:
                print('В транзакции ошибка')
                flag = False
            print(f'\n ------------------- \n')
            continue

        else:
            print(f'transaction_id - {transaction.id}')
            if transaction.to_who_id == 27 and transaction.from_who_id == 25:
                count = len(transactions) - 1
            else:
                count = len(transactions)

            for i in range(count):
                if transactions[i].id == transaction.id:
                    print('Второй случай')
                    previous_hash = transactions[i + 1].hash_code
                    computed_hash = generate_hash_transaction(transaction, previous_hash)

                    if transaction.hash_code == computed_hash:
                        print('Проверка для данной транзакции пройдена')
                        flag = True
                    else:
                        print('В транзакции ошибка')
                        flag = False
                    print(f'\n ------------------- \n')

    return flag


def generate_hash_transaction(transaction: Transactions, previous_hash: str = None) -> str:
    """
    Генерация хеша для конкретной транзакции на основе данных и предыдущего хеша.

    Параметры:
        transaction: Transactions — объект транзакции
        previous_hash: str|None — хеш предыдущей транзакции (если есть)

    Возвращает:
        str — вычисленный хеш-код транзакции
    """
    if previous_hash:
        text = (str(transaction.to_who_id) +
                str(transaction.from_who_id) +
                str(transaction.count) +
                str(previous_hash) +
                str(transaction.date_time))
    else:
        text = (str(transaction.to_who_id) +
                str(transaction.from_who_id) +
                str(transaction.count) +
                str(transaction.date_time))

    print(text)
    computed_hash = sha256(text.encode('utf-8')).hexdigest()
    print(f'transaction.hash_code - {transaction.hash_code}')
    print(f'computed_hash - {computed_hash}')
    return computed_hash
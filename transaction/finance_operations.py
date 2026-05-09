from .models import Transactions
from hashlib import sha256
from django.db.models import Q

def operations(user_id):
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
    transactions = Transactions.objects.filter(Q(from_who_id=args[0]) | Q(to_who_id=args[0])).order_by('date_time')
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
    transactions = (Transactions.objects.filter(Q(from_who_id=user_id) | Q(to_who_id=user_id)).
                   order_by('-id'))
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
                Q(from_who_id=transactions_second_user_id) | Q(to_who_id=transactions_second_user_id)).order_by('id')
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


def generate_hash_transaction( transaction: Transactions, previous_hash: str = None) -> str:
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


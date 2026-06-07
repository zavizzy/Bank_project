import requests
import json
import hashlib


class InvoiceType:
    """Типы инвойсов Crystal Pay."""
    topup = "topup"      # Пополнение баланса
    purchase = "purchase"  # Покупка


class PayoffSubtractFrom:
    """Откуда вычитать комиссию при выводе средств."""
    balance = "balance"  # С баланса кассы
    amount = "amount"    # Из суммы вывода


class crystal_utils:
    """
    Дополнительный класс, содержащий вспомогательные функции для работы SDK.
    """

    def concatParams(self, concatList, kwargs):
        """
        Соединяет обязательные параметры с необязательными.

        Параметры:
            concatList: dict — словарь с обязательными параметрами
            kwargs: iterable — итератор из пар (ключ, значение) необязательных параметров

        Возвращает:
            dict — объединённый словарь параметров
        """
        temp = concatList

        for key, param in kwargs:
            temp[key] = param

        return temp

    def requestsApi(self, method, function, params):
        """
        Отправка запроса на API Crystal Pay.

        Параметры:
            method: str — метод API (me, invoice, payoff и т.д.)
            function: str — функция API (info, create, list и т.д.)
            params: str — JSON-строка с параметрами запроса

        Возвращает:
            dict — ответ API без полей error и errors

        Исключения:
            Exception — если API вернул ошибку
        """
        response = json.loads(
            requests.post(
                f"https://api.crystalpay.io/v2/{method}/{function}/",
                data=params,
                headers={'Content-Type': 'application/json'}
            ).text
        )

        if response["error"]:
            raise Exception(response['errors'])

        # Убираем из JSON ответа сообщения об ошибках
        del response["error"]
        del response["errors"]

        return response


class CrystalPAY:
    """
    Главный класс для работы с Crystal Pay API.

    Содержит подклассы для работы с различными методами API:
    - Me: информация о кассе
    - Method: методы оплаты
    - Balance: баланс кассы
    - Invoice: счета на оплату
    - Payoff: вывод средств
    - Ticker: курсы валют
    """

    def __init__(self, auth_login, auth_secret, salt):
        """
        Инициализация SDK Crystal Pay.

        Параметры:
            auth_login: str — логин авторизации
            auth_secret: str — секретный ключ
            salt: str — соль для подписей выводов
        """
        # Создание подклассов
        self.Me = self.Me(auth_login, auth_secret, crystal_utils())
        self.Method = self.Method(auth_login, auth_secret, crystal_utils())
        self.Balance = self.Balance(auth_login, auth_secret, crystal_utils())
        self.Invoice = self.Invoice(auth_login, auth_secret, crystal_utils())
        self.Payoff = self.Payoff(auth_login, auth_secret, salt, crystal_utils())
        self.Ticker = self.Ticker(auth_login, auth_secret, crystal_utils())

    class Me:
        """Класс для работы с информацией о кассе."""

        def __init__(self, auth_login, auth_secret, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__crystal_utils = crystal_utils

        def getinfo(self):
            """
            Получение информации о кассе.

            Возвращает:
                dict — информация о кассе
            """
            response = self.__crystal_utils.requestsApi(
                "me",
                "info",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret
                })
            )
            return response

    class Method:
        """Класс для работы с методами оплаты."""

        def __init__(self, auth_login, auth_secret, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__crystal_utils = crystal_utils

        def getlist(self):
            """
            Получение списка доступных методов оплаты.

            Возвращает:
                dict — список методов оплаты
            """
            response = self.__crystal_utils.requestsApi(
                "method",
                "list",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret
                })
            )
            return response

        def edit(self, method, extra_commission_percent, enabled):
            """
            Изменение настроек метода оплаты.

            Параметры:
                method: str — название метода оплаты
                extra_commission_percent: float — дополнительная комиссия в процентах
                enabled: bool — включён ли метод

            Возвращает:
                dict — результат операции
            """
            response = self.__crystal_utils.requestsApi(
                "method",
                "edit",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "method": method,
                    "extra_commission_percent": extra_commission_percent,
                    "enabled": enabled
                })
            )
            return response

    class Balance:
        """Класс для работы с балансом кассы."""

        def __init__(self, auth_login, auth_secret, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__crystal_utils = crystal_utils

        def getinfo(self, hide_empty=False):
            """
            Получение баланса кассы.

            Параметры:
                hide_empty: bool — скрывать ли нулевые балансы

            Возвращает:
                dict — балансы по валютам
            """
            response = self.__crystal_utils.requestsApi(
                "balance",
                "info",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "hide_empty": hide_empty
                })
            )
            return response["balances"]

    class Invoice:
        """Класс для работы со счетами на оплату."""

        def __init__(self, auth_login, auth_secret, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__crystal_utils = crystal_utils

        def getinfo(self, id):
            """
            Получение информации о счёте.

            Параметры:
                id: str — идентификатор счёта

            Возвращает:
                dict — информация о счёте
            """
            response = self.__crystal_utils.requestsApi(
                "invoice",
                "info",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "id": id
                })
            )
            return response

        def create(self, amount, type_, lifetime, **kwargs):
            """
            Выставление счёта на оплату.

            Параметры:
                amount: float — сумма счёта
                type_: str — тип счёта (InvoiceType.topup или InvoiceType.purchase)
                lifetime: int — время жизни счёта в минутах
                **kwargs: dict — дополнительные параметры (redirect_url, webhook_url и др.)

            Возвращает:
                dict — данные созданного счёта (id, url и т.д.)
            """
            response = self.__crystal_utils.requestsApi(
                "invoice",
                "create",
                json.dumps(
                    self.__crystal_utils.concatParams(
                        {
                            "auth_login": self.__auth_login,
                            "auth_secret": self.__auth_secret,
                            "amount": amount,
                            "type": type_,
                            "lifetime": lifetime
                        },
                        kwargs.items()
                    )
                )
            )
            return response

    class Payoff:
        """Класс для работы с выводами средств."""

        def __init__(self, auth_login, auth_secret, salt, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__salt = salt
            self.__crystal_utils = crystal_utils

        def create(self, amount, method, wallet, subtract_from, **kwargs):
            """
            Создание заявки на вывод средств.

            Параметры:
                amount: float — сумма вывода
                method: str — метод вывода
                wallet: str — кошелёк получателя
                subtract_from: str — откуда вычитать комиссию (PayoffSubtractFrom)
                **kwargs: dict — дополнительные параметры

            Возвращает:
                dict — данные созданной заявки
            """
            signature_string = f"{amount}:{method}:{wallet}:{self.__salt}"
            signature = hashlib.sha1(str.encode(signature_string)).hexdigest()

            response = self.__crystal_utils.requestsApi(
                "payoff",
                "create",
                json.dumps(
                    self.__crystal_utils.concatParams(
                        {
                            "auth_login": self.__auth_login,
                            "auth_secret": self.__auth_secret,
                            "signature": signature,
                            "amount": amount,
                            "method": method,
                            "wallet": wallet,
                            "subtract_from": subtract_from
                        },
                        kwargs.items()
                    )
                )
            )
            return response

        def submit(self, id):
            """
            Подтверждение заявки на вывод средств.

            Параметры:
                id: str — идентификатор заявки

            Возвращает:
                dict — результат подтверждения
            """
            signature_string = f"{id}:{self.__salt}"
            signature = hashlib.sha1(str.encode(signature_string)).hexdigest()

            response = self.__crystal_utils.requestsApi(
                "payoff",
                "submit",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "signature": signature,
                    "id": id,
                })
            )
            return response

        def cancel(self, id):
            """
            Отмена заявки на вывод средств.

            Параметры:
                id: str — идентификатор заявки

            Возвращает:
                dict — результат отмены
            """
            signature_string = f"{id}:{self.__salt}"
            signature = hashlib.sha1(str.encode(signature_string)).hexdigest()

            response = self.__crystal_utils.requestsApi(
                "payoff",
                "cancel",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "signature": signature,
                    "id": id,
                })
            )
            return response

        def getinfo(self, id):
            """
            Получение информации о заявке на вывод средств.

            Параметры:
                id: str — идентификатор заявки

            Возвращает:
                dict — информация о заявке
            """
            response = self.__crystal_utils.requestsApi(
                "payoff",
                "info",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "id": id,
                })
            )
            return response

    class Ticker:
        """Класс для работы с курсами валют."""

        def __init__(self, auth_login, auth_secret, crystal_utils):
            self.__auth_login = auth_login
            self.__auth_secret = auth_secret
            self.__crystal_utils = crystal_utils

        def getlist(self):
            """
            Получение списка всех доступных курсов валют.

            Возвращает:
                dict — список курсов валют
            """
            response = self.__crystal_utils.requestsApi(
                "ticker",
                "list",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                })
            )
            return response["tickers"]

        def get(self, tickers):
            """
            Получение курса валют по отношению к рублю.

            Параметры:
                tickers: list — список кодов валют (например, ['BTC', 'ETH'])

            Возвращает:
                dict — курсы запрошенных валют
            """
            response = self.__crystal_utils.requestsApi(
                "ticker",
                "get",
                json.dumps({
                    "auth_login": self.__auth_login,
                    "auth_secret": self.__auth_secret,
                    "tickers": tickers
                })
            )
            return response
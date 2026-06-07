from .models import UserData
import pycountry


class GetUserDataMiddleware:
    """
    Middleware для сохранения данных пользователя (IP и страна) при каждом запросе.

    Перехватывает каждый запрос, определяет IP-адрес, пытается определить страну
    по IP и сохраняет запись в UserData. Если пользователь авторизован,
    привязывает запись к нему.
    """

    def __init__(self, get_response):
        """
        Инициализация middleware.

        Параметры:
            get_response: callable — следующая middleware или view
        """
        self.get_response = get_response

    @staticmethod
    def get_ip(request):
        """
        Получение реального IP-адреса клиента.

        Учитывает заголовок HTTP_X_FORWARDED_FOR (прокси/CDN).
        Если его нет, берёт REMOTE_ADDR.

        Параметры:
            request: HttpRequest — объект HTTP-запроса

        Возвращает:
            str: IP-адрес клиента
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def __call__(self, request):
        """
        Обработка запроса.

        До вызова view:
        1. Получает IP клиента
        2. Пытается определить страну по IP (в текущей реализации всегда будет USA,
           так как pycountry.get(alpha_2=ip) некорректно — ip это строка вида '127.0.0.1',
           а не двухбуквенный код страны)
        3. Сохраняет запись в UserData (с пользователем, если авторизован, или без)

        После вызова view возвращает response.

        Параметры:
            request: HttpRequest — объект HTTP-запроса

        Возвращает:
            HttpResponse — ответ от view
        """
        # До выполнения вьюшки
        ip = self.get_ip(request)
        # ВНИМАНИЕ: pycountry.countries.get(alpha_2=ip) работает только если ip
        # является двухбуквенным кодом страны (например, 'US', 'RU').
        # Для IP-адресов это всегда будет возвращать None, поэтому подставляется 'USA'
        country_name = pycountry.countries.get(alpha_2=ip) or 'USA'
        # country_name = country.name

        if request.user:
            user = request.user
            userdata = UserData(ip_user=ip, user=user, country=country_name)
            userdata.save()
        else:
            userdata = UserData(ip_user=ip, country=country_name)
            userdata.save()

        response = self.get_response(request)

        return response
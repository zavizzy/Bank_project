from .models import UserData
import pycountry

class GetUserDataMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    @staticmethod
    def get_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def __call__(self, request):
        # До выполнения вьюшки
        ip = self.get_ip(request)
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
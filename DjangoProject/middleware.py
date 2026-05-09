from django.core.exceptions import PermissionDenied
import pycountry


class AuthCountryUserMiddleware:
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
        country = pycountry.countries.get(alpha_2=ip)
        if country.name != 'Russia':
            raise PermissionDenied

        response = self.get_response(request)

        # После выполнения вьюшки

        return response

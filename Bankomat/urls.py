from django.urls import path
from .views import add_money, withdraw_money

urlpatterns = [
    path('', add_money, name='index'),
    path('withdraw/', withdraw_money, name='withdraw')
]
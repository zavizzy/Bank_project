from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import main_page
from bank_profile.views import register, login_user
from Credit.views import get_credit, loan_repayment
from Bankomat.views import add_money, withdraw_money
from transaction.views import transaction

urlpatterns = [
    path('', main_page, name='home'),
    path('register/', register, name='register'),
    path('login/', login_user, name='login_user'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),
    path('credit/', get_credit, name='get_credit'),
    path('loan_repayment/', loan_repayment, name='loan_repayment'),
    path('add_money/', add_money, name='add_money'),
    path('withdraw/', withdraw_money, name='withdraw_money'),
    path('transaction/', transaction, name='transaction'),
]
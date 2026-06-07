from django.urls import path
from .views import get_credit, loan_repayment

urlpatterns = [
    path('', get_credit, name='get_credit'),        # Изменил name='index' на 'get_credit'
    path('repayments/', loan_repayment, name='loan_repayment')  # Изменил 'repayment' на 'loan_repayment'
]
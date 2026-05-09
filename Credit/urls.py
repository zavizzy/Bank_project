from django.urls import path
from .views import get_credit, loan_repayment

urlpatterns = [
    path('', get_credit, name='index'),
    path('repayments', loan_repayment, name='repayment')
]
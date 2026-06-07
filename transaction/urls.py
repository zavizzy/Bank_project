from django.urls import path
from .views import test, transaction, test_crystal_payment

urlpatterns = [
    path('', transaction),
    path('crystalpay/', test_crystal_payment)
]
from django.urls import path
from .views import test, transaction

urlpatterns = [
    path('', transaction)
]
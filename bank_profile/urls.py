from django.urls import path
from .views import register, login, login_user

urlpatterns = [
    path('register/', register),
    path('login/', login_user, name='login_user')
]
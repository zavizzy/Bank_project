from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class UserData(models.Model):
    ip_user = models.CharField(verbose_name='IP адрес')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    country = models.CharField(verbose_name='Страна пользователя')
    datetime = models.DateTimeField(auto_now_add=True)


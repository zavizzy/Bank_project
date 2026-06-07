from django.db.models.signals import post_save
from django.contrib.auth import get_user_model
from django.dispatch import receiver
from django.utils import timezone
from hashlib import sha256
from .models import Transactions

User = get_user_model()


@receiver(post_save, sender=User)
def create_bank_transaction(sender, instance, created, **kwargs):
    """
    Автоматическое создание нулевой транзакции от банка при регистрации нового пользователя.

    Срабатывает после сохранения модели User.
    Находит пользователя BANK1 и создаёт транзакцию с нулевой суммой,
    которая служит маркером создания аккаунта в системе.

    Параметры сигнала:
        sender: Model — модель User
        instance: User — созданный/обновлённый объект пользователя
        created: bool — True если объект только что создан, False если обновлён
        **kwargs: dict — дополнительные аргументы сигнала

    Возвращает:
        None
    """
    # Только при создании нового пользователя, не при обновлении
    if not created:
        return

    print(f"🔔 Сигнал: создаём нулевую транзакцию для {instance.username} (id={instance.id})")

    # Находим банк (пользователь с username='BANK1')
    try:
        bank_user = User.objects.get(username='BANK1')
    except User.DoesNotExist:
        # Если банка ещё нет — создаём позже или пропускаем
        print(f"⚠️ ВНИМАНИЕ: Пользователь BANK1 не найден! Нулевая транзакция для {instance.username} не создана.")
        return

    current_datetime = timezone.now()

    # Формируем строку для хэша
    # Для нулевой транзакции: from_who=банк, to_who=новый пользователь, count=0
    text = f"{instance.id}{bank_user.id}0{current_datetime}"
    hash_value = sha256(text.encode('utf-8')).hexdigest()

    # Создаём транзакцию от банка к новому пользователю
    transaction = Transactions(
        from_who=bank_user,      # или from_who_id=bank_user.id
        to_who=instance,         # или to_who_id=instance.id
        count=0,
        date_time=current_datetime,
        hash_code=hash_value
    )
    transaction.save()

    print(f"✅ Создана нулевая транзакция для {instance.username} (сумма: 0)")

    # Специальный случай: если создаётся сам BANK1
    if instance.username == 'BANK1':
        print(f"🏦 Создан пользователь BANK1 (банк)")
        # Если нужно создать какую-то специальную транзакцию для банка — добавьте здесь
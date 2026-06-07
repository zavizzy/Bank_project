from decimal import Decimal


def calculate_interest(balance, rate_percent, days):
    """
    Расчёт простых процентов по кредиту.

    Формула: (balance * rate / 100 * days) / 365

    Параметры:
        balance: Decimal|str|int|float — текущая сумма долга или вклада
        rate_percent: Decimal|str|int|float — годовая процентная ставка (в процентах, не в долях)
        days: int — количество дней, за которые начисляются проценты

    Возвращает:
        Decimal — сумма начисленных процентов, округлённая до 2 знаков.
                 Возвращает Decimal('0.00'), если balance <= 0 или days <= 0.

    Пример:
        >>> calculate_interest(10000, 10, 30)
        Decimal('82.19')
        # 10000 * 0.10 * 30 / 365 = 82.1917... → 82.19
    """
    if balance <= 0 or days <= 0:
        return Decimal('0.00')

    balance_decimal = Decimal(str(balance))
    rate_decimal = Decimal(str(rate_percent)) / Decimal('100')
    interest = balance_decimal * rate_decimal * Decimal(days) / Decimal('365')

    return interest.quantize(Decimal('0.01'))
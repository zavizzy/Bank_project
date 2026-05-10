from decimal import Decimal

def calculate_interest(balance, rate_percent, days):
    if balance <= 0 or days <= 0:
        return Decimal('0.00')
    balance_decimal = Decimal(str(balance))
    rate_decimal = Decimal(str(rate_percent)) / Decimal('100')
    interest = balance_decimal * rate_decimal * Decimal(days) / Decimal('365')
    return interest.quantize(Decimal('0.01'))
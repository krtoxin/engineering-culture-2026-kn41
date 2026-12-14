"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Тести в
`tests/legacy/` фіксують його поведінку, і після рефакторингу на ЛР3 вони
лишились зеленими без жодної правки.
"""

# Знижка за кількість: від BULK_MIN_QUANTITY штук в одному рядку.
BULK_MIN_QUANTITY = 10
BULK_DISCOUNT = 0.05

# Пороги суми, від яких діє знижка за типом клієнта.
LARGE_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500

# Тип клієнта: (знижка понад 1000, знижка понад 500).
CUSTOMER_DISCOUNTS = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_REDUCTION = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
INTERNATIONAL_DELIVERY_REDUCED = 100


def _subtotal(items):
    """Сума рядків з додатною ціною і кількістю, зі знижкою за кількість."""
    total = 0
    for item in items:
        if item["quantity"] <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_MIN_QUANTITY:
            line = line - line * BULK_DISCOUNT
        total = total + line
    return total


def _customer_discount_rate(total, customer_type):
    if customer_type not in CUSTOMER_DISCOUNTS:
        return 0
    large_rate, medium_rate = CUSTOMER_DISCOUNTS[customer_type]
    if total > LARGE_ORDER_THRESHOLD:
        return large_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return medium_rate
    return 0


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_REDUCTION
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    above_threshold = total > FREE_DELIVERY_THRESHOLD
    if region == "national":
        return 0 if above_threshold else NATIONAL_DELIVERY
    return INTERNATIONAL_DELIVERY_REDUCED if above_threshold else INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _subtotal(items)
    rate = _customer_discount_rate(total, customer_type)
    if rate:
        total = total - total * rate
    total = _apply_promo(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)

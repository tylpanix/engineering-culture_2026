"""Розрахунок вартості замовлення.

Модуль зберігає публічний інтерфейс і правила розрахунку, а реалізацію
розділено на незалежні етапи: позиції, знижки, промокод і доставка.
"""

MINIMUM_QUANTITY = 0
MINIMUM_UNIT_PRICE = 0
MINIMUM_ORDER_TOTAL = 0
BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500
CUSTOMER_DISCOUNTS = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_PROMO_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_PROMO_THRESHOLD = 300
SPRING_PROMO_AMOUNT = 50

LOCAL_REGION = "local"
NATIONAL_REGION = "national"
FREE_DELIVERY_THRESHOLD = 800
LOCAL_DELIVERY_FEE = 0
NATIONAL_DELIVERY_FEE = 60
NATIONAL_FREE_DELIVERY_FEE = 0
INTERNATIONAL_DELIVERY_FEE = 150
INTERNATIONAL_REDUCED_DELIVERY_FEE = 100
MONEY_DECIMAL_PLACES = 2


def _calculate_subtotal(items):
    subtotal = 0
    for item in items:
        quantity = item["quantity"]
        if not quantity > MINIMUM_QUANTITY:
            continue

        unit_price = item["price"]
        if not unit_price > MINIMUM_UNIT_PRICE:
            continue

        line_total = unit_price * quantity
        if quantity >= BULK_QUANTITY_THRESHOLD:
            line_total -= line_total * BULK_DISCOUNT_RATE
        subtotal += line_total
    return subtotal


def _apply_customer_discount(total, customer_type):
    discount_rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if discount_rates is None:
        return total

    high_order_rate, medium_order_rate = discount_rates
    if total > HIGH_ORDER_THRESHOLD:
        return total - total * high_order_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium_order_rate
    return total


def _apply_promo_discount(total, promo_code):
    if promo_code == WELCOME_PROMO_CODE:
        return total - total * WELCOME_PROMO_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_PROMO_THRESHOLD:
        return total - SPRING_PROMO_AMOUNT
    return total


def _delivery_fee(total, region):
    if region == LOCAL_REGION:
        return LOCAL_DELIVERY_FEE

    if region == NATIONAL_REGION:
        if total > FREE_DELIVERY_THRESHOLD:
            return NATIONAL_FREE_DELIVERY_FEE
        return NATIONAL_DELIVERY_FEE

    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_REDUCED_DELIVERY_FEE
    return INTERNATIONAL_DELIVERY_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_discount(total, promo_code)
    total += _delivery_fee(total, region)
    if total < MINIMUM_ORDER_TOTAL:
        total = MINIMUM_ORDER_TOTAL
    return round(total, MONEY_DECIMAL_PLACES)

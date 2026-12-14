"""Межові випадки `calculate_order_total`.

Тести курсу в `test_pricing.py` покривають тільки звичайні замовлення. Тут
пороги знижок, промокоди, доставка і дивні позиції. Кожен тест перевіряє
одну поведінку, числа підібрані так, щоб відповідь рахувалась у голові.
"""

from legacy.pricing import calculate_order_total


def one_line(price, quantity=1):
    return [{"price": price, "quantity": quantity}]


# Позиції


def test_empty_order_with_local_delivery_costs_nothing():
    assert calculate_order_total([], "regular", None, "local") == 0


def test_empty_order_still_pays_international_delivery():
    assert calculate_order_total([], "regular", None, "international") == 150


def test_line_with_zero_quantity_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 30, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 30


def test_line_with_negative_quantity_is_ignored():
    items = [{"price": 100, "quantity": -2}, {"price": 30, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 30


def test_line_with_negative_price_is_ignored():
    items = [{"price": -100, "quantity": 1}, {"price": 30, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 30


def test_single_item_costs_its_price():
    assert calculate_order_total(one_line(70), "regular", None, "local") == 70


def test_total_is_rounded_to_cents():
    assert calculate_order_total(one_line(0.1, 3), "regular", None, "local") == 0.3


# Знижка за кількістю


def test_nine_items_do_not_get_the_bulk_discount():
    assert calculate_order_total(one_line(10, 9), "regular", None, "local") == 90


def test_ten_items_get_five_percent_off():
    assert calculate_order_total(one_line(10, 10), "regular", None, "local") == 95


def test_bulk_discount_counts_items_per_line_not_per_order():
    items = [{"price": 10, "quantity": 5}, {"price": 10, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 100


# Знижка за типом клієнта


def test_regular_customer_at_exactly_500_gets_no_discount():
    assert calculate_order_total(one_line(500), "regular", None, "local") == 500


def test_regular_customer_above_500_gets_five_percent():
    assert calculate_order_total(one_line(600), "regular", None, "local") == 570


def test_regular_customer_at_exactly_1000_still_gets_five_percent():
    assert calculate_order_total(one_line(1000), "regular", None, "local") == 950


def test_regular_customer_above_1000_gets_ten_percent():
    assert calculate_order_total(one_line(2000), "regular", None, "local") == 1800


def test_vip_at_exactly_500_gets_no_discount():
    assert calculate_order_total(one_line(500), "vip", None, "local") == 500


def test_vip_above_500_gets_ten_percent():
    assert calculate_order_total(one_line(600), "vip", None, "local") == 540


def test_vip_at_exactly_1000_still_gets_ten_percent():
    assert calculate_order_total(one_line(1000), "vip", None, "local") == 900


def test_staff_at_exactly_500_gets_no_discount():
    assert calculate_order_total(one_line(500), "staff", None, "local") == 500


def test_staff_above_500_gets_fifteen_percent():
    assert calculate_order_total(one_line(600), "staff", None, "local") == 510


def test_staff_at_exactly_1000_still_gets_fifteen_percent():
    assert calculate_order_total(one_line(1000), "staff", None, "local") == 850


def test_staff_above_1000_gets_twenty_percent():
    assert calculate_order_total(one_line(2000), "staff", None, "local") == 1600


def test_unknown_customer_type_gets_no_discount():
    assert calculate_order_total(one_line(2000), "guest", None, "local") == 2000


# Промокоди


def test_welcome_takes_five_percent_off():
    assert calculate_order_total(one_line(200), "regular", "WELCOME", "local") == 190


def test_welcome_applies_after_customer_discount():
    assert calculate_order_total(one_line(2000), "vip", "WELCOME", "local") == 1615


def test_spring_takes_fifty_off_above_300():
    assert calculate_order_total(one_line(400), "regular", "SPRING", "local") == 350


def test_spring_does_not_work_at_exactly_300():
    assert calculate_order_total(one_line(300), "regular", "SPRING", "local") == 300


def test_unknown_promo_code_changes_nothing():
    assert calculate_order_total(one_line(200), "regular", "SUMMER", "local") == 200


# Доставка


def test_national_delivery_costs_60_at_exactly_800():
    assert calculate_order_total(one_line(800), "guest", None, "national") == 860


def test_national_delivery_is_free_above_800():
    assert calculate_order_total(one_line(900), "guest", None, "national") == 900


def test_delivery_threshold_uses_total_after_discount():
    assert calculate_order_total(one_line(820), "regular", None, "national") == 839


def test_international_delivery_costs_150_at_exactly_800():
    assert calculate_order_total(one_line(800), "guest", None, "international") == 950


def test_international_delivery_drops_to_100_above_800():
    assert calculate_order_total(one_line(900), "guest", None, "international") == 1000

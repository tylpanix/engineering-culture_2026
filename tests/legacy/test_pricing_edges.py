from legacy.pricing import calculate_order_total


def test_empty_order_has_no_local_total():
    assert calculate_order_total([], "regular", None, "local") == 1


def test_zero_quantity_does_not_add_to_total():
    items = [{"price": 100, "quantity": 0}]

    assert calculate_order_total(items, "regular", None, "local") == 0


def test_negative_price_is_ignored():
    items = [{"price": -100, "quantity": 2}]

    assert calculate_order_total(items, "regular", None, "local") == 0


def test_single_unit_is_charged_without_bulk_discount():
    items = [{"price": 25, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 25


def test_nine_items_do_not_get_the_bulk_discount():
    items = [{"price": 10, "quantity": 9}]

    assert calculate_order_total(items, "regular", None, "local") == 90


def test_ten_items_get_the_bulk_discount():
    items = [{"price": 10, "quantity": 10}]

    assert calculate_order_total(items, "regular", None, "local") == 95


def test_regular_discount_does_not_apply_at_five_hundred():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 500


def test_regular_medium_discount_applies_above_five_hundred():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 475.95


def test_regular_medium_discount_applies_at_one_thousand():
    items = [{"price": 1000, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 950


def test_regular_high_discount_applies_above_one_thousand():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 900.9


def test_vip_medium_discount_applies_above_five_hundred():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 450.9


def test_vip_high_discount_applies_above_one_thousand():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 850.85


def test_staff_medium_discount_applies_above_five_hundred():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 425.85


def test_staff_high_discount_applies_above_one_thousand():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 800.8


def test_unknown_customer_type_gets_no_discount():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 600


def test_welcome_promo_applies_five_percent_discount():
    items = [{"price": 100, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 95


def test_spring_promo_does_not_apply_at_three_hundred():
    items = [{"price": 300, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 300


def test_spring_promo_subtracts_fifty_above_three_hundred():
    items = [{"price": 301, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 251


def test_unknown_promo_does_not_change_total():
    items = [{"price": 400, "quantity": 1}]

    assert calculate_order_total(items, "regular", "OTHER", "local") == 400


def test_national_delivery_is_charged_at_eight_hundred():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 860


def test_national_delivery_is_free_above_eight_hundred():
    items = [{"price": 801, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 801


def test_international_delivery_fee_at_eight_hundred():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "international") == 950


def test_international_delivery_fee_is_reduced_above_eight_hundred():
    items = [{"price": 801, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "international") == 901

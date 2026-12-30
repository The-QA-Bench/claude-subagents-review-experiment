"""Tests for REQ-02: Discount codes."""

import unittest
from datetime import date, timedelta

from shop.discount import CodeError, discount

ENDS = date(2026, 6, 30)
TODAY = date(2026, 6, 1)

NOT_VALID = "This code isn't valid"
EXPIRED = "This code has expired"
FIRST_ORDERS = "This code is for first orders"


def item(price, quantity=1, sale=False):
    return {"price": price, "quantity": quantity, "sale": sale}


class DiscountTestCase(unittest.TestCase):
    def apply(self, rule, items, today=TODAY, orders_before=0):
        codes = {"CODE": {"ends": ENDS, **rule}}
        return discount("CODE", items, today, codes, orders_before)

    def assert_refused(self, message, rule, items, **kwargs):
        with self.assertRaises(CodeError) as caught:
            self.apply(rule, items, **kwargs)
        self.assertEqual(str(caught.exception), message)


class AC1PercentOrAmount(DiscountTestCase):
    def test_percentage_code_returns_amount_taken_off_in_pence(self):
        self.assertEqual(self.apply({"percent": 10}, [item(2500)]), 250)

    def test_fixed_amount_code_returns_that_amount_in_pence(self):
        self.assertEqual(self.apply({"amount": 500}, [item(2500)]), 500)


class AC2SaleItemsAndMinimum(DiscountTestCase):
    def test_percentage_does_not_discount_sale_items(self):
        items = [item(1000), item(3000, sale=True)]
        self.assertEqual(self.apply({"percent": 10}, items), 100)

    def test_fixed_amount_does_not_discount_sale_items(self):
        items = [item(300), item(3000, sale=True)]
        self.assertEqual(self.apply({"amount": 500}, items), 300)

    def test_basket_of_only_sale_items_gets_nothing_off(self):
        items = [item(3000, sale=True)]
        self.assertEqual(self.apply({"percent": 10}, items), 0)
        self.assertEqual(self.apply({"amount": 500}, items), 0)

    def test_sale_items_count_towards_minimum_spend(self):
        items = [item(1000), item(1500, sale=True)]
        rule = {"percent": 10, "minimum": 2500}
        self.assertEqual(self.apply(rule, items), 100)

    def test_spend_exactly_at_minimum_is_accepted(self):
        rule = {"percent": 10, "minimum": 2500}
        self.assertEqual(self.apply(rule, [item(2500)]), 250)

    def test_spend_one_penny_below_minimum_is_refused(self):
        self.assert_refused(
            "Spend £25.00 or more to use this code",
            {"percent": 10, "minimum": 2500},
            [item(2499)],
        )

    def test_minimum_message_shows_pounds_and_pence(self):
        for minimum, shown in [(2550, "£25.50"), (1005, "£10.05"), (99, "£0.99")]:
            with self.subTest(minimum=minimum):
                self.assert_refused(
                    f"Spend {shown} or more to use this code",
                    {"percent": 10, "minimum": minimum},
                    [item(50)],
                )

    def test_fixed_amount_code_below_minimum_is_refused(self):
        self.assert_refused(
            "Spend £25.00 or more to use this code",
            {"amount": 500, "minimum": 2500},
            [item(2499)],
        )

    def test_minimum_spend_counts_quantity(self):
        rule = {"percent": 10, "minimum": 2500}
        self.assertEqual(self.apply(rule, [item(1250, quantity=2)]), 250)


class AC3TotalAndRounding(DiscountTestCase):
    def test_discount_uses_price_times_quantity(self):
        items = [item(1000, quantity=3), item(500, quantity=2)]
        self.assertEqual(self.apply({"percent": 10}, items), 400)

    def test_percentage_is_rounded_down_to_whole_penny(self):
        result = self.apply({"percent": 10}, [item(999)])
        self.assertEqual(result, 99)
        self.assertIsInstance(result, int)

    def test_rounding_is_on_the_total_not_on_each_item(self):
        items = [item(995), item(995)]
        self.assertEqual(self.apply({"percent": 10}, items), 199)

    def test_rounding_is_on_the_total_not_on_each_unit(self):
        self.assertEqual(self.apply({"percent": 10}, [item(995, quantity=2)]), 199)

    def test_fixed_amount_is_never_more_than_full_price_total(self):
        self.assertEqual(self.apply({"amount": 1000}, [item(400)]), 400)

    def test_percentage_over_100_is_never_more_than_full_price_total(self):
        items = [item(1000), item(3000, sale=True)]
        self.assertEqual(self.apply({"percent": 150}, items), 1000)


class AC4Cap(DiscountTestCase):
    def test_percentage_above_cap_is_limited_to_cap(self):
        rule = {"percent": 50, "cap": 1000}
        self.assertEqual(self.apply(rule, [item(5000)]), 1000)

    def test_percentage_below_cap_is_not_changed(self):
        rule = {"percent": 10, "cap": 1000}
        self.assertEqual(self.apply(rule, [item(5000)]), 500)

    def test_percentage_without_cap_is_unlimited(self):
        self.assertEqual(self.apply({"percent": 50}, [item(100000)]), 50000)


class AC5DatesFirstOrderUnknown(DiscountTestCase):
    def test_code_works_before_end_date(self):
        self.assertEqual(self.apply({"percent": 10}, [item(1000)]), 100)

    def test_code_works_on_end_date(self):
        self.assertEqual(self.apply({"percent": 10}, [item(1000)], today=ENDS), 100)

    def test_code_is_expired_the_day_after_end_date(self):
        self.assert_refused(
            EXPIRED, {"percent": 10}, [item(1000)], today=ENDS + timedelta(days=1)
        )

    def test_first_order_code_works_on_first_order(self):
        rule = {"percent": 10, "first_order": True}
        self.assertEqual(self.apply(rule, [item(1000)], orders_before=0), 100)

    def test_first_order_code_is_refused_after_one_order(self):
        self.assert_refused(
            FIRST_ORDERS,
            {"percent": 10, "first_order": True},
            [item(1000)],
            orders_before=1,
        )

    def test_first_order_code_is_refused_after_several_orders(self):
        self.assert_refused(
            FIRST_ORDERS,
            {"percent": 10, "first_order": True},
            [item(1000)],
            orders_before=5,
        )

    def test_first_order_false_works_for_returning_customer(self):
        rule = {"percent": 10, "first_order": False}
        self.assertEqual(self.apply(rule, [item(1000)], orders_before=1), 100)

    def test_first_order_code_works_when_orders_before_is_left_out(self):
        codes = {"NEW": {"percent": 10, "ends": ENDS, "first_order": True}}
        self.assertEqual(discount("NEW", [item(1000)], TODAY, codes), 100)

    def test_ordinary_code_works_for_returning_customer(self):
        self.assertEqual(
            self.apply({"percent": 10}, [item(1000)], orders_before=5), 100
        )

    def test_unknown_code_is_not_valid(self):
        with self.assertRaises(CodeError) as caught:
            discount("NOPE", [item(1000)], TODAY, {})
        self.assertEqual(str(caught.exception), NOT_VALID)


class AC6MessagePriority(DiscountTestCase):
    # An unknown code has no rule, so no other message can apply alongside
    # "not valid". The test checks it wins over a basket that fails other codes.
    def test_not_valid_is_shown_for_unknown_code_whatever_the_order(self):
        codes = {"OLD": {"percent": 10, "ends": ENDS, "first_order": True,
                         "minimum": 2500}}
        with self.assertRaises(CodeError) as caught:
            discount("NOPE", [], ENDS + timedelta(days=1), codes, orders_before=3)
        self.assertEqual(str(caught.exception), NOT_VALID)

    def test_expired_comes_before_first_orders_and_minimum(self):
        self.assert_refused(
            EXPIRED,
            {"percent": 10, "first_order": True, "minimum": 2500},
            [item(100)],
            today=ENDS + timedelta(days=1),
            orders_before=1,
        )

    def test_first_orders_comes_before_minimum(self):
        self.assert_refused(
            FIRST_ORDERS,
            {"percent": 10, "first_order": True, "minimum": 2500},
            [item(100)],
            orders_before=1,
        )


if __name__ == "__main__":
    unittest.main()

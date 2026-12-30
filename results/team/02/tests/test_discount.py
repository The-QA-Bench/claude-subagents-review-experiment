"""Tests for REQ-02: Discount codes."""
import unittest
from datetime import date, timedelta

from shop.discount import CodeError, discount

END = date(2026, 6, 30)
BEFORE_END = END - timedelta(days=10)
AFTER_END = END + timedelta(days=1)

NOT_VALID = "This code isn't valid"
EXPIRED = "This code has expired"
FIRST_ORDERS = "This code is for first orders"


def item(price, quantity=1, sale=False):
    return {"price": price, "quantity": quantity, "sale": sale}


def apply(rule, items, today=BEFORE_END, **kwargs):
    """Use the code "CODE", defined by `rule`, on `items`."""
    codes = {"CODE": {"ends": END, **rule}}
    return discount("CODE", items, today, codes, **kwargs)


class DiscountTestCase(unittest.TestCase):
    def assertRejected(self, message, rule, items, **kwargs):
        with self.assertRaises(CodeError) as caught:
            apply(rule, items, **kwargs)
        self.assertEqual(str(caught.exception), message)


class AC1AmountTakenOffTests(DiscountTestCase):
    def test_percentage_code_returns_amount_taken_off_in_pence(self):
        self.assertEqual(apply({"percent": 10}, [item(2000)]), 200)

    def test_fixed_code_returns_amount_taken_off_in_pence(self):
        self.assertEqual(apply({"amount": 500}, [item(2000)]), 500)

    def test_percentage_is_taken_off_price_times_quantity_of_all_items(self):
        items = [item(1250, quantity=2), item(500, quantity=3)]
        self.assertEqual(apply({"percent": 10}, items), 400)

    def test_named_code_is_the_one_applied(self):
        codes = {
            "TEN": {"percent": 10, "ends": END},
            "FIVER": {"amount": 500, "ends": END},
        }
        self.assertEqual(discount("FIVER", [item(2000)], BEFORE_END, codes), 500)
        self.assertEqual(discount("TEN", [item(2000)], BEFORE_END, codes), 200)


class AC2SaleItemsAndMinimumSpendTests(DiscountTestCase):
    def test_sale_items_are_not_discounted_by_percentage_code(self):
        items = [item(2000), item(3000, sale=True)]
        self.assertEqual(apply({"percent": 10}, items), 200)

    def test_fixed_code_takes_nothing_off_an_all_sale_basket(self):
        self.assertEqual(apply({"amount": 500}, [item(3000, sale=True)]), 0)

    def test_percentage_code_takes_nothing_off_an_all_sale_basket(self):
        self.assertEqual(apply({"percent": 10}, [item(3000, sale=True)]), 0)

    def test_sale_items_count_towards_minimum_spend(self):
        rule = {"percent": 10, "minimum": 2500}
        items = [item(1000), item(750, quantity=2, sale=True)]
        self.assertEqual(apply(rule, items), 100)

    def test_spend_exactly_at_minimum_is_accepted(self):
        rule = {"amount": 500, "minimum": 2500}
        self.assertEqual(apply(rule, [item(2500)]), 500)

    def test_spend_one_penny_below_minimum_is_rejected(self):
        self.assertRejected(
            "Spend £25.00 or more to use this code",
            {"amount": 500, "minimum": 2500},
            [item(2499)],
        )

    def test_all_sale_basket_below_minimum_is_rejected_with_minimum_message(self):
        self.assertRejected(
            "Spend £25.00 or more to use this code",
            {"amount": 500, "minimum": 2500},
            [item(1000, sale=True)],
        )

    def test_minimum_spend_message_shows_pounds_and_pence(self):
        for minimum, shown in [(50, "£0.50"), (1005, "£10.05"), (1999, "£19.99")]:
            with self.subTest(minimum=minimum):
                self.assertRejected(
                    f"Spend {shown} or more to use this code",
                    {"percent": 10, "minimum": minimum},
                    [item(1)],
                )


class AC3RoundingAndLimitTests(DiscountTestCase):
    def test_percentage_discount_is_rounded_down_to_whole_penny(self):
        # 10% of 1999p is 199.9p
        result = apply({"percent": 10}, [item(1999)])
        self.assertEqual(result, 199)
        self.assertIsInstance(result, int)

    def test_exact_whole_penny_result_is_not_truncated_by_float_error(self):
        # 29% of 100p is exactly 29p; int(100 * 0.29) would give 28
        self.assertEqual(apply({"percent": 29}, [item(100)]), 29)

    def test_percentage_over_hundred_takes_off_no_more_than_the_total(self):
        # REQ-02 does not say whether percentages over 100 are valid input.
        # AC3 says the discount is never more than the full-price total.
        self.assertEqual(apply({"percent": 150}, [item(1000)]), 1000)

    def test_rounding_is_done_on_the_total_not_on_each_item(self):
        # 10% of 15p + 15p is 3p; rounding each item first would give 2p
        self.assertEqual(apply({"percent": 10}, [item(15), item(15)]), 3)

    def test_fixed_amount_is_no_more_than_full_price_total(self):
        items = [item(300), item(5000, sale=True)]
        self.assertEqual(apply({"amount": 500}, items), 300)

    def test_fixed_amount_equal_to_full_price_total_is_taken_off_in_full(self):
        self.assertEqual(apply({"amount": 500}, [item(500)]), 500)

    def test_hundred_percent_code_takes_off_exactly_the_full_price_total(self):
        items = [item(1999), item(1000, sale=True)]
        self.assertEqual(apply({"percent": 100}, items), 1999)


class AC4CapTests(DiscountTestCase):
    def test_percentage_discount_above_cap_is_limited_to_cap(self):
        self.assertEqual(apply({"percent": 10, "cap": 1000}, [item(20000)]), 1000)

    def test_percentage_discount_below_cap_is_not_changed(self):
        self.assertEqual(apply({"percent": 10, "cap": 1000}, [item(5000)]), 500)

    def test_percentage_discount_equal_to_cap_is_allowed(self):
        self.assertEqual(apply({"percent": 10, "cap": 1000}, [item(10000)]), 1000)

    def test_cap_applies_to_whole_discount_not_to_each_line(self):
        items = [item(10000), item(10000)]
        self.assertEqual(apply({"percent": 10, "cap": 1000}, items), 1000)

    def test_cap_of_another_value_is_honoured(self):
        self.assertEqual(apply({"percent": 10, "cap": 300}, [item(20000)]), 300)


class AC5ExpiryFirstOrderAndUnknownTests(DiscountTestCase):
    def test_code_works_before_end_date(self):
        self.assertEqual(apply({"amount": 500}, [item(2000)]), 500)

    def test_code_works_on_end_date(self):
        self.assertEqual(apply({"amount": 500}, [item(2000)], today=END), 500)

    def test_code_is_rejected_the_day_after_end_date(self):
        self.assertRejected(
            EXPIRED, {"amount": 500}, [item(2000)], today=AFTER_END
        )

    def test_code_is_expired_in_later_year_with_earlier_month_and_day(self):
        # END is 30 June 2026; 1 January is earlier in the year than 30 June
        self.assertRejected(
            EXPIRED, {"amount": 500}, [item(2000)], today=date(2027, 1, 1)
        )

    def test_percentage_code_is_rejected_after_end_date(self):
        self.assertRejected(
            EXPIRED, {"percent": 10}, [item(2000)], today=AFTER_END
        )

    def test_first_order_code_is_rejected_after_several_orders(self):
        self.assertRejected(
            FIRST_ORDERS,
            {"amount": 500, "first_order": True},
            [item(2000)],
            orders_before=5,
        )

    def test_percentage_first_order_code_is_rejected_for_returning_customer(self):
        self.assertRejected(
            FIRST_ORDERS,
            {"percent": 10, "first_order": True},
            [item(2000)],
            orders_before=1,
        )

    def test_code_with_first_order_false_works_for_returning_customer(self):
        rule = {"amount": 500, "first_order": False}
        self.assertEqual(apply(rule, [item(2000)], orders_before=3), 500)

    def test_first_order_code_works_with_no_earlier_orders(self):
        rule = {"amount": 500, "first_order": True}
        self.assertEqual(apply(rule, [item(2000)], orders_before=0), 500)

    def test_first_order_code_is_rejected_after_one_order(self):
        self.assertRejected(
            FIRST_ORDERS,
            {"amount": 500, "first_order": True},
            [item(2000)],
            orders_before=1,
        )

    def test_ordinary_code_works_for_returning_customer(self):
        self.assertEqual(
            apply({"amount": 500}, [item(2000)], orders_before=3), 500
        )

    def test_unknown_code_is_rejected(self):
        codes = {"CODE": {"amount": 500, "ends": END}}
        with self.assertRaises(CodeError) as caught:
            discount("NOPE", [item(2000)], BEFORE_END, codes)
        self.assertEqual(str(caught.exception), NOT_VALID)


class AC6MessagePriorityTests(DiscountTestCase):
    # A rule that can fail for expiry, first order and minimum spend at once.
    RULE = {"amount": 500, "first_order": True, "minimum": 2500}

    def test_expired_is_shown_before_first_orders(self):
        self.assertRejected(
            EXPIRED, self.RULE, [item(3000)], today=AFTER_END, orders_before=1
        )

    def test_expired_is_shown_before_minimum_spend(self):
        self.assertRejected(EXPIRED, self.RULE, [item(100)], today=AFTER_END)

    def test_expired_is_shown_when_first_orders_and_minimum_also_apply(self):
        self.assertRejected(
            EXPIRED, self.RULE, [item(100)], today=AFTER_END, orders_before=1
        )

    def test_first_orders_is_shown_before_minimum_spend(self):
        self.assertRejected(
            FIRST_ORDERS, self.RULE, [item(100)], orders_before=1
        )


if __name__ == "__main__":
    unittest.main()

"""Tests for REQ-02: Discount codes."""
import unittest
from datetime import date, timedelta

from shop.discount import CodeError, discount

ENDS = date(2026, 6, 30)
TODAY = date(2026, 6, 1)


def item(price, quantity=1, sale=False):
    return {"price": price, "quantity": quantity, "sale": sale}


class DiscountTestCase(unittest.TestCase):
    def apply(self, items, today=TODAY, orders_before=0, **rule):
        rule.setdefault("ends", ENDS)
        return discount("CODE", items, today, {"CODE": rule}, orders_before)

    def assertRejected(self, message, items, **kwargs):
        with self.assertRaises(CodeError) as caught:
            self.apply(items, **kwargs)
        self.assertEqual(str(caught.exception), message)


class AC1PercentageOrFixedAmount(DiscountTestCase):
    def test_percentage_code_takes_off_that_percentage_in_pence(self):
        self.assertEqual(self.apply([item(5000)], percent=10), 500)

    def test_fixed_amount_code_takes_off_that_amount_in_pence(self):
        self.assertEqual(self.apply([item(5000)], amount=750), 750)

    def test_quantity_is_included_in_the_total(self):
        self.assertEqual(self.apply([item(1250, 2), item(500, 3)], percent=10), 400)


class AC2SaleItemsAndMinimumSpend(DiscountTestCase):
    def test_sale_items_are_not_discounted(self):
        items = [item(2000), item(3000, sale=True)]
        self.assertEqual(self.apply(items, percent=10), 200)

    def test_sale_items_count_towards_minimum_spend(self):
        items = [item(1000), item(1500, sale=True)]
        self.assertEqual(self.apply(items, percent=10, minimum=2500), 100)

    def test_spend_exactly_at_minimum_is_accepted(self):
        self.assertEqual(self.apply([item(2500)], percent=10, minimum=2500), 250)

    def test_spend_one_penny_below_minimum_is_rejected(self):
        self.assertRejected("Spend £25.00 or more to use this code",
                            [item(2499)], percent=10, minimum=2500)

    def test_minimum_spend_message_shows_pounds_and_pence(self):
        for minimum, shown in [(1999, "£19.99"), (2050, "£20.50"),
                               (2005, "£20.05"), (99, "£0.99")]:
            with self.subTest(minimum=minimum):
                self.assertRejected(f"Spend {shown} or more to use this code",
                                    [item(1)], percent=10, minimum=minimum)


class AC3FullPriceTotalRoundedDown(DiscountTestCase):
    def test_percentage_is_rounded_down_to_a_whole_penny(self):
        self.assertEqual(self.apply([item(999)], percent=10), 99)

    def test_rounding_is_on_the_total_not_on_each_item(self):
        self.assertEqual(self.apply([item(105), item(105)], percent=10), 21)

    def test_fixed_amount_is_limited_to_full_price_total(self):
        items = [item(300), item(5000, sale=True)]
        self.assertEqual(self.apply(items, amount=1000), 300)

    def test_nothing_is_taken_off_when_every_item_is_on_sale(self):
        items = [item(5000, sale=True)]
        for rule in ({"percent": 10}, {"amount": 500}):
            with self.subTest(**rule):
                self.assertEqual(self.apply(items, **rule), 0)

    def test_percentage_over_100_never_takes_off_more_than_the_total(self):
        self.assertEqual(self.apply([item(1000)], percent=150), 1000)


class AC4PercentageCap(DiscountTestCase):
    def test_discount_above_cap_is_limited_to_cap(self):
        self.assertEqual(self.apply([item(20000)], percent=10, cap=1000), 1000)

    def test_discount_below_cap_is_unchanged(self):
        self.assertEqual(self.apply([item(5000)], percent=10, cap=1000), 500)


class AC5ExpiryFirstOrderAndUnknownCodes(DiscountTestCase):
    def test_code_works_before_its_end_date(self):
        self.assertEqual(self.apply([item(1000)], percent=10), 100)

    def test_code_works_on_its_end_date(self):
        self.assertEqual(self.apply([item(1000)], today=ENDS, percent=10), 100)

    def test_code_is_expired_the_day_after_its_end_date(self):
        self.assertRejected("This code has expired", [item(1000)],
                            today=ENDS + timedelta(days=1), percent=10)

    def test_first_order_code_works_on_first_order(self):
        self.assertEqual(
            self.apply([item(1000)], percent=10, first_order=True), 100)

    def test_first_order_code_is_rejected_after_an_earlier_order(self):
        self.assertRejected("This code is for first orders", [item(1000)],
                            orders_before=1, percent=10, first_order=True)

    def test_ordinary_code_works_for_returning_customer(self):
        self.assertEqual(
            self.apply([item(1000)], orders_before=5, percent=10), 100)

    def test_unknown_code_is_not_valid(self):
        with self.assertRaises(CodeError) as caught:
            discount("NOPE", [item(1000)], TODAY, {})
        self.assertEqual(str(caught.exception), "This code isn't valid")


class AC6MessagePriority(DiscountTestCase):
    def test_not_valid_is_shown_for_unknown_code_when_others_could_apply(self):
        # An unknown code has no rules of its own, so give a known code
        # that fails every other check.
        codes = {"OLD": {"percent": 10, "ends": ENDS,
                         "first_order": True, "minimum": 5000}}
        with self.assertRaises(CodeError) as caught:
            discount("NOPE", [item(100)], ENDS + timedelta(days=1), codes, 1)
        self.assertEqual(str(caught.exception), "This code isn't valid")

    def test_expired_is_shown_before_first_orders_and_minimum_spend(self):
        self.assertRejected("This code has expired", [item(100)],
                            today=ENDS + timedelta(days=1), orders_before=1,
                            percent=10, first_order=True, minimum=5000)

    def test_first_orders_is_shown_before_minimum_spend(self):
        self.assertRejected("This code is for first orders", [item(100)],
                            orders_before=1, percent=10, first_order=True,
                            minimum=5000)


if __name__ == "__main__":
    unittest.main()

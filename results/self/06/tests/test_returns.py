import unittest
from datetime import date, timedelta

from shop.returns import OrderLine, ReturnError

DELIVERED = date(2026, 3, 1)
CLOSED = "The return window has closed"
OPENED_FOOD = "Opened food can't be returned"


def day(n):
    return DELIVERED + timedelta(days=n)


def line(paid=1000, quantity=4, **kwargs):
    return OrderLine(paid, quantity, DELIVERED, **kwargs)


class ReturnTestCase(unittest.TestCase):
    def assertRefused(self, order_line, message, *args, **kwargs):
        with self.assertRaises(ReturnError) as caught:
            order_line.return_items(*args, **kwargs)
        self.assertEqual(str(caught.exception), message)


class ReturnWindowTests(ReturnTestCase):
    """AC1"""

    def test_non_member_can_return_on_day_30(self):
        self.assertEqual(line().return_items(1, day(30))["refund"], 250)

    def test_non_member_is_refused_on_day_31(self):
        self.assertRefused(line(), CLOSED, 1, day(31))

    def test_member_can_return_on_day_60(self):
        self.assertEqual(
            line().return_items(1, day(60), member=True)["refund"], 250)

    def test_member_is_refused_on_day_61(self):
        self.assertRefused(line(), CLOSED, 1, day(61), member=True)


class PartialReturnTests(ReturnTestCase):
    """AC2"""

    def test_line_can_be_returned_in_parts(self):
        order_line = line()
        self.assertEqual(order_line.return_items(1, day(1))["refund"], 250)
        self.assertEqual(order_line.return_items(2, day(2))["refund"], 500)
        self.assertEqual(order_line.return_items(1, day(3))["refund"], 250)

    def test_returning_more_than_bought_says_how_many(self):
        self.assertRefused(line(), "You can return up to 4", 5, day(1))

    def test_returning_more_than_is_left_says_what_is_left(self):
        order_line = line()
        order_line.return_items(3, day(1))
        self.assertRefused(order_line, "You can return up to 1", 2, day(1))

    def test_returning_from_an_emptied_line_says_zero(self):
        order_line = line()
        order_line.return_items(4, day(1))
        self.assertRefused(order_line, "You can return up to 0", 1, day(1))


    def test_what_is_left_adds_up_over_several_returns(self):
        order_line = line()
        order_line.return_items(1, day(1))
        order_line.return_items(2, day(1))
        self.assertRefused(order_line, "You can return up to 1", 2, day(1))


class RefundAmountTests(ReturnTestCase):
    """AC3"""

    def test_returning_whole_line_refunds_what_was_paid(self):
        self.assertEqual(line(paid=999).return_items(4, day(1))["refund"], 999)

    def test_part_refund_is_rounded_down(self):
        # 1000 / 3 * 2 = 666.67
        order_line = line(paid=1000, quantity=3)
        self.assertEqual(order_line.return_items(2, day(1))["refund"], 666)

    def test_last_return_gets_the_money_left(self):
        order_line = line(paid=1000, quantity=3)
        refunds = [order_line.return_items(1, day(1))["refund"]
                   for _ in range(3)]
        self.assertEqual(refunds, [333, 333, 334])


    def test_several_items_are_rounded_together_not_one_by_one(self):
        # 200 * 2 / 3 = 133.33, not 66 + 66
        order_line = line(paid=200, quantity=3)
        self.assertEqual(order_line.return_items(2, day(1))["refund"], 133)

    def test_each_return_is_rounded_down_on_its_own(self):
        order_line = line(paid=200, quantity=3)
        refunds = [order_line.return_items(1, day(1))["refund"]
                   for _ in range(3)]
        self.assertEqual(refunds, [66, 66, 68])

    def test_exact_share_does_not_lose_a_penny(self):
        # 122 * 7 / 14 is exactly 61; float arithmetic can give 60
        order_line = line(paid=122, quantity=14)
        self.assertEqual(order_line.return_items(7, day(1))["refund"], 61)


class RefundDestinationTests(ReturnTestCase):
    """AC4"""

    def test_full_price_item_is_refunded_to_card(self):
        self.assertEqual(line().return_items(1, day(1))["to"], "card")

    def test_day_30_is_refunded_to_card(self):
        self.assertEqual(line().return_items(1, day(30))["to"], "card")

    def test_member_return_on_day_31_is_store_credit(self):
        result = line().return_items(1, day(31), member=True)
        self.assertEqual(result["to"], "store credit")

    def test_sale_item_is_store_credit(self):
        result = line(sale=True).return_items(1, day(1))
        self.assertEqual(result["to"], "store credit")


    def test_member_within_30_days_is_refunded_to_card(self):
        for n in (1, 30):
            with self.subTest(day=n):
                result = line().return_items(1, day(n), member=True)
                self.assertEqual(result["to"], "card")

    def test_sale_item_is_store_credit_for_members_too(self):
        result = line(sale=True).return_items(1, day(1), member=True)
        self.assertEqual(result["to"], "store credit")


class OpenedItemTests(ReturnTestCase):
    """AC5"""

    def test_opened_food_is_refused(self):
        self.assertRefused(
            line(food=True), OPENED_FOOD, 1, day(1), opened=True)

    def test_unopened_food_can_be_returned(self):
        result = line(food=True).return_items(1, day(1))
        self.assertEqual(result["refund"], 250)

    def test_opened_non_food_can_be_returned(self):
        result = line().return_items(1, day(1), opened=True)
        self.assertEqual(result["refund"], 250)


    def test_opened_sale_food_is_refused(self):
        self.assertRefused(
            line(food=True, sale=True), OPENED_FOOD, 1, day(1), opened=True)

    def test_opened_food_is_refused_for_members(self):
        self.assertRefused(
            line(food=True), OPENED_FOOD, 1, day(1), opened=True, member=True)


class RefusedReturnTests(ReturnTestCase):
    """AC6"""

    def assertUnchangedByRefusal(self, order_line, message, *args, **kwargs):
        before = dict(vars(order_line))
        self.assertRefused(order_line, message, *args, **kwargs)
        self.assertEqual(vars(order_line), before)

    def test_closed_window_changes_nothing(self):
        self.assertUnchangedByRefusal(line(), CLOSED, 1, day(31))

    def test_opened_food_changes_nothing(self):
        self.assertUnchangedByRefusal(
            line(food=True), OPENED_FOOD, 1, day(1), opened=True)

    def test_too_many_changes_nothing(self):
        self.assertUnchangedByRefusal(
            line(), "You can return up to 4", 5, day(1))

    def test_refusals_after_a_part_return_change_nothing(self):
        refusals = [
            ("window closed", CLOSED, 1, day(31), False),
            ("opened food", OPENED_FOOD, 1, day(1), True),
            ("too many", "You can return up to 3", 4, day(1), False),
        ]
        for name, message, quantity, today, opened in refusals:
            with self.subTest(name):
                order_line = line(food=True)
                order_line.return_items(1, day(1))
                self.assertUnchangedByRefusal(
                    order_line, message, quantity, today, opened=opened)

    def test_closed_window_is_shown_before_opened_food(self):
        self.assertRefused(
            line(food=True), CLOSED, 1, day(31), opened=True)

    def test_closed_window_is_shown_before_too_many(self):
        self.assertRefused(line(), CLOSED, 5, day(31))

    def test_opened_food_is_shown_before_too_many(self):
        self.assertRefused(
            line(food=True), OPENED_FOOD, 5, day(1), opened=True)


if __name__ == "__main__":
    unittest.main()

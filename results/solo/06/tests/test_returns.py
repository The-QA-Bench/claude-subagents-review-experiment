"""Tests for requirements/REQ-06.md (returning items)."""

import unittest
from datetime import date, timedelta

from shop.returns import OrderLine, ReturnError

DELIVERED = date(2026, 3, 1)

WINDOW_CLOSED = "The return window has closed"
OPENED_FOOD = "Opened food can't be returned"


def day(n):
    """The date n days after delivery."""
    return DELIVERED + timedelta(days=n)


def make_line(paid=1000, quantity=4, **kwargs):
    return OrderLine(paid, quantity, DELIVERED, **kwargs)


class ReturnTestCase(unittest.TestCase):
    def assertRefused(self, line, message, quantity, today, **kwargs):
        """The return fails with exactly this message and changes nothing."""
        before = dict(vars(line))
        with self.assertRaises(ReturnError) as caught:
            line.return_items(quantity, today, **kwargs)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(vars(line), before)


class ReturnWindowTests(ReturnTestCase):
    """AC1."""

    def test_return_on_delivery_day_is_accepted(self):
        self.assertEqual(make_line().return_items(1, day(0))["refund"], 250)

    def test_non_member_can_return_on_day_30(self):
        self.assertEqual(make_line().return_items(1, day(30))["refund"], 250)

    def test_non_member_is_refused_on_day_31(self):
        self.assertRefused(make_line(), WINDOW_CLOSED, 1, day(31))

    def test_member_can_return_on_day_31(self):
        result = make_line().return_items(1, day(31), member=True)
        self.assertEqual(result["refund"], 250)

    def test_member_can_return_on_day_60(self):
        result = make_line().return_items(1, day(60), member=True)
        self.assertEqual(result["refund"], 250)

    def test_member_is_refused_on_day_61(self):
        self.assertRefused(make_line(), WINDOW_CLOSED, 1, day(61), member=True)


class PartialReturnTests(ReturnTestCase):
    """AC2."""

    def test_line_can_be_returned_in_parts(self):
        line = make_line()
        self.assertEqual(line.return_items(1, day(1))["refund"], 250)
        self.assertEqual(line.return_items(2, day(2))["refund"], 500)
        self.assertEqual(line.return_items(1, day(3))["refund"], 250)

    def test_returning_more_than_bought_says_how_many_can_be_returned(self):
        self.assertRefused(make_line(), "You can return up to 4", 5, day(1))

    def test_message_counts_only_what_is_left_after_earlier_return(self):
        line = make_line()
        line.return_items(3, day(1))
        self.assertRefused(line, "You can return up to 1", 2, day(2))

    def test_emptied_line_says_up_to_zero(self):
        line = make_line()
        line.return_items(4, day(1))
        self.assertRefused(line, "You can return up to 0", 1, day(2))


class RefundAmountTests(ReturnTestCase):
    """AC3. 1000p for 3 items stands for a discounted line that doesn't divide evenly."""

    def refunds(self, line, *quantities):
        return [line.return_items(q, day(1))["refund"] for q in quantities]

    def test_returning_whole_line_refunds_what_was_paid(self):
        self.assertEqual(self.refunds(make_line(paid=899, quantity=3), 3), [899])

    def test_part_refund_is_rounded_down_to_a_whole_penny(self):
        # 2000 / 3 = 666.67, so rounding to nearest would give 667.
        self.assertEqual(self.refunds(make_line(paid=1000, quantity=3), 2), [666])

    def test_last_single_return_gets_the_leftover_penny(self):
        line = make_line(paid=1000, quantity=3)
        self.assertEqual(self.refunds(line, 1, 1, 1), [333, 333, 334])

    def test_last_return_of_several_items_gets_what_is_left(self):
        line = make_line(paid=1000, quantity=3)
        self.assertEqual(self.refunds(line, 1, 2), [333, 667])

    def test_leftover_of_several_pennies_goes_to_last_return(self):
        line = make_line(paid=104, quantity=7)
        self.assertEqual(self.refunds(line, *[1] * 7), [14] * 6 + [20])

    def test_refused_return_does_not_affect_later_refunds(self):
        line = make_line(paid=1000, quantity=3)
        self.refunds(line, 1)
        self.assertRefused(line, "You can return up to 2", 3, day(1))
        self.assertEqual(self.refunds(line, 1, 1), [333, 334])


class RefundDestinationTests(ReturnTestCase):
    """AC4."""

    def destination(self, today, member=False, **line_kwargs):
        line = make_line(**line_kwargs)
        return line.return_items(1, today, member=member)["to"]

    def test_full_price_item_is_refunded_to_card(self):
        self.assertEqual(self.destination(day(1)), "card")

    def test_return_on_day_30_is_refunded_to_card(self):
        self.assertEqual(self.destination(day(30)), "card")

    def test_member_return_on_day_30_is_refunded_to_card(self):
        self.assertEqual(self.destination(day(30), member=True), "card")

    def test_return_on_day_31_is_refunded_as_store_credit(self):
        self.assertEqual(self.destination(day(31), member=True), "store credit")

    def test_sale_item_is_refunded_as_store_credit(self):
        self.assertEqual(self.destination(day(1), sale=True), "store credit")


class OpenedItemTests(ReturnTestCase):
    """AC5."""

    def test_opened_food_is_refused(self):
        self.assertRefused(make_line(food=True), OPENED_FOOD, 1, day(1), opened=True)

    def test_opened_food_is_refused_for_members(self):
        self.assertRefused(make_line(food=True), OPENED_FOOD, 1, day(1),
                           opened=True, member=True)

    def test_unopened_food_can_be_returned(self):
        result = make_line(food=True).return_items(1, day(1))
        self.assertEqual(result, {"refund": 250, "to": "card"})

    def test_opened_non_food_can_be_returned(self):
        result = make_line().return_items(1, day(1), opened=True)
        self.assertEqual(result, {"refund": 250, "to": "card"})


class MessagePriorityTests(ReturnTestCase):
    """AC6. assertRefused also checks that nothing changed."""

    def test_window_closed_comes_before_opened_food(self):
        self.assertRefused(make_line(food=True), WINDOW_CLOSED, 1, day(31),
                           opened=True)

    def test_window_closed_comes_before_too_many(self):
        self.assertRefused(make_line(), WINDOW_CLOSED, 5, day(31))

    def test_opened_food_comes_before_too_many(self):
        self.assertRefused(make_line(food=True), OPENED_FOOD, 5, day(1),
                           opened=True)

    def test_window_closed_comes_first_when_all_three_apply(self):
        self.assertRefused(make_line(food=True), WINDOW_CLOSED, 5, day(31),
                           opened=True)


if __name__ == "__main__":
    unittest.main()

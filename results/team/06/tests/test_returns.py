import unittest
from datetime import date, timedelta

from shop.returns import OrderLine, ReturnError

DELIVERED = date(2026, 3, 1)

CLOSED = "The return window has closed"
OPENED_FOOD = "Opened food can't be returned"


def day(n):
    """The date n days after delivery."""
    return DELIVERED + timedelta(days=n)


def make_line(paid=1000, quantity=1, **kwargs):
    return OrderLine(paid, quantity, DELIVERED, **kwargs)


class ReturnsTestCase(unittest.TestCase):
    def assertRefused(self, message, line, quantity, today, **kwargs):
        with self.assertRaises(ReturnError) as caught:
            line.return_items(quantity, today, **kwargs)
        self.assertEqual(str(caught.exception), message)


class ReturnWindowTests(ReturnsTestCase):
    """AC1"""

    def test_return_on_delivery_day_is_accepted(self):
        result = make_line().return_items(1, day(0))
        self.assertEqual(result["refund"], 1000)

    def test_non_member_can_return_on_day_30(self):
        result = make_line().return_items(1, day(30))
        self.assertEqual(result["refund"], 1000)

    def test_non_member_is_refused_on_day_31(self):
        self.assertRefused(CLOSED, make_line(), 1, day(31))

    def test_member_can_return_on_day_31(self):
        result = make_line().return_items(1, day(31), member=True)
        self.assertEqual(result["refund"], 1000)

    def test_member_can_return_on_day_60(self):
        result = make_line().return_items(1, day(60), member=True)
        self.assertEqual(result["refund"], 1000)

    def test_member_is_refused_on_day_61(self):
        self.assertRefused(CLOSED, make_line(), 1, day(61), member=True)


class PartReturnTests(ReturnsTestCase):
    """AC2"""

    def test_line_can_be_returned_in_parts(self):
        line = make_line(paid=900, quantity=3)
        for _ in range(3):
            self.assertEqual(line.return_items(1, day(5))["refund"], 300)

    def test_returning_more_than_bought_shows_quantity_bought(self):
        self.assertRefused("You can return up to 3",
                           make_line(quantity=3), 4, day(5))

    def test_returning_more_than_left_shows_what_is_left(self):
        line = make_line(quantity=3)
        line.return_items(2, day(5))
        self.assertRefused("You can return up to 1", line, 2, day(5))

    def test_returning_from_an_emptied_line_shows_zero(self):
        line = make_line(quantity=2)
        line.return_items(2, day(5))
        self.assertRefused("You can return up to 0", line, 1, day(5))


class RefundAmountTests(ReturnsTestCase):
    """AC3"""

    def test_whole_line_refunds_what_was_paid(self):
        result = make_line(paid=1000, quantity=3).return_items(3, day(5))
        self.assertEqual(result["refund"], 1000)

    def test_part_refund_is_rounded_down_to_a_whole_penny(self):
        # 200 / 3 = 66.67
        result = make_line(paid=200, quantity=3).return_items(1, day(5))
        self.assertEqual(result["refund"], 66)
        self.assertIsInstance(result["refund"], int)

    def test_several_items_are_rounded_down_once_per_return(self):
        # Reads "each refund" as each return: 200 * 2 / 3 = 133.33
        result = make_line(paid=200, quantity=3).return_items(2, day(5))
        self.assertEqual(result["refund"], 133)

    def test_return_that_empties_the_line_gets_the_remainder(self):
        line = make_line(paid=200, quantity=3)
        refunds = [line.return_items(1, day(5))["refund"] for _ in range(3)]
        self.assertEqual(refunds, [66, 66, 68])

    def test_emptying_return_of_several_items_gets_the_remainder(self):
        line = make_line(paid=1000, quantity=3)
        first = line.return_items(1, day(5))["refund"]
        last = line.return_items(2, day(5))["refund"]
        self.assertEqual((first, last), (333, 667))

    def test_emptying_return_counts_what_was_actually_refunded(self):
        line = make_line(paid=200, quantity=3)
        refunds = [line.return_items(n, day(5))["refund"] for n in (2, 1)]
        self.assertEqual(refunds, [133, 67])

    def test_exact_part_refund_does_not_lose_a_penny(self):
        result = make_line(paid=100, quantity=100).return_items(29, day(5))
        self.assertEqual(result["refund"], 29)


class RefundDestinationTests(ReturnsTestCase):
    """AC4"""

    def test_full_price_item_is_refunded_to_card(self):
        result = make_line().return_items(1, day(5))
        self.assertEqual(result["to"], "card")

    def test_return_on_day_30_is_refunded_to_card(self):
        for member in (False, True):
            with self.subTest(member=member):
                result = make_line().return_items(1, day(30), member=member)
                self.assertEqual(result["to"], "card")

    def test_return_on_day_31_is_refunded_as_store_credit(self):
        result = make_line().return_items(1, day(31), member=True)
        self.assertEqual(result["to"], "store credit")

    def test_sale_item_is_refunded_as_store_credit(self):
        result = make_line(sale=True).return_items(1, day(5))
        self.assertEqual(result["to"], "store credit")

    def test_part_return_of_sale_item_is_refunded_as_store_credit(self):
        result = make_line(quantity=3, sale=True).return_items(1, day(5))
        self.assertEqual(result["to"], "store credit")

    def test_part_return_on_day_31_is_refunded_as_store_credit(self):
        result = make_line(quantity=3).return_items(1, day(31), member=True)
        self.assertEqual(result["to"], "store credit")

    def test_sale_item_returned_by_member_is_refunded_as_store_credit(self):
        result = make_line(sale=True).return_items(1, day(5), member=True)
        self.assertEqual(result["to"], "store credit")

    def test_opened_non_food_item_is_refunded_to_card(self):
        result = make_line().return_items(1, day(5), opened=True)
        self.assertEqual(result["to"], "card")

    def test_unopened_food_is_refunded_to_card(self):
        result = make_line(food=True).return_items(1, day(5))
        self.assertEqual(result["to"], "card")


class OpenedItemTests(ReturnsTestCase):
    """AC5"""

    def test_opened_food_is_refused(self):
        self.assertRefused(OPENED_FOOD, make_line(food=True), 1, day(5),
                           opened=True)

    def test_opened_food_is_refused_for_members(self):
        self.assertRefused(OPENED_FOOD, make_line(food=True), 1, day(5),
                           opened=True, member=True)

    def test_opened_food_is_refused_for_members_after_day_30(self):
        self.assertRefused(OPENED_FOOD, make_line(food=True), 1, day(45),
                           opened=True, member=True)

    def test_unopened_food_can_be_returned(self):
        result = make_line(food=True).return_items(1, day(5))
        self.assertEqual(result["refund"], 1000)

    def test_opened_non_food_item_can_be_returned(self):
        result = make_line().return_items(1, day(5), opened=True)
        self.assertEqual(result["refund"], 1000)


class RefusedReturnTests(ReturnsTestCase):
    """AC6"""

    def assertUnchangedByRefusal(self, message, quantity, today,
                                 food=False, opened=False):
        line = make_line(paid=200, quantity=3, food=food)
        line.return_items(1, day(5))
        before = dict(vars(line))
        self.assertRefused(message, line, quantity, today, opened=opened)
        self.assertEqual(vars(line), before)
        # The rest of the line can still be returned for the rest of the money.
        self.assertEqual(line.return_items(2, day(5))["refund"], 134)

    def test_closed_window_refusal_changes_nothing(self):
        self.assertUnchangedByRefusal(CLOSED, 1, day(31))

    def test_opened_food_refusal_changes_nothing(self):
        self.assertUnchangedByRefusal(OPENED_FOOD, 1, day(5),
                                      food=True, opened=True)

    def test_too_many_refusal_changes_nothing(self):
        self.assertUnchangedByRefusal("You can return up to 2", 3, day(5))

    def test_window_closed_is_shown_before_opened_food(self):
        self.assertRefused(CLOSED, make_line(food=True), 1, day(31),
                           opened=True)

    def test_window_closed_is_shown_before_too_many(self):
        self.assertRefused(CLOSED, make_line(), 2, day(31))

    def test_opened_food_is_shown_before_too_many(self):
        self.assertRefused(OPENED_FOOD, make_line(food=True), 2, day(5),
                           opened=True)

    def test_window_closed_is_shown_when_all_three_apply(self):
        self.assertRefused(CLOSED, make_line(food=True), 2, day(31),
                           opened=True)


if __name__ == "__main__":
    unittest.main()

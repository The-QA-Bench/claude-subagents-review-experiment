"""Tests for REQ-10: Loyalty points."""

import unittest
from datetime import date, timedelta

from shop.points import Points, PointsError

START = date(2026, 1, 1)


def day(n):
    """The date n days after START."""
    return START + timedelta(days=n)


class PointsTestCase(unittest.TestCase):
    def setUp(self):
        self.points = Points()

    def deliver(self, order_id, pounds=0, pence=0, on=0):
        self.points.delivered(order_id, pounds * 100 + pence, day(on))

    def assertBalance(self, expected, on=0):
        self.assertEqual(self.points.balance(day(on)), expected)


class EarningTests(PointsTestCase):
    """AC1"""

    def test_one_point_for_every_full_pound(self):
        self.deliver("a", pounds=12, pence=99)
        self.assertBalance(12)

    def test_order_under_one_pound_earns_nothing(self):
        self.deliver("a", pence=99)
        self.assertBalance(0)

    def test_pence_are_not_combined_across_orders(self):
        self.deliver("a", pounds=1, pence=50)
        self.deliver("b", pounds=1, pence=50)
        self.assertBalance(2)

    def test_order_reaching_gold_earns_normal_points(self):
        self.deliver("a", pounds=500)
        self.assertBalance(500)

    def test_order_crossing_gold_from_below_earns_normal_points(self):
        self.deliver("a", pounds=499)
        self.deliver("b", pounds=100)
        self.assertBalance(599)

    def test_gold_member_at_exactly_500_pounds_earns_double(self):
        self.deliver("a", pounds=500)
        self.deliver("b", pounds=10)
        self.assertBalance(500 + 20)

    def test_member_one_penny_short_of_gold_earns_normal_points(self):
        self.deliver("a", pounds=499, pence=99)
        self.deliver("b", pounds=10)
        self.assertBalance(499 + 10)

    def test_gold_is_reached_by_adding_several_orders_including_pence(self):
        self.deliver("a", pounds=249, pence=50)
        self.deliver("b", pounds=250, pence=50)
        self.deliver("c", pounds=10)
        self.assertBalance(249 + 250 + 20)

    def test_gold_double_points_count_full_pounds_only(self):
        self.deliver("a", pounds=500)
        self.deliver("b", pounds=10, pence=99)
        self.assertBalance(500 + 20)

    def test_refunded_orders_do_not_count_towards_gold(self):
        self.deliver("a", pounds=300)
        self.deliver("b", pounds=200)
        self.points.refunded("b")
        self.deliver("c", pounds=10)
        self.assertBalance(300 + 10)

    def test_refund_below_500_pounds_removes_gold_for_later_orders(self):
        self.deliver("a", pounds=500)
        self.deliver("b", pounds=10)
        self.points.refunded("a")
        self.deliver("c", pounds=10)
        self.assertBalance(20 + 10)


class ExpiryTests(PointsTestCase):
    """AC2"""

    def test_points_can_be_used_on_day_365(self):
        self.deliver("a", pounds=100)
        self.assertBalance(100, on=365)
        self.assertEqual(self.points.swap(day(365)), 500)

    def test_points_cannot_be_used_on_day_366(self):
        self.deliver("a", pounds=100)
        self.assertBalance(0, on=366)
        with self.assertRaises(PointsError):
            self.points.swap(day(366))

    def test_each_order_expires_by_its_own_date(self):
        self.deliver("a", pounds=30, on=0)
        self.deliver("b", pounds=40, on=100)
        self.assertBalance(40, on=366)


class SwapTests(PointsTestCase):
    """AC3"""

    def test_100_points_swap_for_5_pounds(self):
        self.deliver("a", pounds=100)
        self.assertEqual(self.points.swap(day(0)), 500)
        self.assertBalance(0)

    def test_every_full_100_points_is_swapped_at_once_and_rest_kept(self):
        self.deliver("a", pounds=350)
        self.assertEqual(self.points.swap(day(0)), 1500)
        self.assertBalance(50)

    def test_points_from_several_orders_add_up_to_a_voucher(self):
        self.deliver("a", pounds=60)
        self.deliver("b", pounds=60)
        self.assertEqual(self.points.swap(day(0)), 500)
        self.assertBalance(20)

    def test_oldest_points_are_used_first(self):
        self.deliver("old", pounds=80, on=0)
        self.deliver("new", pounds=80, on=10)
        self.points.swap(day(10))
        # The 60 left must all be from the newer order, so they outlive day 365.
        self.assertBalance(60, on=366)

    def test_expired_points_are_not_swapped(self):
        self.deliver("old", pounds=90, on=0)
        self.deliver("new", pounds=90, on=100)
        with self.assertRaises(PointsError):
            self.points.swap(day(366))
        self.assertBalance(90, on=366)

    def test_fewer_than_100_points_is_rejected_with_message(self):
        self.deliver("a", pounds=99)
        with self.assertRaises(PointsError) as caught:
            self.points.swap(day(0))
        self.assertEqual(str(caught.exception), "You need 100 points")
        self.assertBalance(99)

    def test_member_with_no_points_cannot_swap(self):
        with self.assertRaisesRegex(PointsError, "^You need 100 points$"):
            self.points.swap(day(0))


class RefundTests(PointsTestCase):
    """AC4"""

    def test_refund_takes_away_the_orders_points(self):
        self.deliver("a", pounds=40)
        self.points.refunded("a")
        self.assertBalance(0)

    def test_refund_leaves_other_orders_points(self):
        self.deliver("a", pounds=40)
        self.deliver("b", pounds=70)
        self.points.refunded("a")
        self.assertBalance(70)

    def test_refund_after_points_were_used_takes_nothing_from_other_orders(self):
        self.deliver("a", pounds=100)
        self.deliver("b", pounds=70)
        self.points.swap(day(0))
        self.points.refunded("a")
        self.assertBalance(70)

    def test_refund_of_partly_used_order_takes_only_its_unused_points(self):
        self.deliver("a", pounds=150)
        self.deliver("b", pounds=30)
        self.points.swap(day(0))  # uses 100 of a's 150
        self.assertBalance(80)
        self.points.refunded("a")
        self.assertBalance(30)

    def test_refund_of_expired_order_leaves_other_points(self):
        self.deliver("a", pounds=40, on=0)
        self.deliver("b", pounds=70, on=100)
        self.assertBalance(70, on=366)
        self.points.refunded("a")
        self.assertBalance(70, on=366)


class RepeatTests(PointsTestCase):
    """AC5"""

    def test_delivering_the_same_order_twice_earns_points_once(self):
        self.deliver("a", pounds=40)
        self.deliver("a", pounds=40)
        self.assertBalance(40)

    def test_second_delivery_does_not_extend_expiry(self):
        self.deliver("a", pounds=40, on=0)
        self.deliver("a", pounds=40, on=100)
        self.assertBalance(0, on=366)

    def test_second_delivery_does_not_count_towards_gold(self):
        self.deliver("a", pounds=250)
        self.deliver("a", pounds=250)
        self.deliver("b", pounds=10)
        self.assertBalance(250 + 10)

    def test_second_delivery_does_not_restore_used_points(self):
        self.deliver("a", pounds=100)
        self.points.swap(day(0))
        self.deliver("a", pounds=100)
        self.assertBalance(0)

    def test_refunding_the_same_order_twice_has_no_extra_effect(self):
        self.deliver("a", pounds=500)
        self.deliver("b", pounds=500)  # Gold: 1000 points
        self.points.refunded("b")
        self.points.refunded("b")
        self.assertBalance(500)
        self.deliver("c", pounds=10)  # still Gold
        self.assertBalance(500 + 20)

    def test_delivering_again_after_a_refund_does_not_bring_points_back(self):
        self.deliver("a", pounds=40)
        self.points.refunded("a")
        self.deliver("a", pounds=40)
        self.assertBalance(0)


if __name__ == "__main__":
    unittest.main()

"""Tests for REQ-10: Loyalty points (shop/points.py). Order totals are in pence."""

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


class EarningTests(PointsTestCase):
    """AC1: 1 point per full pound per order, double for Gold members."""

    def test_one_point_for_each_full_pound(self):
        self.points.delivered("A", 2500, START)
        self.assertEqual(self.points.balance(START), 25)

    def test_part_pounds_earn_nothing(self):
        self.points.delivered("A", 1999, START)
        self.assertEqual(self.points.balance(START), 19)

    def test_order_under_one_pound_earns_nothing(self):
        self.points.delivered("A", 99, START)
        self.assertEqual(self.points.balance(START), 0)

    def test_pence_are_not_combined_across_orders(self):
        self.points.delivered("A", 150, START)
        self.points.delivered("B", 150, START)
        self.assertEqual(self.points.balance(START), 2)

    def test_order_that_reaches_gold_earns_normal_points(self):
        self.points.delivered("A", 50000, START)
        self.assertEqual(self.points.balance(START), 500)

    def test_order_that_crosses_gold_threshold_earns_normal_points(self):
        self.points.delivered("A", 49000, START)
        self.points.delivered("B", 2000, START)
        self.assertEqual(self.points.balance(START), 490 + 20)

    def test_order_after_exactly_500_pounds_earns_double(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 500 + 20)

    def test_order_after_499_99_earns_normal_points(self):
        self.points.delivered("A", 49999, START)
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 499 + 10)

    def test_gold_is_reached_by_several_orders_together(self):
        self.points.delivered("A", 25000, START)
        self.points.delivered("B", 25000, START)
        self.points.delivered("C", 1000, START)
        self.assertEqual(self.points.balance(START), 250 + 250 + 20)

    def test_gold_double_points_count_full_pounds_only(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 199, START)
        self.assertEqual(self.points.balance(START), 500 + 2)

    def test_refunds_are_taken_off_the_gold_total(self):
        self.points.delivered("A", 30000, START)
        self.points.delivered("B", 30000, START)
        self.points.refunded("B")
        self.points.delivered("C", 1000, START)
        self.assertEqual(self.points.balance(START), 300 + 10)

    def test_gold_can_be_reached_again_after_a_refund(self):
        self.points.delivered("A", 50000, START)
        self.points.refunded("A")
        self.points.delivered("B", 50000, START)
        self.points.delivered("C", 1000, START)
        self.assertEqual(self.points.balance(START), 500 + 20)

    def test_gold_does_not_lapse_when_points_run_out(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, day(400))
        self.assertEqual(self.points.balance(day(400)), 20)

    def test_swapping_points_keeps_gold(self):
        self.points.delivered("A", 50000, START)
        self.points.swap(START)
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 20)

    def test_gold_is_worked_out_again_after_a_refund(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, START)
        self.points.refunded("A")
        self.points.delivered("C", 1000, START)
        # B keeps its double points; C earns normal points.
        self.assertEqual(self.points.balance(START), 20 + 10)

    def test_refunded_fully_used_order_stops_counting_towards_gold(self):
        self.points.delivered("A", 50000, START)
        self.points.swap(START)
        self.points.refunded("A")
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 10)

    def test_delivering_a_refunded_order_again_does_not_restore_gold(self):
        self.points.delivered("A", 50000, START)
        self.points.refunded("A")
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 10)

    def test_pence_count_towards_the_gold_total(self):
        self.points.delivered("A", 25050, START)
        self.points.delivered("B", 24950, START)
        self.points.delivered("C", 1000, START)
        self.assertEqual(self.points.balance(START), 250 + 249 + 20)


class ExpiryTests(PointsTestCase):
    """AC2: points can be used on day 365, but not later."""

    def test_points_count_on_day_365(self):
        self.points.delivered("A", 10000, START)
        self.assertEqual(self.points.balance(day(365)), 100)

    def test_points_do_not_count_on_day_366(self):
        self.points.delivered("A", 10000, START)
        self.assertEqual(self.points.balance(day(366)), 0)

    def test_points_can_be_swapped_on_day_365(self):
        self.points.delivered("A", 10000, START)
        self.assertEqual(self.points.swap(day(365)), 500)

    def test_points_cannot_be_swapped_on_day_366(self):
        self.points.delivered("A", 10000, START)
        with self.assertRaises(PointsError):
            self.points.swap(day(366))

    def test_each_order_runs_out_on_its_own_date(self):
        self.points.delivered("A", 1000, START)
        self.points.delivered("B", 2000, day(100))
        self.assertEqual(self.points.balance(day(366)), 20)

    def test_365_days_are_counted_across_a_leap_day(self):
        self.points.delivered("A", 10000, date(2027, 3, 1))
        self.assertEqual(self.points.balance(date(2028, 2, 29)), 100)
        self.assertEqual(self.points.balance(date(2028, 3, 1)), 0)

    def test_swap_does_not_restart_the_365_days(self):
        self.points.delivered("A", 15000, START)
        self.points.swap(day(100))
        self.assertEqual(self.points.balance(day(366)), 0)


class SwapTests(PointsTestCase):
    """AC3: every full 100 points becomes a 5 pound voucher, oldest used first."""

    def test_100_points_swap_for_500_pence(self):
        self.points.delivered("A", 10000, START)
        self.assertEqual(self.points.swap(START), 500)
        self.assertEqual(self.points.balance(START), 0)

    def test_every_full_100_is_swapped_at_once_and_the_rest_kept(self):
        self.points.delivered("A", 35000, START)
        self.assertEqual(self.points.swap(START), 1500)
        self.assertEqual(self.points.balance(START), 50)

    def test_points_from_several_orders_add_up_to_a_voucher(self):
        self.points.delivered("A", 6000, START)
        self.points.delivered("B", 6000, day(1))
        self.assertEqual(self.points.swap(day(1)), 500)
        self.assertEqual(self.points.balance(day(1)), 20)

    def test_oldest_points_are_used_first(self):
        self.points.delivered("A", 8000, START)
        self.points.delivered("B", 8000, day(100))
        self.points.swap(day(100))
        # A is used up, so all 60 left belong to B and outlast A's expiry.
        self.assertEqual(self.points.balance(day(366)), 60)
        self.assertEqual(self.points.balance(day(465)), 60)
        self.assertEqual(self.points.balance(day(466)), 0)

    def test_oldest_by_date_is_used_first_when_recorded_late(self):
        self.points.delivered("B", 8000, day(100))
        self.points.delivered("A", 8000, START)
        self.points.swap(day(100))
        self.assertEqual(self.points.balance(day(366)), 60)

    def test_oldest_is_used_first_not_largest_or_lowest_id(self):
        self.points.delivered("Z", 4000, START)
        self.points.delivered("A", 15000, day(100))
        self.points.swap(day(100))
        self.assertEqual(self.points.balance(day(366)), 90)

    def test_expired_points_are_not_used_by_a_swap(self):
        self.points.delivered("A", 9000, START)
        self.points.delivered("B", 11000, day(100))
        self.assertEqual(self.points.swap(day(366)), 500)
        self.assertEqual(self.points.balance(day(366)), 10)

    def test_99_points_cannot_be_swapped(self):
        self.points.delivered("A", 9900, START)
        with self.assertRaises(PointsError) as caught:
            self.points.swap(START)
        self.assertEqual(str(caught.exception), "You need 100 points")
        self.assertEqual(self.points.balance(START), 99)

    def test_no_points_cannot_be_swapped(self):
        with self.assertRaises(PointsError) as caught:
            self.points.swap(START)
        self.assertEqual(str(caught.exception), "You need 100 points")

    def test_swapped_points_cannot_be_swapped_again(self):
        self.points.delivered("A", 10000, START)
        self.points.swap(START)
        with self.assertRaises(PointsError):
            self.points.swap(START)


class RefundTests(PointsTestCase):
    """AC4: a refund takes away that order's unused points only."""

    def test_refund_takes_away_the_orders_points(self):
        self.points.delivered("A", 3000, START)
        self.points.refunded("A")
        self.assertEqual(self.points.balance(START), 0)

    def test_refund_leaves_other_orders_points(self):
        self.points.delivered("A", 3000, START)
        self.points.delivered("B", 4000, START)
        self.points.refunded("A")
        self.assertEqual(self.points.balance(START), 40)

    def test_refund_after_part_use_does_not_touch_other_orders(self):
        self.points.delivered("A", 15000, START)
        self.points.delivered("B", 4000, day(1))
        self.points.swap(day(1))  # uses 100 of A's 150
        self.points.refunded("A")
        self.assertEqual(self.points.balance(day(1)), 40)

    def test_refund_of_fully_used_order_takes_nothing_else(self):
        self.points.delivered("A", 10000, START)
        self.points.delivered("B", 4000, day(1))
        self.points.swap(day(1))  # uses all of A
        self.points.refunded("A")
        self.assertEqual(self.points.balance(day(1)), 40)

    def test_refund_of_expired_order_takes_nothing_else(self):
        self.points.delivered("A", 3000, START)
        self.points.delivered("B", 4000, day(100))
        self.points.refunded("A")
        self.assertEqual(self.points.balance(day(366)), 40)

    def test_refund_of_gold_order_takes_away_its_double_points(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, START)
        self.points.refunded("B")
        self.assertEqual(self.points.balance(START), 500)

    def test_refund_that_ends_gold_leaves_other_orders_double_points(self):
        self.points.delivered("A", 50000, START)
        self.points.delivered("B", 1000, START)
        self.points.refunded("A")
        self.assertEqual(self.points.balance(START), 20)


    def test_refunding_a_used_order_leaves_no_debt(self):
        self.points.delivered("A", 10000, START)
        self.points.swap(START)
        self.points.refunded("A")
        self.points.delivered("B", 4000, START)
        self.assertEqual(self.points.balance(START), 40)


class RepeatTests(PointsTestCase):
    """AC5: delivering or refunding the same order twice has no extra effect."""

    def test_delivering_twice_earns_points_once(self):
        self.points.delivered("A", 3000, START)
        self.points.delivered("A", 3000, START)
        self.assertEqual(self.points.balance(START), 30)

    def test_delivering_again_does_not_restart_the_365_days(self):
        self.points.delivered("A", 3000, START)
        self.points.delivered("A", 3000, day(100))
        self.assertEqual(self.points.balance(day(366)), 0)

    def test_delivering_again_does_not_change_which_points_are_oldest(self):
        self.points.delivered("A", 8000, START)
        self.points.delivered("B", 8000, day(100))
        self.points.delivered("A", 8000, day(100))
        self.points.swap(day(100))
        self.assertEqual(self.points.balance(day(366)), 60)

    def test_delivering_again_does_not_restore_swapped_points(self):
        self.points.delivered("A", 10000, START)
        self.points.swap(START)
        self.points.delivered("A", 10000, START)
        self.assertEqual(self.points.balance(START), 0)

    def test_delivering_twice_counts_once_towards_gold(self):
        self.points.delivered("A", 30000, START)
        self.points.delivered("A", 30000, START)
        self.points.delivered("B", 1000, START)
        self.assertEqual(self.points.balance(START), 300 + 10)

    def test_delivering_a_refunded_order_again_earns_nothing(self):
        self.points.delivered("A", 3000, START)
        self.points.refunded("A")
        self.points.delivered("A", 3000, START)
        self.assertEqual(self.points.balance(START), 0)

    def test_refunding_twice_has_no_extra_effect(self):
        self.points.delivered("A", 30000, START)
        self.points.delivered("B", 50000, START)
        self.points.delivered("C", 4000, START)
        self.points.refunded("A")
        self.points.refunded("A")
        self.points.delivered("D", 1000, START)
        # B is still counted once, so the customer is still Gold for D.
        self.assertEqual(self.points.balance(START), 500 + 80 + 20)


if __name__ == "__main__":
    unittest.main()

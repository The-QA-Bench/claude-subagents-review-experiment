import unittest
from datetime import date, timedelta

from shop.points import Points, PointsError

START = date(2026, 1, 1)


def after(days):
    return START + timedelta(days=days)


class EarningTests(unittest.TestCase):
    def setUp(self):
        self.points = Points()

    def test_one_point_for_every_full_pound(self):
        self.points.delivered("a", 1299, START)
        self.assertEqual(self.points.balance(START), 12)

    def test_full_pounds_are_counted_per_order_not_on_the_sum(self):
        self.points.delivered("a", 150, START)
        self.points.delivered("b", 150, START)
        self.assertEqual(self.points.balance(START), 2)

    def test_order_that_reaches_gold_earns_normal_points(self):
        self.points.delivered("a", 50000, START)
        self.assertEqual(self.points.balance(START), 500)

    def test_gold_member_at_exactly_500_pounds_earns_double(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("b", 1000, START)
        self.assertEqual(self.points.balance(START), 520)

    def test_one_penny_short_of_500_pounds_is_not_gold(self):
        self.points.delivered("a", 49999, START)
        self.points.delivered("b", 1000, START)
        self.assertEqual(self.points.balance(START), 509)

    def test_refunded_order_does_not_count_towards_gold(self):
        self.points.delivered("a", 50000, START)
        self.points.refunded("a")
        self.points.delivered("b", 1000, START)
        self.assertEqual(self.points.balance(START), 10)



    def test_several_orders_add_up_to_gold(self):
        self.points.delivered("a", 30000, START)
        self.points.delivered("b", 20000, START)
        self.points.delivered("c", 1000, START)
        self.assertEqual(self.points.balance(START), 520)

    def test_pence_count_towards_the_500_pounds(self):
        self.points.delivered("a", 25050, START)
        self.points.delivered("b", 24950, START)
        self.points.delivered("c", 1000, START)
        self.assertEqual(self.points.balance(START), 250 + 249 + 20)

    def test_gold_is_lost_when_a_refund_takes_spend_below_500_pounds(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("b", 1000, START)  # Gold at this point
        self.points.refunded("a")
        self.points.delivered("c", 1000, START)
        self.assertEqual(self.points.balance(START), 20 + 10)

    def test_orders_with_expired_points_still_count_towards_gold(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("b", 1000, after(400))
        self.assertEqual(self.points.balance(after(400)), 20)

    def test_orders_with_swapped_points_still_count_towards_gold(self):
        self.points.delivered("a", 50000, START)
        self.points.swap(START)
        self.points.delivered("b", 1000, START)
        self.assertEqual(self.points.balance(START), 20)

    def test_gold_doubles_the_points_for_full_pounds_only(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("b", 199, START)
        self.assertEqual(self.points.balance(START), 502)


class ExpiryTests(unittest.TestCase):
    def setUp(self):
        self.points = Points()
        self.points.delivered("a", 10000, START)

    def test_points_can_be_used_on_day_365(self):
        self.assertEqual(self.points.balance(after(365)), 100)
        self.assertEqual(self.points.swap(after(365)), 500)

    def test_points_cannot_be_used_on_day_366(self):
        self.assertEqual(self.points.balance(after(366)), 0)
        with self.assertRaises(PointsError):
            self.points.swap(after(366))



    def test_day_365_is_counted_in_days_across_a_leap_year(self):
        earned = date(2027, 6, 1)  # 29 February 2028 falls inside the year
        points = Points()
        points.delivered("a", 10000, earned)
        self.assertEqual(points.balance(date(2028, 5, 31)), 100)
        self.assertEqual(points.balance(date(2028, 6, 1)), 0)


class SwapTests(unittest.TestCase):
    def setUp(self):
        self.points = Points()

    def test_every_full_100_points_is_swapped_at_once(self):
        self.points.delivered("a", 25000, START)
        self.assertEqual(self.points.swap(START), 1000)

    def test_left_over_points_are_kept(self):
        self.points.delivered("a", 25000, START)
        self.points.swap(START)
        self.assertEqual(self.points.balance(START), 50)

    def test_oldest_points_are_used_first(self):
        self.points.delivered("old", 8000, START)
        self.points.delivered("new", 8000, after(100))
        self.points.swap(after(100))
        # The 60 left must be from the newer order, so they outlive the older one.
        self.assertEqual(self.points.balance(after(366)), 60)

    def test_fewer_than_100_points_is_refused_with_message(self):
        self.points.delivered("a", 9900, START)
        with self.assertRaisesRegex(PointsError, "^You need 100 points$"):
            self.points.swap(START)
        self.assertEqual(self.points.balance(START), 99)



    def test_swap_does_not_use_up_expired_points(self):
        self.points.delivered("expired", 10000, START)
        self.points.delivered("valid", 15000, after(200))
        self.assertEqual(self.points.swap(after(366)), 500)
        self.assertEqual(self.points.balance(after(366)), 50)


class RefundTests(unittest.TestCase):
    def setUp(self):
        self.points = Points()

    def test_refund_takes_away_that_orders_points_only(self):
        self.points.delivered("a", 3000, START)
        self.points.delivered("b", 4000, START)
        self.points.refunded("a")
        self.assertEqual(self.points.balance(START), 40)

    def test_refund_after_swap_does_not_touch_other_orders_points(self):
        self.points.delivered("a", 8000, START)
        self.points.delivered("b", 8000, START)
        self.points.swap(START)  # uses all 80 from a and 20 from b
        self.points.refunded("a")
        self.assertEqual(self.points.balance(START), 60)



    def test_refund_takes_away_what_is_left_of_a_partly_used_order(self):
        self.points.delivered("a", 15000, START)
        self.points.swap(START)  # 50 of the 150 left
        self.points.refunded("a")
        self.assertEqual(self.points.balance(START), 0)

    def test_refunding_an_expired_order_does_not_touch_other_points(self):
        self.points.delivered("expired", 3000, START)
        self.points.delivered("valid", 4000, after(200))
        self.points.refunded("expired")
        self.assertEqual(self.points.balance(after(366)), 40)


class RepeatTests(unittest.TestCase):
    def setUp(self):
        self.points = Points()

    def test_delivering_twice_has_no_extra_effect(self):
        self.points.delivered("a", 3000, START)
        self.points.delivered("a", 3000, START)
        self.assertEqual(self.points.balance(START), 30)

    def test_refunding_twice_has_no_extra_effect(self):
        self.points.delivered("a", 3000, START)
        self.points.delivered("b", 4000, START)
        self.points.refunded("a")
        self.points.refunded("a")
        self.assertEqual(self.points.balance(START), 40)



    def test_redelivery_does_not_give_back_swapped_points(self):
        self.points.delivered("a", 15000, START)
        self.points.swap(START)
        self.points.delivered("a", 15000, START)
        self.assertEqual(self.points.balance(START), 50)

    def test_redelivery_does_not_give_back_refunded_points(self):
        self.points.delivered("a", 3000, START)
        self.points.refunded("a")
        self.points.delivered("a", 3000, START)
        self.assertEqual(self.points.balance(START), 0)

    def test_redelivery_does_not_extend_expiry(self):
        self.points.delivered("a", 3000, START)
        self.points.delivered("a", 3000, after(100))
        self.assertEqual(self.points.balance(after(366)), 0)

    def test_redelivery_of_the_order_that_reached_gold_does_not_double_it(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("a", 50000, START)
        self.assertEqual(self.points.balance(START), 500)

    def test_refunding_twice_does_not_lower_spend_twice(self):
        self.points.delivered("a", 50000, START)
        self.points.delivered("b", 1000, START)
        self.points.refunded("b")
        self.points.refunded("b")
        self.points.delivered("c", 1000, START)  # still Gold on a's £500
        self.assertEqual(self.points.balance(START), 520)


if __name__ == "__main__":
    unittest.main()

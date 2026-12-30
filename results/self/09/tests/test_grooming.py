import unittest
from datetime import datetime, timedelta

from shop.grooming import BookingError, Diary

NOW = datetime(2030, 3, 1, 9, 0)
BASE = NOW + timedelta(days=3)

TOO_SOON_OR_LATE = "Choose a time from 2 hours to 14 days ahead"
TAKEN = "This slot has just been taken"
LIMIT = "You already have 3 bookings"

MINUTE = timedelta(minutes=1)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)


class GroomingTestCase(unittest.TestCase):
    def setUp(self):
        self.diary = Diary()

    def book(self, start, customer="ann", large=False, now=NOW):
        return self.diary.book(customer, start, now, large=large)

    def snapshot(self):
        return [dict(b) for b in self.diary.bookings]

    def assertRefused(self, message, action, *args, **kwargs):
        """The action fails with this message and leaves the diary as it was."""
        before = self.snapshot()
        with self.assertRaises(BookingError) as caught:
            action(*args, **kwargs)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.snapshot(), before)


class SlotAndWindowTests(GroomingTestCase):
    """AC1"""

    def test_booking_exactly_2_hours_ahead_is_accepted(self):
        booking = self.book(NOW + 2 * HOUR)
        self.assertIn(booking, self.diary.bookings)

    def test_booking_just_under_2_hours_ahead_is_refused(self):
        self.assertRefused(TOO_SOON_OR_LATE, self.book, NOW + 2 * HOUR - MINUTE)

    def test_booking_exactly_14_days_ahead_is_accepted(self):
        booking = self.book(NOW + 14 * DAY)
        self.assertIn(booking, self.diary.bookings)

    def test_booking_just_over_14_days_ahead_is_refused(self):
        self.assertRefused(TOO_SOON_OR_LATE, self.book, NOW + 14 * DAY + MINUTE)

    def test_booking_in_the_past_is_refused(self):
        self.assertRefused(TOO_SOON_OR_LATE, self.book, NOW - DAY)

    def test_slot_is_60_minutes_for_a_pet_that_is_not_large(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE + 59 * MINUTE, "bob")
        self.book(BASE + 60 * MINUTE, "bob")

    def test_slot_is_90_minutes_for_a_large_pet(self):
        self.book(BASE, large=True)
        self.assertRefused(TAKEN, self.book, BASE + 89 * MINUTE, "bob")
        self.book(BASE + 90 * MINUTE, "bob")


class OverlapTests(GroomingTestCase):
    """AC2"""

    def test_same_start_time_is_refused(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE, "bob")

    def test_same_customer_cannot_overlap_their_own_booking(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE + 30 * MINUTE)

    def test_booking_that_runs_into_a_later_one_is_refused(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE - 59 * MINUTE, "bob")

    def test_large_booking_that_runs_into_a_later_one_is_refused(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE - 89 * MINUTE, "bob", large=True)

    def test_short_booking_inside_a_large_one_is_refused(self):
        self.book(BASE, large=True)
        self.assertRefused(TAKEN, self.book, BASE + 15 * MINUTE, "bob")

    def test_booking_may_end_exactly_when_another_starts(self):
        self.book(BASE)
        self.book(BASE - 60 * MINUTE, "bob")
        self.book(BASE - 150 * MINUTE, "cat", large=True)
        self.assertEqual(len(self.diary.bookings), 3)


    def test_clash_with_any_booking_in_the_diary_is_refused(self):
        for i in range(3):
            self.book(BASE + i * DAY, f"customer{i}")
        for i in range(3):
            with self.subTest(booking=i):
                self.assertRefused(TAKEN, self.book, BASE + i * DAY, "dan")

    def test_large_booking_that_surrounds_a_short_one_is_refused(self):
        self.book(BASE)
        self.assertRefused(TAKEN, self.book, BASE - 15 * MINUTE, "bob", large=True)


class LimitTests(GroomingTestCase):
    """AC3"""

    def fill(self, customer="ann"):
        return [self.book(BASE + i * DAY, customer) for i in range(3)]

    def test_third_booking_is_accepted(self):
        self.fill()
        self.assertEqual(len(self.diary.bookings), 3)

    def test_fourth_booking_is_refused(self):
        self.fill()
        self.assertRefused(LIMIT, self.book, BASE + 5 * DAY)

    def test_limit_is_per_customer(self):
        self.fill()
        self.book(BASE + 5 * DAY, "bob")

    def test_bookings_that_have_started_do_not_count(self):
        self.fill()
        later = BASE + MINUTE
        self.book(BASE + 5 * DAY, now=later)

    def test_booking_starting_right_now_has_started_and_does_not_count(self):
        self.fill()
        self.book(BASE + 5 * DAY, now=BASE)

    def test_booking_starting_in_a_minute_still_counts(self):
        self.fill()
        self.assertRefused(LIMIT, self.book, BASE + 5 * DAY, now=BASE - MINUTE)

    def test_cancelled_bookings_do_not_count(self):
        first = self.fill()[0]
        self.diary.cancel(first, NOW)
        self.book(BASE + 5 * DAY)


class MoveTests(GroomingTestCase):
    """AC4"""

    def test_move_changes_the_time(self):
        booking = self.book(BASE)
        self.diary.move(booking, BASE + DAY, NOW)
        self.assertEqual(booking["start"], BASE + DAY)
        self.assertEqual(len(self.diary.bookings), 1)

    def test_move_frees_the_old_slot(self):
        booking = self.book(BASE)
        self.diary.move(booking, BASE + DAY, NOW)
        self.book(BASE, "bob")

    def test_move_to_a_time_overlapping_itself_is_allowed(self):
        booking = self.book(BASE)
        self.diary.move(booking, BASE + 30 * MINUTE, NOW)
        self.assertEqual(booking["start"], BASE + 30 * MINUTE)

    def test_move_of_one_of_3_bookings_is_allowed(self):
        booking = self.book(BASE)
        self.book(BASE + DAY)
        self.book(BASE + 2 * DAY)
        self.diary.move(booking, BASE + 5 * DAY, NOW)
        self.assertEqual(booking["start"], BASE + 5 * DAY)

    def test_move_under_2_hours_ahead_is_refused(self):
        booking = self.book(BASE)
        self.assertRefused(
            TOO_SOON_OR_LATE, self.diary.move, booking, NOW + 2 * HOUR - MINUTE, NOW)

    def test_move_over_14_days_ahead_is_refused(self):
        booking = self.book(BASE)
        self.assertRefused(
            TOO_SOON_OR_LATE, self.diary.move, booking, NOW + 14 * DAY + MINUTE, NOW)

    def test_move_onto_another_booking_is_refused(self):
        booking = self.book(BASE)
        self.book(BASE + DAY, "bob")
        self.assertRefused(TAKEN, self.diary.move, booking, BASE + DAY, NOW)

    def test_moved_large_booking_still_takes_90_minutes(self):
        booking = self.book(BASE, large=True)
        self.book(BASE + DAY, "bob")
        self.assertRefused(
            TAKEN, self.diary.move, booking, BASE + DAY - 89 * MINUTE, NOW)

    def test_move_that_would_give_a_4th_upcoming_booking_is_refused(self):
        started = self.book(NOW + 3 * HOUR)
        later = NOW + 5 * HOUR
        for i in range(3):
            self.book(BASE + i * DAY, now=later)
        self.assertRefused(LIMIT, self.diary.move, started, BASE + 5 * DAY, later)


    def test_move_to_exactly_2_hours_or_14_days_ahead_is_allowed(self):
        booking = self.book(BASE)
        for start in (NOW + 2 * HOUR, NOW + 14 * DAY):
            with self.subTest(start=start):
                self.diary.move(booking, start, NOW)
                self.assertEqual(booking["start"], start)

    def test_move_to_just_before_or_after_another_booking_is_allowed(self):
        self.book(BASE, "bob")
        booking = self.book(BASE + DAY)
        for start in (BASE - 60 * MINUTE, BASE + 60 * MINUTE):
            with self.subTest(start=start):
                self.diary.move(booking, start, NOW)
                self.assertEqual(booking["start"], start)

    def test_move_onto_any_other_booking_is_refused(self):
        booking = self.book(BASE)
        self.book(BASE + DAY, "bob")
        self.book(BASE + 2 * DAY, "cat")
        self.assertRefused(TAKEN, self.diary.move, booking, BASE + 2 * DAY, NOW)

    def test_large_booking_is_still_90_minutes_after_a_move(self):
        booking = self.book(BASE, large=True)
        self.diary.move(booking, BASE + DAY, NOW)
        self.assertRefused(TAKEN, self.book, BASE + DAY + 89 * MINUTE, "bob")


class FeeTests(GroomingTestCase):
    """AC5"""

    def test_cancel_exactly_24_hours_before_is_free(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.cancel(booking, BASE - DAY), 0)

    def test_cancel_more_than_24_hours_before_is_free(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.cancel(booking, NOW), 0)

    def test_cancel_later_than_24_hours_before_costs_10_pounds(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.cancel(booking, BASE - DAY + MINUTE), 1000)

    def test_move_exactly_24_hours_before_is_free(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.move(booking, BASE + DAY, BASE - DAY), 0)

    def test_move_later_than_24_hours_before_costs_10_pounds(self):
        booking = self.book(BASE)
        fee = self.diary.move(booking, BASE + 5 * DAY, BASE - DAY + MINUTE)
        self.assertEqual(fee, 1000)

    def test_cancelled_slot_can_be_booked_again(self):
        booking = self.book(BASE)
        self.diary.cancel(booking, NOW)
        self.book(BASE, "bob")
        self.assertEqual([b["customer"] for b in self.diary.bookings], ["bob"])

    def test_cancel_removes_only_the_given_booking(self):
        first = self.book(BASE)
        second = self.book(BASE + DAY)
        third = self.book(BASE + 2 * DAY)
        other = self.book(BASE + 3 * DAY, "bob")
        self.diary.cancel(second, NOW)
        self.assertEqual(self.diary.bookings, [first, third, other])

    def test_move_to_within_24_hours_is_free_if_made_early_enough(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.move(booking, NOW + 3 * HOUR, NOW), 0)

    def test_cancel_long_after_the_start_costs_10_pounds(self):
        booking = self.book(BASE)
        self.assertEqual(self.diary.cancel(booking, BASE + 2 * DAY), 1000)


if __name__ == "__main__":
    unittest.main()

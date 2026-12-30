"""Tests for REQ-09: Grooming bookings (shop/grooming.py)."""

import unittest
from datetime import datetime, timedelta

from shop.grooming import BookingError, Diary

NOW = datetime(2030, 3, 1, 9, 0)
MINUTE = timedelta(minutes=1)
SECOND = timedelta(seconds=1)

WINDOW = "Choose a time from 2 hours to 14 days ahead"
TAKEN = "This slot has just been taken"
LIMIT = "You already have 3 bookings"


def ahead(**kwargs):
    return NOW + timedelta(**kwargs)


class GroomingTestCase(unittest.TestCase):
    def setUp(self):
        self.diary = Diary()

    def book(self, start, customer="amy", large=False, now=NOW):
        return self.diary.book(customer, start, now, large=large)

    def assertRefused(self, message, action, *args, **kwargs):
        """The action raises the message and leaves the diary as it was."""
        before = [dict(b) for b in self.diary.bookings]
        with self.assertRaises(BookingError) as caught:
            action(*args, **kwargs)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.diary.bookings, before)


class SlotLengthAndWindowTests(GroomingTestCase):
    """AC1"""

    def test_slot_lasts_60_minutes_for_a_pet_that_is_not_large(self):
        start = ahead(days=1)
        self.book(start)
        self.assertRefused(TAKEN, self.book, start + 59 * MINUTE, "ben")
        self.book(start + 60 * MINUTE, "ben")

    def test_slot_lasts_90_minutes_for_a_large_pet(self):
        start = ahead(days=1)
        self.book(start, large=True)
        self.assertRefused(TAKEN, self.book, start + 89 * MINUTE, "ben")
        self.book(start + 90 * MINUTE, "ben")

    def test_can_book_exactly_2_hours_ahead(self):
        booking = self.book(ahead(hours=2))
        self.assertIn(booking, self.diary.bookings)

    def test_cannot_book_less_than_2_hours_ahead(self):
        self.assertRefused(WINDOW, self.book, ahead(hours=2) - SECOND)

    def test_cannot_book_a_time_in_the_past(self):
        self.assertRefused(WINDOW, self.book, ahead(days=-1))

    def test_can_book_exactly_14_days_ahead(self):
        booking = self.book(ahead(days=14))
        self.assertIn(booking, self.diary.bookings)

    def test_cannot_book_more_than_14_days_ahead(self):
        self.assertRefused(WINDOW, self.book, ahead(days=14) + SECOND)


class OneTableTests(GroomingTestCase):
    """AC2"""

    def setUp(self):
        super().setUp()
        self.start = ahead(days=1)
        self.book(self.start)

    def test_cannot_book_the_same_time_as_another_booking(self):
        self.assertRefused(TAKEN, self.book, self.start, "ben")

    def test_cannot_start_before_and_run_into_another_booking(self):
        self.assertRefused(TAKEN, self.book, self.start - 59 * MINUTE, "ben")

    def test_large_pet_slot_cannot_run_into_a_later_booking(self):
        self.assertRefused(
            TAKEN, self.book, self.start - 89 * MINUTE, "ben", large=True
        )

    def test_large_pet_slot_cannot_surround_another_booking(self):
        self.assertRefused(
            TAKEN, self.book, self.start - 15 * MINUTE, "ben", large=True
        )

    def test_can_start_exactly_when_another_booking_ends(self):
        self.book(self.start + 60 * MINUTE, "ben")
        self.assertEqual(len(self.diary.bookings), 2)

    def test_can_end_exactly_when_another_booking_starts(self):
        self.book(self.start - 60 * MINUTE, "ben")
        self.book(self.start - 150 * MINUTE, "cat", large=True)
        self.assertEqual(len(self.diary.bookings), 3)


class BookingLimitTests(GroomingTestCase):
    """AC3"""

    def setUp(self):
        super().setUp()
        self.first = self.book(ahead(days=1))
        self.book(ahead(days=2))

    def test_customer_can_have_3_upcoming_bookings(self):
        self.book(ahead(days=3))
        self.assertEqual(len(self.diary.bookings), 3)

    def test_fourth_upcoming_booking_is_refused(self):
        self.book(ahead(days=3))
        self.assertRefused(LIMIT, self.book, ahead(days=4))

    def test_limit_is_per_customer(self):
        self.book(ahead(days=3))
        self.book(ahead(days=4), "ben")
        self.assertEqual(len(self.diary.bookings), 4)

    def test_bookings_that_have_started_do_not_count(self):
        self.book(ahead(days=3))
        later = self.first["start"] + MINUTE
        self.book(ahead(days=4), now=later)
        self.assertEqual(len(self.diary.bookings), 4)

    def test_booking_starting_right_now_has_started_and_does_not_count(self):
        self.book(ahead(days=3))
        self.book(ahead(days=4), now=self.first["start"])
        self.assertEqual(len(self.diary.bookings), 4)

    def test_cancelling_frees_a_place_under_the_limit(self):
        self.book(ahead(days=3))
        self.diary.cancel(self.first, NOW)
        self.book(ahead(days=4))
        self.assertEqual(len(self.diary.bookings), 3)


class MoveTests(GroomingTestCase):
    """AC4"""

    def setUp(self):
        super().setUp()
        self.start = ahead(days=3)
        self.booking = self.book(self.start)

    def assertMoveRefused(self, message, start):
        self.assertRefused(message, self.diary.move, self.booking, start, NOW)
        self.assertEqual(self.booking["start"], self.start)

    def test_move_changes_the_time_of_the_booking(self):
        self.diary.move(self.booking, ahead(days=5), NOW)
        self.assertEqual(self.booking["start"], ahead(days=5))
        self.assertEqual(self.diary.bookings, [self.booking])

    def test_move_frees_the_old_slot(self):
        self.diary.move(self.booking, ahead(days=5), NOW)
        self.book(self.start, "ben")
        self.assertEqual(len(self.diary.bookings), 2)

    def test_can_move_to_exactly_2_hours_or_14_days_ahead(self):
        for start in (ahead(hours=2), ahead(days=14)):
            with self.subTest(start=start):
                self.diary.move(self.booking, start, NOW)
                self.assertEqual(self.booking["start"], start)

    def test_move_outside_the_window_is_refused_and_booking_stays(self):
        for start in (ahead(hours=2) - SECOND, ahead(days=14) + SECOND):
            with self.subTest(start=start):
                self.assertMoveRefused(WINDOW, start)

    def test_move_onto_another_booking_is_refused_and_booking_stays(self):
        self.book(ahead(days=5), "ben")
        self.assertMoveRefused(TAKEN, ahead(days=5) + 30 * MINUTE)

    def test_moved_large_booking_still_needs_90_minutes(self):
        large = self.book(ahead(days=4), "ben", large=True)
        self.assertRefused(
            TAKEN, self.diary.move, large, self.start - 89 * MINUTE, NOW
        )
        self.diary.move(large, self.start - 90 * MINUTE, NOW)
        self.assertEqual(large["start"], self.start - 90 * MINUTE)

    def test_move_does_not_clash_with_itself(self):
        self.diary.move(self.booking, self.start + 30 * MINUTE, NOW)
        self.assertEqual(self.booking["start"], self.start + 30 * MINUTE)

    def test_moved_booking_does_not_count_towards_its_own_limit(self):
        self.book(ahead(days=4))
        self.book(ahead(days=5))
        self.diary.move(self.booking, ahead(days=6), NOW)
        self.assertEqual(self.booking["start"], ahead(days=6))

    def test_move_that_would_make_a_fourth_upcoming_booking_is_refused(self):
        # Once the first booking has started, three more can be made.
        # Moving the started one into the future would then make four.
        now = self.start
        for day in (4, 5, 6):
            self.book(ahead(days=day), now=now)
        self.assertRefused(LIMIT, self.diary.move, self.booking, ahead(days=7), now)
        self.assertEqual(self.booking["start"], self.start)


class FeeAndCancelTests(GroomingTestCase):
    """AC5"""

    def setUp(self):
        super().setUp()
        self.start = ahead(days=3)
        self.booking = self.book(self.start)

    # (time left before the booking starts, fee in pence)
    CASES = (
        (timedelta(hours=48), 0),
        (timedelta(hours=24), 0),
        (timedelta(hours=24) - SECOND, 1000),
        (timedelta(hours=1), 1000),
    )

    def test_cancel_fee_is_free_from_24_hours_and_10_pounds_after(self):
        for notice, fee in self.CASES:
            with self.subTest(notice=notice):
                self.setUp()
                self.assertEqual(
                    self.diary.cancel(self.booking, self.start - notice), fee
                )

    def test_move_fee_depends_on_notice_before_the_old_time(self):
        for notice, fee in self.CASES:
            with self.subTest(notice=notice):
                self.setUp()
                # The new time is days away, so only the old time can cost £10.
                self.assertEqual(
                    self.diary.move(
                        self.booking, ahead(days=10), self.start - notice
                    ),
                    fee,
                )

    def test_cancel_removes_only_that_booking(self):
        other = self.book(ahead(days=4), "ben")
        self.diary.cancel(self.booking, NOW)
        self.assertEqual(self.diary.bookings, [other])

    def test_cancelled_slot_can_be_booked_again(self):
        self.diary.cancel(self.booking, NOW)
        again = self.book(self.start, "ben")
        self.assertEqual(self.diary.bookings, [again])

    def test_late_cancelled_slot_can_be_booked_again(self):
        now = self.start - timedelta(hours=3)
        self.diary.cancel(self.booking, now)
        again = self.book(self.start, "ben", now=now)
        self.assertEqual(self.diary.bookings, [again])


if __name__ == "__main__":
    unittest.main()

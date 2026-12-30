"""Tests for REQ-09: Grooming bookings."""
import unittest
from datetime import datetime, timedelta

from shop.grooming import BookingError, Diary

NOW = datetime(2030, 3, 1, 9, 0)
MINUTE = timedelta(minutes=1)
SECOND = timedelta(seconds=1)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)

# A start time well inside the booking window and well over 24 hours away.
START = NOW + 3 * DAY

OUT_OF_RANGE = "Choose a time from 2 hours to 14 days ahead"
TAKEN = "This slot has just been taken"
LIMIT = "You already have 3 bookings"


class GroomingTestCase(unittest.TestCase):
    def setUp(self):
        self.diary = Diary()

    def assertRefused(self, message, action, *args, **kwargs):
        """The action raises BookingError with this message and changes nothing."""
        before = [dict(b) for b in self.diary.bookings]
        with self.assertRaises(BookingError) as caught:
            action(*args, **kwargs)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.diary.bookings, before)

    def book_three(self, customer="Sam"):
        return [
            self.diary.book(customer, START + n * DAY, NOW) for n in range(3)
        ]


class AC1SlotLengthAndWindowTests(GroomingTestCase):
    def test_normal_slot_lasts_60_minutes(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(TAKEN, self.diary.book, "Alex", START + 59 * MINUTE, NOW)
        self.diary.book("Alex", START + 60 * MINUTE, NOW)
        self.assertEqual(len(self.diary.bookings), 2)

    def test_large_pet_slot_lasts_90_minutes(self):
        self.diary.book("Sam", START, NOW, large=True)
        self.assertRefused(TAKEN, self.diary.book, "Alex", START + 89 * MINUTE, NOW)
        self.diary.book("Alex", START + 90 * MINUTE, NOW)
        self.assertEqual(len(self.diary.bookings), 2)

    def test_booking_exactly_2_hours_ahead_is_accepted(self):
        booking = self.diary.book("Sam", NOW + 2 * HOUR, NOW)
        self.assertEqual(self.diary.bookings, [booking])

    def test_booking_just_under_2_hours_ahead_is_refused(self):
        self.assertRefused(
            OUT_OF_RANGE, self.diary.book, "Sam", NOW + 2 * HOUR - SECOND, NOW
        )

    def test_booking_in_the_past_is_refused(self):
        self.assertRefused(OUT_OF_RANGE, self.diary.book, "Sam", NOW - DAY, NOW)

    def test_booking_exactly_14_days_ahead_is_accepted(self):
        booking = self.diary.book("Sam", NOW + 14 * DAY, NOW)
        self.assertEqual(self.diary.bookings, [booking])

    def test_booking_just_over_14_days_ahead_is_refused(self):
        self.assertRefused(
            OUT_OF_RANGE, self.diary.book, "Sam", NOW + 14 * DAY + SECOND, NOW
        )

    def test_large_booking_exactly_2_hours_ahead_is_accepted(self):
        booking = self.diary.book("Sam", NOW + 2 * HOUR, NOW, large=True)
        self.assertEqual(self.diary.bookings, [booking])

    def test_large_booking_just_under_2_hours_ahead_is_refused(self):
        self.assertRefused(
            OUT_OF_RANGE, self.diary.book,
            "Sam", NOW + 2 * HOUR - SECOND, NOW, large=True,
        )

    def test_large_booking_exactly_14_days_ahead_is_accepted(self):
        # The window limits the start time; the slot may end beyond 14 days.
        booking = self.diary.book("Sam", NOW + 14 * DAY, NOW, large=True)
        self.assertEqual(self.diary.bookings, [booking])

    def test_large_booking_just_over_14_days_ahead_is_refused(self):
        self.assertRefused(
            OUT_OF_RANGE, self.diary.book,
            "Sam", NOW + 14 * DAY + SECOND, NOW, large=True,
        )


class AC2OneTableTests(GroomingTestCase):
    def test_same_start_time_is_refused(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(TAKEN, self.diary.book, "Alex", START, NOW)

    def test_same_customer_cannot_overlap_their_own_booking(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(TAKEN, self.diary.book, "Sam", START, NOW)

    def test_booking_that_runs_into_a_later_one_is_refused(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(TAKEN, self.diary.book, "Alex", START - 59 * MINUTE, NOW)

    def test_large_booking_that_runs_into_a_later_one_is_refused(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(
            TAKEN, self.diary.book, "Alex", START - 89 * MINUTE, NOW, large=True
        )

    def test_large_booking_that_surrounds_a_normal_one_is_refused(self):
        self.diary.book("Sam", START, NOW)
        self.assertRefused(
            TAKEN, self.diary.book, "Alex", START - 15 * MINUTE, NOW, large=True
        )

    def test_booking_may_end_exactly_when_another_starts(self):
        self.diary.book("Sam", START, NOW)
        self.diary.book("Alex", START - 60 * MINUTE, NOW)
        self.assertEqual(len(self.diary.bookings), 2)

    def test_large_booking_may_end_exactly_when_another_starts(self):
        self.diary.book("Sam", START, NOW)
        self.diary.book("Alex", START - 90 * MINUTE, NOW, large=True)
        self.assertEqual(len(self.diary.bookings), 2)

    def test_overlap_with_first_middle_or_last_booking_is_refused(self):
        starts = [START, START + DAY, START + 2 * DAY]
        for customer, start in zip(["Sam", "Alex", "Jo"], starts):
            self.diary.book(customer, start, NOW)
        for position, start in zip(["first", "middle", "last"], starts):
            with self.subTest(position):
                self.assertRefused(
                    TAKEN, self.diary.book, "Kim", start + 30 * MINUTE, NOW
                )


class AC3BookingLimitTests(GroomingTestCase):
    def test_third_booking_is_accepted(self):
        self.book_three()
        self.assertEqual(len(self.diary.bookings), 3)

    def test_fourth_booking_is_refused(self):
        self.book_three()
        self.assertRefused(LIMIT, self.diary.book, "Sam", START + 3 * DAY, NOW)

    def test_limit_applies_to_each_customer_separately(self):
        self.book_three("Sam")
        self.diary.book("Alex", START + 3 * DAY, NOW)
        self.assertEqual(len(self.diary.bookings), 4)

    def test_started_bookings_do_not_count_towards_limit(self):
        first = self.book_three()[0]
        later = first["start"] + MINUTE
        self.diary.book("Sam", START + 3 * DAY, later)
        self.assertEqual(len(self.diary.bookings), 4)

    def test_booking_starting_right_now_does_not_count_towards_limit(self):
        first = self.book_three()[0]
        self.diary.book("Sam", START + 3 * DAY, first["start"])
        self.assertEqual(len(self.diary.bookings), 4)

    def test_booking_about_to_start_still_counts_towards_limit(self):
        first = self.book_three()[0]
        self.assertRefused(
            LIMIT, self.diary.book, "Sam", START + 3 * DAY, first["start"] - SECOND
        )

    def test_cancelling_frees_a_place_under_the_limit(self):
        first = self.book_three()[0]
        self.diary.cancel(first, NOW)
        self.diary.book("Sam", START + 3 * DAY, NOW)
        self.assertEqual(len(self.diary.bookings), 3)


class AC4MoveTests(GroomingTestCase):
    def test_move_changes_the_start_time(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, START + DAY, NOW)
        self.assertEqual(booking["start"], START + DAY)
        self.assertEqual(self.diary.bookings, [booking])

    def test_move_frees_the_old_time(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, START + DAY, NOW)
        self.diary.book("Alex", START, NOW)
        self.assertEqual(len(self.diary.bookings), 2)

    def test_move_takes_the_new_time(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, START + DAY, NOW)
        self.assertRefused(TAKEN, self.diary.book, "Alex", START + DAY, NOW)

    def test_move_to_exactly_2_hours_ahead_is_accepted(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, NOW + 2 * HOUR, NOW)
        self.assertEqual(booking["start"], NOW + 2 * HOUR)

    def test_move_to_exactly_14_days_ahead_is_accepted(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, NOW + 14 * DAY, NOW)
        self.assertEqual(booking["start"], NOW + 14 * DAY)

    def test_move_to_under_2_hours_ahead_is_refused(self):
        booking = self.diary.book("Sam", START, NOW)
        self.assertRefused(
            OUT_OF_RANGE, self.diary.move, booking, NOW + 2 * HOUR - SECOND, NOW
        )
        self.assertEqual(booking["start"], START)

    def test_move_to_over_14_days_ahead_is_refused(self):
        booking = self.diary.book("Sam", START, NOW)
        self.assertRefused(
            OUT_OF_RANGE, self.diary.move, booking, NOW + 14 * DAY + SECOND, NOW
        )
        self.assertEqual(booking["start"], START)

    def test_move_onto_another_booking_is_refused(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.book("Alex", START + DAY, NOW)
        self.assertRefused(TAKEN, self.diary.move, booking, START + DAY, NOW)
        self.assertEqual(booking["start"], START)

    def test_moved_large_booking_keeps_its_90_minute_length(self):
        booking = self.diary.book("Sam", START, NOW, large=True)
        self.diary.book("Alex", START + DAY, NOW)
        self.assertRefused(
            TAKEN, self.diary.move, booking, START + DAY - 89 * MINUTE, NOW
        )
        self.diary.move(booking, START + DAY - 90 * MINUTE, NOW)
        self.assertEqual(booking["start"], START + DAY - 90 * MINUTE)

    def test_move_does_not_clash_with_itself(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.move(booking, START + 30 * MINUTE, NOW)
        self.assertEqual(booking["start"], START + 30 * MINUTE)

    def test_move_does_not_count_towards_its_own_limit(self):
        first = self.book_three()[0]
        self.diary.move(first, START + 3 * DAY, NOW)
        self.assertEqual(first["start"], START + 3 * DAY)

    def test_moving_a_started_booking_cannot_exceed_the_limit(self):
        old = self.diary.book("Sam", NOW + 2 * HOUR, NOW)
        later = old["start"] + MINUTE
        for n in range(3):
            self.diary.book("Sam", START + n * DAY, later)
        self.assertRefused(LIMIT, self.diary.move, old, START + 3 * DAY, later)
        self.assertEqual(old["start"], NOW + 2 * HOUR)

    def test_moving_a_later_booking_changes_only_that_booking(self):
        sam = self.diary.book("Sam", START, NOW)
        alex = self.diary.book("Alex", START + DAY, NOW)
        self.diary.move(alex, START + DAY + 30 * MINUTE, NOW)
        self.assertEqual(alex["start"], START + DAY + 30 * MINUTE)
        self.assertEqual(sam["start"], START)
        self.assertEqual(self.diary.bookings, [sam, alex])

    def test_move_onto_the_customers_other_booking_is_refused(self):
        self.diary.book("Sam", START, NOW)
        second = self.diary.book("Sam", START + DAY, NOW)
        self.assertRefused(TAKEN, self.diary.move, second, START, NOW)
        self.assertEqual(second["start"], START + DAY)

    def test_large_booking_still_blocks_90_minutes_after_being_moved(self):
        booking = self.diary.book("Sam", START, NOW, large=True)
        self.diary.move(booking, START + DAY, NOW)
        self.assertRefused(
            TAKEN, self.diary.book, "Alex", START + DAY + 89 * MINUTE, NOW
        )
        self.diary.book("Alex", START + DAY + 90 * MINUTE, NOW)
        self.assertEqual(len(self.diary.bookings), 2)


class AC5FeeAndCancellationTests(GroomingTestCase):
    def test_cancel_more_than_24_hours_before_is_free(self):
        booking = self.diary.book("Sam", START, NOW)
        self.assertEqual(self.diary.cancel(booking, NOW), 0)

    def test_cancel_exactly_24_hours_before_is_free(self):
        booking = self.diary.book("Sam", START, NOW)
        self.assertEqual(self.diary.cancel(booking, START - 24 * HOUR), 0)

    def test_cancel_just_under_24_hours_before_costs_10_pounds(self):
        booking = self.diary.book("Sam", START, NOW)
        fee = self.diary.cancel(booking, START - 24 * HOUR + SECOND)
        self.assertEqual(fee, 1000)

    def test_move_more_than_24_hours_before_is_free(self):
        booking = self.diary.book("Sam", START, NOW)
        self.assertEqual(self.diary.move(booking, START + DAY, NOW), 0)

    def test_move_exactly_24_hours_before_is_free(self):
        booking = self.diary.book("Sam", START, NOW)
        fee = self.diary.move(booking, START + DAY, START - 24 * HOUR)
        self.assertEqual(fee, 0)

    def test_move_just_under_24_hours_before_costs_10_pounds(self):
        booking = self.diary.book("Sam", START, NOW)
        fee = self.diary.move(booking, START + DAY, START - 24 * HOUR + SECOND)
        self.assertEqual(fee, 1000)

    def test_move_fee_depends_on_old_time_not_new_time(self):
        booking = self.diary.book("Sam", NOW + 3 * HOUR, NOW)
        self.assertEqual(self.diary.move(booking, START, NOW), 1000)

    def test_cancel_removes_only_that_booking(self):
        booking = self.diary.book("Sam", START, NOW)
        other = self.diary.book("Alex", START + DAY, NOW)
        self.diary.cancel(booking, NOW)
        self.assertEqual(self.diary.bookings, [other])

    def test_cancelled_slot_can_be_booked_again(self):
        booking = self.diary.book("Sam", START, NOW)
        self.diary.cancel(booking, NOW)
        again = self.diary.book("Alex", START, NOW)
        self.assertEqual(self.diary.bookings, [again])

    def test_late_cancelled_slot_can_be_booked_again(self):
        booking = self.diary.book("Sam", START, NOW)
        later = START - 3 * HOUR
        self.diary.cancel(booking, later)
        again = self.diary.book("Alex", START, later)
        self.assertEqual(self.diary.bookings, [again])

    def test_cancelling_a_middle_booking_keeps_the_others(self):
        sam = self.diary.book("Sam", START, NOW)
        alex = self.diary.book("Alex", START + DAY, NOW)
        jo = self.diary.book("Jo", START + 2 * DAY, NOW)
        self.diary.cancel(alex, NOW)
        self.assertEqual(self.diary.bookings, [sam, jo])
        again = self.diary.book("Kim", START + DAY, NOW)
        self.assertEqual(self.diary.bookings, [sam, jo, again])

    # REQ-09 may not settle whether a booking that has already started can be
    # cancelled or moved. The next two tests assume it is allowed, and that it
    # costs the late fee.

    def test_cancel_at_or_after_the_start_costs_10_pounds(self):
        for after in (timedelta(0), HOUR, 2 * DAY):
            with self.subTest(after_start=after):
                diary = Diary()
                booking = diary.book("Sam", START, NOW)
                self.assertEqual(diary.cancel(booking, START + after), 1000)

    def test_move_at_or_after_the_start_costs_10_pounds(self):
        for after in (timedelta(0), HOUR, 2 * DAY):
            with self.subTest(after_start=after):
                diary = Diary()
                booking = diary.book("Sam", START, NOW)
                now = START + after
                self.assertEqual(diary.move(booking, now + 3 * DAY, now), 1000)

    def test_late_cancel_of_a_large_booking_costs_10_pounds(self):
        booking = self.diary.book("Sam", START, NOW, large=True)
        self.assertEqual(self.diary.cancel(booking, START - 3 * HOUR), 1000)

    def test_late_move_of_a_large_booking_costs_10_pounds(self):
        booking = self.diary.book("Sam", START, NOW, large=True)
        fee = self.diary.move(booking, START + DAY, START - 3 * HOUR)
        self.assertEqual(fee, 1000)


if __name__ == "__main__":
    unittest.main()

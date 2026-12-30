"""Tests for REQ-05: Sign-in lock."""
import unittest
from datetime import datetime, timedelta

from shop.signin import Account

START = datetime(2026, 1, 1, 12, 0, 0)
SECOND = timedelta(seconds=1)
PASSWORD = "correct-horse"
WRONG = "guess"


def minutes(n):
    return timedelta(minutes=n)


class SignInTestCase(unittest.TestCase):
    def setUp(self):
        self.account = Account(PASSWORD)

    def right(self, now):
        return self.account.sign_in(PASSWORD, now)

    def wrong(self, now):
        return self.account.sign_in(WRONG, now)

    def fail_times(self, count, now):
        return [self.wrong(now) for _ in range(count)]

    def lock(self, now):
        """Give five wrong passwords at `now`, which must lock the account."""
        self.assertEqual(
            self.fail_times(5, now), ["wrong password"] * 4 + ["locked"]
        )

    def assert_locked_for(self, start, length):
        """The lock begun at `start` lasts exactly `length` (to the second)."""
        self.assertEqual(self.right(start + length - SECOND), "locked")
        self.assertEqual(self.wrong(start + length), "wrong password")


class TestAC1Basics(SignInTestCase):
    def test_right_password_returns_ok(self):
        self.assertEqual(self.right(START), "ok")

    def test_wrong_password_returns_wrong_password(self):
        self.assertEqual(self.wrong(START), "wrong password")

    def test_first_four_wrong_passwords_do_not_lock(self):
        self.assertEqual(self.fail_times(4, START), ["wrong password"] * 4)
        self.assertEqual(self.right(START), "ok")

    def test_fifth_wrong_password_in_a_row_returns_locked(self):
        self.lock(START)

    def test_five_different_wrong_passwords_lock_the_account(self):
        guesses = ["alpha", "bravo", "charlie", "delta", "echo"]
        results = [self.account.sign_in(guess, START) for guess in guesses]
        self.assertEqual(results, ["wrong password"] * 4 + ["locked"])

    def test_near_misses_of_the_password_are_wrong(self):
        near_misses = {
            "empty string": "",
            "prefix": PASSWORD[:-1],
            "different case": PASSWORD.upper(),
            "surrounding spaces": f" {PASSWORD} ",
            "extra trailing character": PASSWORD + "x",
        }
        for name, attempt in near_misses.items():
            with self.subTest(name):
                account = Account(PASSWORD)
                self.assertEqual(
                    account.sign_in(attempt, START), "wrong password"
                )

    def test_successful_sign_in_breaks_the_run_of_wrong_passwords(self):
        self.fail_times(4, START)
        self.assertEqual(self.right(START), "ok")
        self.assertEqual(self.fail_times(4, START), ["wrong password"] * 4)
        self.assertEqual(self.wrong(START), "locked")

    def test_lock_is_still_on_just_before_15_minutes(self):
        self.lock(START)
        self.assertEqual(self.right(START + minutes(15) - SECOND), "locked")

    def test_lock_has_ended_after_15_minutes(self):
        self.lock(START)
        self.assertEqual(self.right(START + minutes(15)), "ok")

    def test_lock_runs_from_the_fifth_wrong_password_not_the_first(self):
        for i in range(5):
            self.wrong(START + minutes(i))
        fifth = START + minutes(4)
        self.assertEqual(self.right(fifth + minutes(15) - SECOND), "locked")
        self.assertEqual(self.right(fifth + minutes(15)), "ok")


class TestAC2WhileLocked(SignInTestCase):
    def setUp(self):
        super().setUp()
        self.lock(START)

    def test_right_password_returns_locked(self):
        self.assertEqual(self.right(START + minutes(1)), "locked")

    def test_right_password_while_locked_does_not_end_the_lock(self):
        self.assertEqual(self.right(START + minutes(1)), "locked")
        self.assertEqual(self.right(START + minutes(2)), "locked")
        self.assertEqual(self.wrong(START + minutes(3)), "locked")

    def test_every_wrong_password_returns_locked(self):
        results = [self.wrong(START + minutes(i)) for i in range(1, 11)]
        self.assertEqual(results, ["locked"] * 10)

    def test_tries_while_locked_do_not_extend_the_lock(self):
        self.fail_times(10, START + minutes(14))
        self.assertEqual(self.right(START + minutes(15)), "ok")

    def test_wrong_passwords_while_locked_are_not_counted_afterwards(self):
        self.fail_times(4, START + minutes(14))
        self.assertEqual(
            self.fail_times(4, START + minutes(15)), ["wrong password"] * 4
        )

    def test_wrong_passwords_while_locked_do_not_lengthen_the_next_lock(self):
        self.fail_times(10, START + minutes(1))
        second = START + minutes(15)
        self.lock(second)
        self.assert_locked_for(second, minutes(30))

    def test_right_password_while_locked_does_not_reset_the_lock_length(self):
        self.right(START + minutes(1))
        second = START + minutes(15)
        self.lock(second)
        self.assert_locked_for(second, minutes(30))


class TestAC3CountAfterLock(SignInTestCase):
    def test_four_wrong_passwords_are_allowed_after_a_lock_ends(self):
        self.lock(START)
        end = START + minutes(15)
        self.assertEqual(self.fail_times(4, end), ["wrong password"] * 4)

    def test_fifth_wrong_password_after_a_lock_ends_locks_again(self):
        self.lock(START)
        self.lock(START + minutes(15))


class TestAC4LockLength(SignInTestCase):
    def test_each_lock_doubles_up_to_4_hours(self):
        now = START
        for number, length in enumerate([15, 30, 60, 120, 240, 240, 240], 1):
            with self.subTest(lock=number, minutes=length):
                self.lock(now)
                end = now + minutes(length)
                self.assertEqual(self.right(end - SECOND), "locked")
                now = end
        # The 7th lock must also have ended after 4 hours, not later.
        self.assertEqual(self.right(now), "ok")

    def test_sign_in_after_a_wrong_try_resets_the_lock_length(self):
        self.lock(START)
        end = START + minutes(15)
        self.assertEqual(self.wrong(end), "wrong password")
        self.assertEqual(self.right(end), "ok")
        self.lock(end)
        self.assert_locked_for(end, minutes(15))

    def test_long_wait_between_locks_does_not_reset_the_lock_length(self):
        self.lock(START)
        later = START + timedelta(days=7)
        self.lock(later)
        self.assert_locked_for(later, minutes(30))

    def test_successful_sign_in_resets_the_lock_length_to_15_minutes(self):
        self.lock(START)
        second = START + minutes(15)
        self.lock(second)
        end = second + minutes(30)
        self.assertEqual(self.right(end), "ok")
        self.lock(end)
        self.assert_locked_for(end, minutes(15))

    def test_lock_length_doubles_again_after_a_reset_by_sign_in(self):
        self.lock(START)
        self.assertEqual(self.right(START + minutes(15)), "ok")
        first = START + minutes(20)
        self.lock(first)
        second = first + minutes(15)
        self.lock(second)
        self.assert_locked_for(second, minutes(30))


class TestAC5OldWrongPasswords(SignInTestCase):
    def test_wrong_passwords_exactly_30_minutes_old_still_count(self):
        self.fail_times(4, START)
        self.assertEqual(self.wrong(START + minutes(30)), "locked")

    def test_wrong_passwords_more_than_30_minutes_old_do_not_count(self):
        self.fail_times(4, START)
        later = START + minutes(30) + SECOND
        self.assertEqual(self.wrong(later), "wrong password")
        # Only the try at `later` counts, so three more are still allowed.
        self.assertEqual(self.fail_times(3, later), ["wrong password"] * 3)
        self.assertEqual(self.wrong(later), "locked")

    def test_wrong_passwords_a_day_old_do_not_count(self):
        self.fail_times(4, START)
        self.assertEqual(
            self.wrong(START + timedelta(days=1)), "wrong password"
        )

    def test_age_is_measured_for_each_wrong_password_separately(self):
        for at in (0, 10, 20, 30):
            self.wrong(START + minutes(at))
        # At 40 minutes the try at 0 is too old; 10, 20, 30 and 40 count.
        self.assertEqual(self.wrong(START + minutes(40)), "wrong password")
        self.assertEqual(self.wrong(START + minutes(40)), "locked")

    def test_recent_tries_do_not_keep_old_ones_alive(self):
        results = [self.wrong(START + minutes(10 * i)) for i in range(12)]
        self.assertEqual(results, ["wrong password"] * 12)


class TestAC6ResetPassword(SignInTestCase):
    NEW = "battery-staple"

    def test_new_password_works_and_old_one_does_not(self):
        self.account.reset_password(self.NEW)
        self.assertEqual(self.account.sign_in(PASSWORD, START), "wrong password")
        self.assertEqual(self.account.sign_in(self.NEW, START), "ok")

    def test_reset_ends_a_lock(self):
        self.lock(START)
        self.account.reset_password(self.NEW)
        self.assertEqual(self.account.sign_in(self.NEW, START + SECOND), "ok")

    def test_reset_clears_the_count(self):
        self.fail_times(4, START)
        self.account.reset_password(self.NEW)
        self.assertEqual(self.fail_times(4, START), ["wrong password"] * 4)
        self.assertEqual(self.wrong(START), "locked")

    def test_reset_returns_the_lock_length_to_15_minutes(self):
        self.lock(START)
        second = START + minutes(15)
        self.lock(second)
        self.account.reset_password(self.NEW)
        # No successful sign-in here, so only the reset can shorten the lock.
        self.lock(second)
        self.assert_locked_for(second, minutes(15))

    def test_reset_after_a_wrong_try_returns_the_lock_length_to_15_minutes(self):
        self.lock(START)
        end = START + minutes(15)
        self.assertEqual(self.wrong(end), "wrong password")
        self.account.reset_password(self.NEW)
        self.lock(end)
        self.assert_locked_for(end, minutes(15))


if __name__ == "__main__":
    unittest.main()

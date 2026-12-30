"""Tests for REQ-05: Sign-in lock."""
import unittest
from datetime import datetime, timedelta

from shop.signin import Account

PASSWORD = "correct-horse"
WRONG = "battery-staple"
START = datetime(2026, 1, 1, 12, 0)
SECOND = timedelta(seconds=1)


def minutes(n):
    return timedelta(minutes=n)


class SignInTestCase(unittest.TestCase):
    def setUp(self):
        self.account = Account(PASSWORD)

    def wrong(self, now, times):
        """Try a wrong password `times` times at `now`; return the results."""
        return [self.account.sign_in(WRONG, now) for _ in range(times)]

    def lock(self, now):
        # Checking all five proves the account was not still locked.
        self.assertEqual(self.wrong(now, 5),
                         ["wrong password"] * 4 + ["locked"])

    def assert_locked_for(self, start, length):
        """The lock made at `start` holds until just before `start + length`."""
        self.assertEqual(
            self.account.sign_in(PASSWORD, start + length - SECOND), "locked")
        self.assertEqual(
            self.account.sign_in(PASSWORD, start + length), "ok")


class BasicSignInAndLockTests(SignInTestCase):  # AC1
    def test_right_password_returns_ok(self):
        self.assertEqual(self.account.sign_in(PASSWORD, START), "ok")

    def test_wrong_password_returns_wrong_password(self):
        self.assertEqual(self.account.sign_in(WRONG, START), "wrong password")

    def test_near_miss_passwords_are_wrong(self):
        for attempt in ("", PASSWORD[:-1], PASSWORD + "x", PASSWORD.upper(),
                        " " + PASSWORD, PASSWORD + " "):
            with self.subTest(attempt=attempt):
                self.assertEqual(
                    Account(PASSWORD).sign_in(attempt, START),
                    "wrong password")

    def test_fifth_wrong_password_in_a_row_returns_locked(self):
        self.assertEqual(self.wrong(START, 5),
                         ["wrong password"] * 4 + ["locked"])

    def test_first_lock_lasts_15_minutes(self):
        self.lock(START)
        self.assert_locked_for(START, minutes(15))

    def test_right_password_breaks_the_run_of_wrong_passwords(self):
        self.wrong(START, 4)
        self.assertEqual(self.account.sign_in(PASSWORD, START), "ok")
        self.assertEqual(self.wrong(START, 4), ["wrong password"] * 4)


class WhileLockedTests(SignInTestCase):  # AC2
    def test_every_try_while_locked_returns_locked(self):
        self.lock(START)
        for password in (PASSWORD, WRONG):
            with self.subTest(password=password):
                self.assertEqual(
                    self.account.sign_in(password, START + minutes(5)),
                    "locked")

    def test_tries_while_locked_do_not_extend_the_lock(self):
        self.lock(START)
        self.wrong(START + minutes(14), 10)
        self.assertEqual(
            self.account.sign_in(PASSWORD, START + minutes(15)), "ok")


    def test_wrong_tries_while_locked_are_not_counted_afterwards(self):
        self.lock(START)
        self.wrong(START + minutes(14), 4)
        self.assertEqual(self.wrong(START + minutes(15), 4),
                         ["wrong password"] * 4)

    def test_tries_while_locked_do_not_change_the_next_lock_length(self):
        for password in (PASSWORD, WRONG):
            with self.subTest(password=password):
                self.account = Account(PASSWORD)
                self.lock(START)
                for _ in range(10):
                    self.account.sign_in(password, START + minutes(1))
                second = START + minutes(15)
                self.lock(second)
                self.assert_locked_for(second, minutes(30))


class AfterLockTests(SignInTestCase):  # AC3
    def test_count_starts_from_zero_when_lock_ends(self):
        self.lock(START)
        self.assertEqual(self.wrong(START + minutes(15), 5),
                         ["wrong password"] * 4 + ["locked"])


class LockLengthTests(SignInTestCase):  # AC4
    def test_locks_double_up_to_4_hours_and_each_ends_on_time(self):
        now = START
        for number, length in enumerate(
                (15, 30, 60, 120, 240, 240, 240), start=1):
            with self.subTest(lock=number, length=length):
                self.lock(now)
                end = now + minutes(length)
                self.assertEqual(
                    self.account.sign_in(WRONG, end - SECOND), "locked")
                # The next try must not be locked. A wrong password shows
                # this without a successful sign-in resetting the length.
                self.assertEqual(
                    self.account.sign_in(WRONG, end), "wrong password")
                # Let that try expire so the next five start from zero.
                now = end + minutes(31)

    def test_lock_length_is_not_reset_by_time_passing(self):
        self.lock(START)
        next_day = START + timedelta(days=1)
        self.lock(next_day)
        self.assert_locked_for(next_day, minutes(30))

    def test_successful_sign_in_resets_lock_length_to_15_minutes(self):
        self.lock(START)
        second = START + minutes(15)
        self.lock(second)
        later = second + minutes(30)
        self.assertEqual(self.account.sign_in(PASSWORD, later), "ok")
        self.lock(later)
        self.assert_locked_for(later, minutes(15))


class OldWrongPasswordTests(SignInTestCase):  # AC5
    def test_wrong_passwords_over_30_minutes_old_do_not_count(self):
        self.wrong(START, 4)
        self.assertEqual(
            self.account.sign_in(WRONG, START + minutes(30) + SECOND),
            "wrong password")

    def test_wrong_passwords_exactly_30_minutes_old_still_count(self):
        self.wrong(START, 4)
        self.assertEqual(
            self.account.sign_in(WRONG, START + minutes(30)), "locked")


    def test_each_wrong_password_expires_on_its_own_age(self):
        for minute in (0, 10, 20, 25):
            self.account.sign_in(WRONG, START + minutes(minute))
        # At 31 only the try at 0 has expired, leaving four.
        self.assertEqual(
            self.account.sign_in(WRONG, START + minutes(31)),
            "wrong password")
        # 10, 20, 25, 31 and 32 make five.
        self.assertEqual(
            self.account.sign_in(WRONG, START + minutes(32)), "locked")

    def test_wrong_passwords_from_the_day_before_do_not_count(self):
        self.wrong(START, 4)
        self.assertEqual(
            self.account.sign_in(WRONG, START + timedelta(days=1)),
            "wrong password")


class ResetPasswordTests(SignInTestCase):  # AC6
    def test_reset_sets_the_new_password(self):
        self.account.reset_password("new-password")
        self.assertEqual(self.account.sign_in(PASSWORD, START),
                         "wrong password")
        self.assertEqual(self.account.sign_in("new-password", START), "ok")

    def test_reset_ends_a_lock(self):
        self.lock(START)
        self.account.reset_password("new-password")
        self.assertEqual(self.account.sign_in("new-password", START), "ok")

    def test_reset_clears_the_count(self):
        self.wrong(START, 4)
        self.account.reset_password("new-password")
        self.assertEqual(self.wrong(START, 4), ["wrong password"] * 4)

    def test_reset_clears_the_lock_length(self):
        self.lock(START)
        self.account.reset_password(PASSWORD)
        self.lock(START)
        self.assert_locked_for(START, minutes(15))


if __name__ == "__main__":
    unittest.main()

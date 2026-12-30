"""Tests for requirements/REQ-05.md: sign-in lock."""
import unittest
from datetime import datetime, timedelta

from shop.signin import Account

RIGHT = "correct-horse"
WRONG = "battery-staple"
NEW = "new-password"
START = datetime(2026, 1, 1, 12, 0)
SECOND = timedelta(seconds=1)


def minutes(n):
    return timedelta(minutes=n)


class SignInTestCase(unittest.TestCase):
    def setUp(self):
        self.account = Account(RIGHT)

    def fail_times(self, count, now):
        return [self.account.sign_in(WRONG, now) for _ in range(count)]

    def lock(self, now):
        self.assertEqual(self.fail_times(5, now)[-1], "locked")

    def assert_locked_for(self, start, length):
        """The lock that began at `start` lasts exactly `length`."""
        self.assertEqual(
            self.account.sign_in(RIGHT, start + length - SECOND), "locked")
        self.assertEqual(self.account.sign_in(RIGHT, start + length), "ok")

    def lock_and_wait(self, lengths, now=START):
        """Lock once per length, waiting each out. Returns the time after."""
        for length in lengths:
            self.lock(now)
            now += minutes(length)
        return now


class AC1WrongPasswordsLockTheAccount(SignInTestCase):
    def test_right_password_returns_ok(self):
        self.assertEqual(self.account.sign_in(RIGHT, START), "ok")

    def test_wrong_password_returns_wrong_password(self):
        self.assertEqual(self.account.sign_in(WRONG, START), "wrong password")

    def test_fifth_wrong_password_in_a_row_returns_locked(self):
        self.assertEqual(self.fail_times(5, START),
                         ["wrong password"] * 4 + ["locked"])

    def test_success_breaks_the_row_of_wrong_passwords(self):
        self.fail_times(4, START)
        self.assertEqual(self.account.sign_in(RIGHT, START), "ok")
        self.assertEqual(self.fail_times(4, START), ["wrong password"] * 4)

    def test_first_lock_lasts_15_minutes(self):
        self.lock(START)
        self.assert_locked_for(START, minutes(15))


class AC2TriesWhileLocked(SignInTestCase):
    def setUp(self):
        super().setUp()
        self.lock(START)

    def test_right_password_returns_locked(self):
        self.assertEqual(
            self.account.sign_in(RIGHT, START + minutes(1)), "locked")

    def test_every_wrong_password_returns_locked(self):
        self.assertEqual(self.fail_times(10, START + minutes(1)),
                         ["locked"] * 10)

    def test_tries_do_not_extend_the_lock(self):
        self.fail_times(10, START + minutes(14))
        self.assert_locked_for(START, minutes(15))

    def test_tries_do_not_count_towards_the_next_lock(self):
        self.fail_times(10, START + minutes(14))
        self.assertEqual(self.fail_times(4, START + minutes(15)),
                         ["wrong password"] * 4)

    def test_tries_do_not_lengthen_the_next_lock(self):
        self.fail_times(10, START + minutes(14))
        second = START + minutes(15)
        self.lock(second)
        self.assert_locked_for(second, minutes(30))


class AC3CountAfterALock(SignInTestCase):
    def test_count_starts_from_zero_when_lock_ends(self):
        self.lock(START)
        # Still within 30 minutes of the first five wrong passwords.
        self.assertEqual(self.fail_times(5, START + minutes(15)),
                         ["wrong password"] * 4 + ["locked"])


class AC4LockLength(SignInTestCase):
    def test_each_lock_doubles_up_to_4_hours(self):
        now = START
        for length in (15, 30, 60, 120, 240, 240, 240):
            with self.subTest(length=length, at=now):
                self.lock(now)
                self.assertEqual(
                    self.account.sign_in(
                        RIGHT, now + minutes(length) - SECOND), "locked")
                # A wrong password shows the lock has ended without
                # signing in, which would reset the lock length.
                now += minutes(length)
                self.assertEqual(
                    self.account.sign_in(WRONG, now), "wrong password")
                # Let that wrong password age out before the next round.
                now += minutes(31)

    def test_successful_sign_in_resets_lock_to_15_minutes(self):
        now = self.lock_and_wait((15, 30, 60))
        self.assertEqual(self.account.sign_in(RIGHT, now), "ok")
        self.lock(now)
        self.assert_locked_for(now, minutes(15))

    def test_right_password_during_a_lock_does_not_reset_lock_length(self):
        self.lock(START)
        self.assertEqual(
            self.account.sign_in(RIGHT, START + minutes(1)), "locked")
        second = START + minutes(15)
        self.lock(second)
        self.assert_locked_for(second, minutes(30))


class AC5OldWrongPasswords(SignInTestCase):
    def test_wrong_passwords_over_30_minutes_old_do_not_count(self):
        self.fail_times(4, START)
        later = START + minutes(30) + SECOND
        self.assertEqual(self.account.sign_in(WRONG, later), "wrong password")

    def test_wrong_passwords_exactly_30_minutes_old_still_count(self):
        self.fail_times(4, START)
        self.assertEqual(
            self.account.sign_in(WRONG, START + minutes(30)), "locked")

    def test_age_is_measured_from_latest_try_not_the_previous_one(self):
        results = [self.account.sign_in(WRONG, START + minutes(m))
                   for m in (0, 10, 20, 30, 40)]
        # At minute 40 the try at minute 0 no longer counts.
        self.assertEqual(results, ["wrong password"] * 5)

    def test_only_the_old_wrong_passwords_are_dropped(self):
        self.fail_times(2, START)
        self.fail_times(2, START + minutes(20))
        later = START + minutes(31)
        # Two recent ones plus three more make five.
        self.assertEqual(self.fail_times(3, later),
                         ["wrong password"] * 2 + ["locked"])


class AC6ResetPassword(SignInTestCase):
    def test_new_password_works_and_old_one_does_not(self):
        self.account.reset_password(NEW)
        self.assertEqual(self.account.sign_in(RIGHT, START), "wrong password")
        self.assertEqual(self.account.sign_in(NEW, START), "ok")

    def test_reset_ends_a_lock(self):
        self.lock(START)
        self.account.reset_password(NEW)
        self.assertEqual(self.account.sign_in(NEW, START), "ok")

    def test_reset_clears_the_count(self):
        self.fail_times(4, START)
        self.account.reset_password(NEW)
        self.assertEqual(self.fail_times(4, START), ["wrong password"] * 4)

    def test_reset_returns_lock_length_to_15_minutes(self):
        now = self.lock_and_wait((15, 30))
        self.account.reset_password(NEW)
        # No successful sign-in here, so only the reset can shorten the lock.
        self.lock(now)
        self.assertEqual(
            self.account.sign_in(NEW, now + minutes(15) - SECOND), "locked")
        self.assertEqual(self.account.sign_in(NEW, now + minutes(15)), "ok")


if __name__ == "__main__":
    unittest.main()

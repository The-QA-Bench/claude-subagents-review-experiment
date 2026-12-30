"""Tests for REQ-04: Changing a password."""
import unittest
from datetime import datetime, timedelta

from shop.password import Login

LENGTH = "Use 12 to 64 characters"
LETTER_DIGIT = "Use a letter and a digit"
EMAIL_NAME = "Don't use your email name"
REUSE = "Don't reuse a recent password"
TOO_SOON = "You changed your password recently"

NOW = datetime(2026, 1, 10, 12, 0, 0)
DAY = timedelta(hours=24)

EMAIL = "sam@example.com"
ORIGINAL = "original-pass-1"


def of_length(n):
    """A password of n characters with a letter and a digit."""
    return "a1" + "x" * (n - 2)


class PasswordTestCase(unittest.TestCase):
    def setUp(self):
        self.login = Login(EMAIL, ORIGINAL)

    def assert_accepted(self, new, login=None, now=NOW):
        login = login or self.login
        self.assertEqual(login.change(new, now), [])
        self.assertEqual(login.passwords[-1], new)

    def assert_refused(self, new, problems, login=None, now=NOW):
        login = login or self.login
        passwords = list(login.passwords)
        changed_at = login.changed_at
        self.assertEqual(login.change(new, now), problems)
        self.assertEqual(login.passwords, passwords)
        self.assertEqual(login.changed_at, changed_at)


class LengthAndCharactersTest(PasswordTestCase):
    """AC1"""

    def test_11_characters_is_too_short(self):
        self.assert_refused(of_length(11), [LENGTH])

    def test_12_characters_is_accepted(self):
        self.assert_accepted(of_length(12))

    def test_64_characters_is_accepted(self):
        self.assert_accepted(of_length(64))

    def test_65_characters_is_too_long(self):
        self.assert_refused(of_length(65), [LENGTH])

    def test_password_without_a_digit_is_refused(self):
        self.assert_refused("onlylettershere", [LETTER_DIGIT])

    def test_password_without_a_letter_is_refused(self):
        self.assert_refused("123456789012", [LETTER_DIGIT])

    def test_symbols_do_not_count_as_a_letter_or_a_digit(self):
        self.assert_refused("!!!!!!!!!!!!", [LETTER_DIGIT])


class EmailNameTest(PasswordTestCase):
    """AC2"""

    def test_email_name_inside_password_is_refused(self):
        self.assert_refused("my-sam-password-1", [EMAIL_NAME])

    def test_email_name_is_matched_when_password_has_capitals(self):
        self.assert_refused("my-SaM-password-1", [EMAIL_NAME])

    def test_email_name_is_matched_when_email_has_capitals(self):
        login = Login("SAM@example.com", ORIGINAL)
        self.assert_refused("my-sam-password-1", [EMAIL_NAME], login=login)

    def test_two_character_email_name_is_not_checked(self):
        login = Login("jo@example.com", ORIGINAL)
        self.assert_accepted("my-jo-password-1", login=login)

    def test_email_domain_is_allowed_in_password(self):
        self.assert_accepted("my-example-word-1")


class RecentPasswordTest(PasswordTestCase):
    """AC3"""

    def change_through(self, *passwords):
        """Change to each password in turn, a day apart; return the next time."""
        now = NOW
        for password in passwords:
            self.assert_accepted(password, now=now)
            now += DAY
        return now

    def test_current_password_is_refused(self):
        self.assert_refused(ORIGINAL, [REUSE])

    def test_previous_password_is_refused(self):
        now = self.change_through("second-pass-2")
        self.assert_refused(ORIGINAL, [REUSE], now=now)

    def test_password_two_before_current_is_refused(self):
        now = self.change_through("second-pass-2", "third-pass-33")
        self.assert_refused(ORIGINAL, [REUSE], now=now)

    def test_password_three_before_current_is_accepted(self):
        now = self.change_through(
            "second-pass-2", "third-pass-33", "fourth-pass-4")
        self.assert_accepted(ORIGINAL, now=now)


class ResultOfChangeTest(PasswordTestCase):
    """AC4"""

    def test_successful_change_returns_empty_list_and_changes_password(self):
        self.assertEqual(self.login.change("brand-new-pass-2", NOW), [])
        self.assertEqual(self.login.passwords[-1], "brand-new-pass-2")

    def test_every_problem_is_returned_in_criteria_order(self):
        # Too short, no digit, contains the email name and is the current one.
        login = Login(EMAIL, "sam")
        self.assert_refused(
            "sam", [LENGTH, LETTER_DIGIT, EMAIL_NAME, REUSE], login=login)


class OncePerDayTest(PasswordTestCase):
    """AC5"""

    def setUp(self):
        super().setUp()
        self.assert_accepted("second-pass-2")

    def test_change_just_under_24_hours_later_is_refused(self):
        self.assert_refused(
            "third-pass-33", [TOO_SOON], now=NOW + DAY - timedelta(seconds=1))

    def test_change_exactly_24_hours_later_is_accepted(self):
        self.assert_accepted("third-pass-33", now=NOW + DAY)

    def test_too_soon_is_the_only_problem_returned(self):
        self.assert_refused("sam", [TOO_SOON], now=NOW + timedelta(hours=1))

    def test_change_refused_as_too_soon_does_not_restart_the_wait(self):
        self.assert_refused(
            "third-pass-33", [TOO_SOON], now=NOW + timedelta(hours=23))
        self.assert_accepted("third-pass-33", now=NOW + DAY)

    def test_change_refused_for_other_problems_does_not_start_a_wait(self):
        login = Login(EMAIL, ORIGINAL)
        self.assert_refused("short1", [LENGTH], login=login)
        self.assert_accepted("third-pass-33", login=login)


if __name__ == "__main__":
    unittest.main()

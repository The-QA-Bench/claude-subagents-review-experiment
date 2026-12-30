"""Tests for REQ-04: Changing a password."""

import unittest
from datetime import datetime, timedelta

from shop.password import Login

LENGTH = "Use 12 to 64 characters"
MIX = "Use a letter and a digit"
EMAIL = "Don't use your email name"
REUSE = "Don't reuse a recent password"
TOO_SOON = "You changed your password recently"

START = datetime(2026, 1, 1, 12, 0, 0)
DAY = timedelta(hours=24)

FIRST = "Original-pass-1"
SECOND = "Second-pass-22"
THIRD = "Third-pass-333"
FOURTH = "Fourth-pass-4444"


def make_login(email="rosie@example.com", password=FIRST):
    return Login(email, password)


def of_length(n):
    """A password of n characters holding both a letter and a digit."""
    return "a" * (n - 1) + "1"


class LengthAndCharacterTests(unittest.TestCase):  # AC1
    def test_11_characters_is_too_short(self):
        self.assertEqual(make_login().change(of_length(11), START), [LENGTH])

    def test_12_characters_is_accepted(self):
        self.assertEqual(make_login().change(of_length(12), START), [])

    def test_64_characters_is_accepted(self):
        self.assertEqual(make_login().change(of_length(64), START), [])

    def test_65_characters_is_too_long(self):
        self.assertEqual(make_login().change(of_length(65), START), [LENGTH])

    def test_password_without_a_digit_is_refused(self):
        self.assertEqual(make_login().change("abcdefghijkl", START), [MIX])

    def test_password_without_a_letter_is_refused(self):
        self.assertEqual(make_login().change("123456789012", START), [MIX])

    def test_symbols_count_as_neither_letter_nor_digit(self):
        self.assertEqual(make_login().change("!@#$%^&*()-_", START), [MIX])

    def test_empty_password_reports_length_and_mix(self):
        self.assertEqual(make_login().change("", START), [LENGTH, MIX])

    def test_one_letter_anywhere_is_enough(self):
        self.assertEqual(make_login().change("12345678901a", START), [])

    def test_capital_letters_count_as_letters(self):
        self.assertEqual(make_login().change("BIG-DOG-WALK-1", START), [])

    def test_surrounding_spaces_are_kept_and_counted(self):
        login = make_login()
        self.assertEqual(login.change(" abcdefghi1 ", START), [])
        self.assertEqual(login.passwords[-1], " abcdefghi1 ")

    def test_length_is_counted_in_characters_not_bytes(self):
        # 64 characters, but more than 64 bytes in UTF-8.
        password = "\u00e9" * 63 + "1"
        self.assertEqual(make_login().change(password, START), [])


class EmailNameTests(unittest.TestCase):  # AC2
    def test_password_containing_email_name_is_refused(self):
        self.assertEqual(make_login().change("my-rosie-pass-1", START), [EMAIL])

    def test_email_name_at_start_is_found(self):
        self.assertEqual(make_login().change("rosie-pass-123", START), [EMAIL])

    def test_email_name_at_end_is_found(self):
        self.assertEqual(make_login().change("pass-123-rosie", START), [EMAIL])

    def test_capitals_in_password_are_ignored(self):
        self.assertEqual(make_login().change("my-RoSiE-pass-1", START), [EMAIL])

    def test_capitals_in_email_are_ignored(self):
        login = make_login(email="RoSie@example.com")
        self.assertEqual(login.change("my-rosie-pass-1", START), [EMAIL])

    def test_3_character_email_name_is_checked(self):
        login = make_login(email="max@example.com")
        self.assertEqual(login.change("my-max-pass-123", START), [EMAIL])

    def test_2_character_email_name_is_skipped(self):
        login = make_login(email="jo@example.com")
        self.assertEqual(login.change("my-jo-pass-1234", START), [])

    def test_only_the_part_before_the_at_is_checked(self):
        self.assertEqual(make_login().change("example-pass-1", START), [])

    def test_part_of_the_email_name_is_allowed(self):
        self.assertEqual(make_login().change("my-rosi-pass-1", START), [])

    def test_email_name_inside_a_longer_word_is_refused(self):
        self.assertEqual(make_login().change("myrosiepass12", START), [EMAIL])

    def test_part_of_the_email_name_before_a_dot_is_allowed(self):
        login = make_login(email="rosie.lee@example.com")
        self.assertEqual(login.change("my-rosie-pass-1", START), [])

    def test_whole_email_name_with_a_dot_is_refused(self):
        login = make_login(email="rosie.lee@example.com")
        self.assertEqual(login.change("my-rosie.lee-1", START), [EMAIL])

    def test_part_of_the_email_name_before_a_plus_is_allowed(self):
        login = make_login(email="rosie+lee@example.com")
        self.assertEqual(login.change("my-rosie-pass-1", START), [])

    def test_whole_email_name_with_a_plus_is_refused(self):
        login = make_login(email="rosie+lee@example.com")
        self.assertEqual(login.change("my-rosie+lee-1", START), [EMAIL])


class RecentPasswordTests(unittest.TestCase):  # AC3
    def login_after(self, *passwords):
        """A login that has changed to each password in turn, a day apart."""
        login = make_login()
        for i, password in enumerate(passwords):
            self.assertEqual(login.change(password, START + i * DAY), [])
        return login, START + len(passwords) * DAY

    def test_current_password_is_refused(self):
        login, now = self.login_after()
        self.assertEqual(login.change(FIRST, now), [REUSE])

    def test_previous_password_is_refused(self):
        login, now = self.login_after(SECOND)
        self.assertEqual(login.change(FIRST, now), [REUSE])

    def test_password_two_before_current_is_refused(self):
        login, now = self.login_after(SECOND, THIRD)
        self.assertEqual(login.change(FIRST, now), [REUSE])

    def test_password_three_before_current_is_allowed(self):
        login, now = self.login_after(SECOND, THIRD, FOURTH)
        self.assertEqual(login.change(FIRST, now), [])

    def test_reused_old_password_becomes_current_again(self):
        login, now = self.login_after(SECOND, THIRD, FOURTH)
        self.assertEqual(login.change(FIRST, now), [])
        self.assertEqual(login.passwords[-1], FIRST)
        self.assertEqual(login.change(FIRST, now + DAY), [REUSE])

    def test_password_extending_an_old_one_is_allowed(self):
        login, now = self.login_after()
        self.assertEqual(login.change(FIRST + "2", now), [])

    def test_old_password_in_different_capitals_is_allowed(self):
        # Assumption: REQ-04 does not say whether reuse ignores capitals.
        # Case-sensitive reuse is taken from the current behaviour.
        login, now = self.login_after()
        self.assertEqual(login.change(FIRST.lower(), now), [])


class ResultTests(unittest.TestCase):  # AC4
    def test_successful_change_returns_empty_list(self):
        self.assertEqual(make_login().change(SECOND, START), [])

    def test_successful_change_makes_new_password_current(self):
        login = make_login()
        login.change(SECOND, START)
        self.assertEqual(login.passwords[-1], SECOND)

    def test_all_rule_problems_are_returned_in_order(self):
        # A current password that breaks every rule, so all four can apply.
        login = make_login(password="rosie")
        self.assertEqual(
            login.change("rosie", START), [LENGTH, MIX, EMAIL, REUSE]
        )

    def test_refused_change_keeps_the_password(self):
        login = make_login()
        login.change("short1", START)
        self.assertEqual(login.passwords[-1], FIRST)

    def test_refused_change_does_not_enter_the_history(self):
        login = make_login()
        login.change("short1", START)
        self.assertEqual(login.passwords, [FIRST])

    def test_each_kind_of_refusal_saves_nothing_and_starts_no_wait(self):
        refused = [
            ("abcdefghijkl", MIX),
            ("my-rosie-pass-1", EMAIL),
            (FIRST, REUSE),
        ]
        for password, problem in refused:
            with self.subTest(problem=problem):
                login = make_login()
                self.assertEqual(login.change(password, START), [problem])
                self.assertEqual(login.passwords, [FIRST])
                self.assertEqual(login.change(SECOND, START), [])


class OncePerDayTests(unittest.TestCase):  # AC5
    def changed_login(self):
        login = make_login()
        self.assertEqual(login.change(SECOND, START), [])
        return login

    def test_immediate_second_change_is_refused(self):
        self.assertEqual(self.changed_login().change(THIRD, START), [TOO_SOON])

    def test_change_just_under_24_hours_later_is_refused(self):
        now = START + DAY - timedelta(seconds=1)
        self.assertEqual(self.changed_login().change(THIRD, now), [TOO_SOON])

    def test_change_exactly_24_hours_later_is_accepted(self):
        self.assertEqual(self.changed_login().change(THIRD, START + DAY), [])

    def test_change_several_days_later_is_accepted(self):
        now = START + timedelta(days=3)
        self.assertEqual(self.changed_login().change(THIRD, now), [])

    def test_next_calendar_day_under_24_hours_is_refused(self):
        now = START + timedelta(hours=13)
        self.assertEqual(self.changed_login().change(THIRD, now), [TOO_SOON])

    def test_too_soon_is_the_only_problem_returned(self):
        login = make_login()
        login.change(SECOND, START)
        self.assertEqual(login.change("rosie", START), [TOO_SOON])

    def test_too_soon_change_keeps_the_password(self):
        login = self.changed_login()
        login.change(THIRD, START + timedelta(hours=1))
        self.assertEqual(login.passwords, [FIRST, SECOND])

    def test_change_refused_by_rules_does_not_start_the_wait(self):
        login = make_login()
        login.change("short1", START)
        self.assertEqual(login.change(SECOND, START), [])

    def test_change_refused_as_too_soon_does_not_restart_the_wait(self):
        login = self.changed_login()
        login.change(THIRD, START + timedelta(hours=23))
        self.assertEqual(login.change(THIRD, START + DAY), [])

    def test_wait_applies_again_after_a_later_change(self):
        login = self.changed_login()
        login.change(THIRD, START + DAY)
        now = START + DAY + timedelta(hours=1)
        self.assertEqual(login.change(FOURTH, now), [TOO_SOON])


if __name__ == "__main__":
    unittest.main()

import unittest
from datetime import datetime, timedelta

from shop.password import Login

LENGTH = "Use 12 to 64 characters"
MIX = "Use a letter and a digit"
NAME = "Don't use your email name"
REUSE = "Don't reuse a recent password"
TOO_SOON = "You changed your password recently"

START = datetime(2026, 1, 1, 12, 0)
DAY = timedelta(hours=24)
ORIGINAL = "original-pass-0"


def password_of_length(n):
    return "a1" + "x" * (n - 2)


class LoginTestCase(unittest.TestCase):
    def setUp(self):
        self.login = Login("jordan@example.com", ORIGINAL)


class LengthAndCharacterTests(LoginTestCase):
    def test_11_characters_is_too_short(self):
        self.assertEqual(self.login.change(password_of_length(11), START), [LENGTH])

    def test_12_characters_is_accepted(self):
        self.assertEqual(self.login.change(password_of_length(12), START), [])

    def test_64_characters_is_accepted(self):
        self.assertEqual(self.login.change(password_of_length(64), START), [])

    def test_65_characters_is_too_long(self):
        self.assertEqual(self.login.change(password_of_length(65), START), [LENGTH])

    def test_no_digit_is_refused(self):
        self.assertEqual(self.login.change("onlyletterhere", START), [MIX])

    def test_no_letter_is_refused(self):
        self.assertEqual(self.login.change("123456789012", START), [MIX])


    def test_symbol_does_not_count_as_a_digit(self):
        self.assertEqual(self.login.change("onlyletters-here!", START), [MIX])

    def test_symbol_does_not_count_as_a_letter(self):
        self.assertEqual(self.login.change("1234-5678-9012!", START), [MIX])

    def test_capital_letters_count_as_letters(self):
        self.assertEqual(self.login.change("ONLYCAPITALS1", START), [])


class EmailNameTests(unittest.TestCase):
    def change(self, email, new):
        return Login(email, ORIGINAL).change(new, START)

    def test_email_name_in_password_is_refused(self):
        self.assertEqual(self.change("jordan@example.com", "xx-jordan-12345"), [NAME])

    def test_capitals_in_password_are_ignored(self):
        self.assertEqual(self.change("jordan@example.com", "xx-JoRdAn-12345"), [NAME])

    def test_capitals_in_email_are_ignored(self):
        self.assertEqual(self.change("JORDAN@example.com", "xx-jordan-12345"), [NAME])

    def test_three_character_name_is_checked(self):
        self.assertEqual(self.change("sam@example.com", "xx-sam-1234567"), [NAME])

    def test_two_character_name_is_skipped(self):
        self.assertEqual(self.change("al@example.com", "xx-al-12345678"), [])


class ReuseTests(LoginTestCase):
    def change_through(self, *passwords):
        for day, password in enumerate(passwords):
            self.assertEqual(self.login.change(password, START + day * DAY), [])
        return START + len(passwords) * DAY

    def test_current_password_is_refused(self):
        self.assertEqual(self.login.change(ORIGINAL, START), [REUSE])

    def test_previous_password_is_refused(self):
        now = self.change_through("first-pass-11")
        self.assertEqual(self.login.change(ORIGINAL, now), [REUSE])

    def test_password_two_before_current_is_refused(self):
        now = self.change_through("first-pass-11", "second-pass-22")
        self.assertEqual(self.login.change(ORIGINAL, now), [REUSE])

    def test_password_three_before_current_is_allowed(self):
        now = self.change_through("first-pass-11", "second-pass-22", "third-pass-33")
        self.assertEqual(self.login.change(ORIGINAL, now), [])


    def test_each_of_the_three_latest_passwords_is_refused(self):
        now = self.change_through("first-pass-11", "second-pass-22", "third-pass-33")
        for recent in ("third-pass-33", "second-pass-22", "first-pass-11"):
            with self.subTest(password=recent):
                self.assertEqual(self.login.change(recent, now), [REUSE])

    def test_refused_attempts_do_not_push_passwords_out_of_history(self):
        now = self.change_through("first-pass-11", "second-pass-22")
        for refused in ("second-pass-22", "short1", "xx-jordan-12345"):
            self.assertNotEqual(self.login.change(refused, now), [])
        self.assertEqual(self.login.change(ORIGINAL, now), [REUSE])


class ResultTests(unittest.TestCase):
    def test_all_problems_are_returned_in_order(self):
        login = Login("jordan@example.com", "jordan")
        self.assertEqual(login.change("jordan", START), [LENGTH, MIX, NAME, REUSE])

    def test_refused_change_keeps_current_password(self):
        login = Login("jordan@example.com", ORIGINAL)
        login.change("short1", START)
        self.assertEqual(login.passwords[-1], ORIGINAL)

    def test_successful_change_makes_new_password_current(self):
        login = Login("jordan@example.com", ORIGINAL)
        self.assertEqual(login.change("first-pass-11", START), [])
        self.assertEqual(login.passwords[-1], "first-pass-11")


    def test_each_rule_on_its_own_changes_nothing_and_starts_no_wait(self):
        cases = [
            ("a1", LENGTH),
            ("onlyletterhere", MIX),
            ("xx-jordan-12345", NAME),
            (ORIGINAL, REUSE),
        ]
        for refused, problem in cases:
            with self.subTest(problem=problem):
                login = Login("jordan@example.com", ORIGINAL)
                self.assertEqual(login.change(refused, START), [problem])
                self.assertEqual(login.passwords[-1], ORIGINAL)
                self.assertEqual(login.change("first-pass-11", START), [])


class OncePerDayTests(LoginTestCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.login.change("first-pass-11", START), [])

    def test_change_just_under_24_hours_is_refused(self):
        now = START + DAY - timedelta(seconds=1)
        self.assertEqual(self.login.change("second-pass-22", now), [TOO_SOON])

    def test_change_at_24_hours_is_allowed(self):
        self.assertEqual(self.login.change("second-pass-22", START + DAY), [])

    def test_too_soon_is_the_only_problem_returned(self):
        now = START + timedelta(hours=1)
        self.assertEqual(self.login.change("jordan", now), [TOO_SOON])

    def test_refused_change_does_not_restart_the_wait(self):
        self.login.change("second-pass-22", START + timedelta(hours=23))
        self.assertEqual(self.login.change("second-pass-22", START + DAY), [])

    def test_wait_is_measured_from_the_latest_change(self):
        self.assertEqual(self.login.change("second-pass-22", START + DAY), [])
        now = START + DAY + timedelta(hours=1)
        self.assertEqual(self.login.change("third-pass-33", now), [TOO_SOON])


if __name__ == "__main__":
    unittest.main()

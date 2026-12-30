**Review of `tests/test_password.py` against REQ-04: there are gaps**

I found no real defect in `shop/password.py` by reading it against AC1 to AC5. The gaps are bugs that could be introduced without any test failing. I checked each one by tracing it against the tests by hand. Nothing was run or changed.

Ordered most serious first. `change(...)` means `make_login().change(..., START)` unless stated otherwise.

| # | AC | Bug that would slip through | Why the tests miss it | Test that would catch it |
|---|----|------------------------------|-----------------------|--------------------------|
| 1 | AC2 | The email name is matched only as a separate word, e.g. `name in re.split(r"[^a-z]+", new.lower())`. `rosie12345678` is then accepted. | Every refused password has the name set off by hyphens, or is exactly the name. | `change("myrosiepass12")` returns `[EMAIL]` |
| 2 | AC4, AC5 | A refused change still saves unless the length is wrong: `if LENGTH not in problems:` guards the append and `changed_at`. Passwords refused for mix, email name or reuse get set and start the 24-hour wait. | State and the wait are checked after a rule refusal only with `short1`, which fails on length alone. The mix, email and reuse tests check only the returned list. | For each of `abcdefghijkl`, `my-rosie-pass-1` and `FIRST`: after the refusal, `passwords == [FIRST]`, and `change(SECOND, START)` on the same login returns `[]` |
| 3 | AC5 | `if self.changed_at and (now - self.changed_at).days != 1:` refuses. From 48 hours on, the customer can never change the password again. | Every accepted later change is exactly 24 hours after the previous one. | Change at `START`, then `change(THIRD, START + 3 * DAY)` returns `[]` |
| 4 | AC3, AC4 | History is not appended if the password is already in it: `if new not in self.passwords:`. Going back to an old password returns `[]` but leaves the previous one current. | `test_password_three_before_current_is_allowed` checks only the return value. | After `SECOND`, `THIRD`, `FOURTH`, then `FIRST`: `passwords[-1] == FIRST`, and `FIRST` a day later returns `[REUSE]` |
| 5 | AC3 | Reuse is a substring check, `any(p in new for p in self.passwords[-3:])`, so a new password that merely extends an old one is refused. | No accepted password contains an earlier one. | `change("Original-pass-12")` returns `[]` |
| 6 | AC1 | The password must start with a letter (`new[:1].isalpha()`), or needs at least two letters. | Every accepted password starts with a letter and has several. | `change("12345678901a")` returns `[]` |
| 7 | AC1 | Only lowercase letters count (`c.islower()`). | No password under test is all capitals. | `change("BIG-DOG-WALK-1")` returns `[]` |
| 8 | AC2 | Only the part of the name before a `.` or `+` is checked, so `rosie.lee@` refuses any password containing `rosie`. | Every email name is a single plain word. | With `rosie.lee@example.com`, `my-rosie-pass-1` returns `[]` and `my-rosie.lee-1` returns `[EMAIL]` |
| 9 | AC1, AC4 | The password is stripped (`new = new.strip()`) before checking and saving, so what is saved differs from what was typed. | No password has leading or trailing spaces. | `change(" abcdefghi1 ")` (12 characters) returns `[]`, and `passwords[-1]` equals it exactly |
| 10 | AC1 | Length is counted in bytes (`len(new.encode())`). | All test passwords are ASCII. | `change("é" * 63 + "1")` returns `[]` |
| 11 | AC3 | Reuse ignores capitals, so `original-pass-1` is refused. | No test varies only the case of an old password. | `change("original-pass-1")` returns `[]` |

**Judgment calls**
- **Row 11:** REQ-04 does not say whether reuse is case-sensitive. I read it as case-sensitive, which matches the code and normal password behaviour. Confirm that before adding the test.
- **Unicode digits:** the code uses `isdigit()`, so `abcdefghijk²` counts as having a digit. The requirement does not define "digit", so I have not counted this as a defect.

**Already well covered**
- The length boundaries (11, 12, 64, 65).
- The 2 and 3 character email name threshold.
- The three-password reuse window.
- The order of all four messages.
- The 24-hour boundary at one second under and exactly on it.
- "Too soon" being the only message returned.

Files are in `<project>`:
- `<project>\requirements\REQ-04.md`
- `<project>\shop\password.py`
- `<project>\tests\test_password.py`
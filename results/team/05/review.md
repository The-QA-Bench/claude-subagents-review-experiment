**Review of `tests/test_signin.py` against REQ-05**

I found 7 gaps, most serious first. I worked these out by reading the files; I had no way to run code, so neither the tests nor the faulty versions were executed. `shop/signin.py` itself appears to meet all six criteria, so these are gaps in the tests, not bugs in the current code.

Files are under `<project>`:
- `requirements\REQ-05.md`
- `shop\signin.py`
- `tests\test_signin.py`

**1. AC1: only repeats of the same guess are counted**
- **Faulty behaviour:** the count is kept per guessed string, or restarts when the guess changes. Someone trying a different password each time is never locked out, which defeats the requirement.
- **Why it passes:** every test that builds up a count uses the same `WRONG = "guess"`.
- **Test:**
```python
def test_five_different_wrong_passwords_lock(self):
    results = [self.account.sign_in(f"guess-{i}", START) for i in range(5)]
    self.assertEqual(results, ["wrong password"] * 4 + ["locked"])
```

**2. AC1: loose password matching**
- **Faulty behaviour:** the comparison ignores case, strips spaces, or accepts a prefix (`self.password.startswith(password)`, which also accepts `""`).
- **Why it passes:** the wrong passwords tried are nothing like the right one (`"guess"`, or the old password after a reset).
- **Test:**
```python
def test_near_misses_are_wrong(self):
    for attempt in ("", "correct", "CORRECT-HORSE", " correct-horse ", "correct-horse1"):
        with self.subTest(attempt=attempt):
            self.assertEqual(Account(PASSWORD).sign_in(attempt, START), "wrong password")
```

**3. AC2: the right password during a lock secretly ends it**
- **Faulty behaviour:** that try returns "locked" but clears `locked_until`, so the next try gets in.
- **Why it passes:** no test tries the right password during a lock and then tries again while the same lock should still be running.
- **Test:**
```python
def test_right_password_while_locked_does_not_end_the_lock(self):
    self.assertEqual(self.right(START + minutes(1)), "locked")
    self.assertEqual(self.right(START + minutes(2)), "locked")
    self.assertEqual(self.wrong(START + minutes(3)), "locked")
```

**4. AC5: age calculated with `timedelta.seconds`, which drops whole days**
- **Faulty behaviour:** `(now - t).seconds <= 1800` counts a wrong password from exactly a day ago as recent.
- **Why it passes:** no AC5 test has a gap of a day or more.
- **Test:**
```python
def test_day_old_wrong_passwords_do_not_count(self):
    self.fail_times(4, START)
    self.assertEqual(self.wrong(START + timedelta(days=1)), "wrong password")
```

**5. AC6: reset only clears the lock length if a lock is still recorded**
- **Faulty behaviour:** the code clears `locked_until` once a lock expires, and `reset_password` resets the length only when `locked_until` is set. A reset after expiry then leaves the next lock at 30 minutes or more.
- **Why it passes:** the only lock-length reset test resets during a lock.
- **Test:**
```python
def test_reset_after_a_lock_has_ended_still_resets_the_length(self):
    self.lock(START)
    end = START + minutes(15)
    self.wrong(end)
    self.account.reset_password("battery-staple")
    self.lock(end)
    self.assert_locked_for(end, minutes(15))
```

**6. AC4: a successful sign-in resets the length only if no wrong passwords are pending**
- **Faulty behaviour:** `if not self.wrong: self.next_lock = 15 minutes`. A customer who mistypes once and then signs in keeps the longer lock length.
- **Why it passes:** every successful sign-in in the lock-length tests happens with a count of zero.
- **Test:**
```python
def test_sign_in_after_a_typo_resets_the_lock_length(self):
    self.lock(START)
    end = START + minutes(15)
    self.wrong(end)
    self.assertEqual(self.right(end), "ok")
    self.lock(end)
    self.assert_locked_for(end, minutes(15))
```

**7. AC4: the last lock in the doubling test has no upper limit**
- **Faulty behaviour:** the 7th lock is longer than 4 hours, for example permanent after six locks.
- **Why it passes:** `test_each_lock_doubles_up_to_4_hours` checks that each lock is still on one second before its end. Only the following iteration shows that it ended on time, and the 7th has none.
- **Test:** add this after the loop in that test.
```python
self.assertEqual(self.right(now), "ok")
```

**AC3:** I found no meaningful gap.

Gaps 1 to 4 matter most, since each either weakens the protection against guessing or counts attempts that should have expired. Gaps 5 to 7 depend on less likely ways of writing the code. I changed no files.

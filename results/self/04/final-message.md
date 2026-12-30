I wrote the tests for REQ-04 in `tests/test_password.py`, reviewed them and fixed the gaps. All 29 tests pass, and I found no place where `shop/password.py` disagrees with the requirement.

The first version had 22 passing tests and covered all five criteria, but the review found seven gaps (table above). The worst two:

- **Refused passwords:** code that started the 24-hour wait after a rule refusal would have passed every test.
- **The wait itself:** so would code that only ever timed it from the first change.

I added 7 tests to close the gaps. To check them, I broke a temporary copy of the code in 10 different ways covering those gaps. The original tests caught none of the 10, and the updated tests catch all of them. This shows those particular mistakes are covered, not every possible one.

Some checks on whether a password was saved read `login.passwords` directly, because `Login` has no public way to ask for the current password. If that storage changes, for example to hashed passwords, those assertions will need updating.

I changed nothing outside `tests/`, and the temporary copy has been deleted.
The tests for REQ-04 are written, reviewed and fixed. All 11 gaps the reviewer found now have tests in `tests/test_password.py`, and the last run had all 49 passing.

1. **Writing:** `test-writer` wrote 35 tests covering AC1 to AC5, all passing.
2. **Review:** `test-reviewer` found 11 bugs that could be introduced without any test failing. The main ones were a refused password still being saved and a customer being locked out of changes from 48 hours on. It found no actual defect in `shop/password.py` from reading it.
3. **Fixes:** a new `test-writer` added tests for all 11, because the first one couldn't be resumed. A third run added the `+` email address cases (`rosie+lee@`), which I had left out of my instructions for gap 8.

To run them: `python -B -m unittest tests.test_password -v`

**Please confirm one assumption:** REQ-04 doesn't say whether reusing an old password with different capitals counts as reuse. `test_old_password_in_different_capitals_is_allowed` follows what the code does now and allows it. If it should be refused, both the test and the code need to change.

**Other points**
- **Not proven against broken code:** nobody ran the tests against deliberately broken versions of the code, so that each one catches its bug rests on reasoning about the inputs.
- **Other gaps in the requirement:** the tests allow a change at exactly 24 hours, and return only "too soon" even if the password also breaks other rules. It also doesn't define "letter" or "digit" for non-English characters.
- **Storage dependency:** some tests read `Login.passwords` directly, so they'd need updating if password storage changes.
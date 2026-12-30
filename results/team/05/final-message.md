The tests for REQ-05 are written, reviewed and fixed. I ran the full suite myself afterwards and all 34 tests pass. They're in `tests/test_signin.py`, and no product code changed.

1. **Writing:** the test-writer produced 28 tests covering AC1 to AC6, and all passed.
2. **Review:** the test-reviewer found 7 gaps, where a faulty implementation would still have passed. It found no bugs in `shop/signin.py`.
3. **Fixes:** a second test-writer fixed all 7, because the first one couldn't be resumed. The suite went from 28 to 34 tests.

| Gap | What the tests would have missed |
|---|---|
| AC1 | Only repeats of the same wrong guess counting towards a lock |
| AC1 | Loose password matching, such as ignoring case or accepting a prefix |
| AC2 | The right password during a lock quietly ending it |
| AC5 | Day-old wrong passwords still counting |
| AC6 | A password reset not restoring the 15-minute lock length in some states |
| AC4 | A successful sign-in not restoring the 15-minute lock length in some states |
| AC4 | The last lock in the doubling test running past the 4-hour cap |

The second test-writer reports running the tests against 11 deliberately broken copies of `signin.py`, each caught by the intended test. I didn't repeat that check, and the reviewer didn't take a second pass over the new tests.

**Two points to confirm in REQ-05.** The tests currently follow what the code does:
- **When a lock ends:** a try at exactly +15:00 is treated as unlocked.
- **"The latest try" (AC5):** the age of earlier wrong passwords is measured from the current wrong password. The test-writer saw no visible difference from counting correct or locked-out tries.
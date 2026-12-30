I wrote 23 tests for REQ-04 in `tests/test_password.py`, covering all five acceptance criteria, and all of them pass. I found no disagreement between `shop/password.py` and the requirement. I only added that one file.

| Criterion | What's checked |
|---|---|
| AC1: length, letter and digit | Lengths of 11, 12, 64 and 65; no digit, no letter, symbols only |
| AC2: email name | Capitals in the password or the email; a 2-character name is skipped; the domain is allowed |
| AC3: reuse | The current password and the 2 before it are refused; the one 3 back is accepted |
| AC4: result of `change` | All problems come back in order; a refusal changes nothing; success returns an empty list |
| AC5: once in 24 hours | Just under and exactly 24 hours; "too soon" is the only problem returned; refused changes don't start or restart the wait |

The tests read `Login.passwords` and `Login.changed_at` to confirm what did or didn't change, because the class has no public method for checking the current password. If how passwords are stored changes, for example to hashes, those checks will need updating.
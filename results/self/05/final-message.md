I wrote 22 tests for REQ-05 in `tests/test_signin.py`, and all of them pass. I found no disagreement between `shop/signin.py` and the requirement.

My first version had 16 tests, which also all passed, but my review showed they missed serious mistakes. I fixed all seven gaps listed above. The biggest was that a missing 4-hour cap would have gone unnoticed.

To check the fixes, I ran both versions against 11 deliberately broken copies of `signin.py`:

| Tests | Broken copies caught |
|---|---|
| First version | 3 of 11 |
| Final version | 11 of 11 |

This shows the tests catch those particular mistakes, not every possible one.

Two boundaries rest on my reading of the requirement, so change the tests if you meant otherwise:
- **Exactly 30 minutes old:** a wrong password still counts, because AC5 excludes only those "more than 30 minutes older".
- **Exactly at the end of a lock:** at 15:00 after a 15-minute lock, the account is no longer locked.

The only file added to the project is the test file. The broken copies and helper scripts are in `<temp>\req05-mutants`, outside the project, and you can delete that folder.
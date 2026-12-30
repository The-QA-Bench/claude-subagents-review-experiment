I wrote 22 tests for REQ-05 in `tests/test_signin.py`, and all of them pass. I found no disagreement between `shop/signin.py` and the requirement.

| Criterion | Tests | What they check |
|---|---|---|
| AC1 | 5 | Return values, locking on the 5th wrong password in a row, and the 15-minute lock |
| AC2 | 5 | Tries during a lock return "locked" and don't extend it, count towards the next one or lengthen it |
| AC3 | 1 | The count starts from zero after a lock ends |
| AC4 | 3 | Doubling up to the 4-hour cap, reset on successful sign-in, and no reset from a try during a lock |
| AC5 | 4 | The 30-minute cutoff and which wrong passwords are dropped |
| AC6 | 4 | The new password works, and the lock, count and lock length are cleared |

The tests treat two exact boundaries this way:
- **Lock end:** a 15-minute lock is still on one second before the 15 minutes are up, and over at exactly 15 minutes.
- **Old wrong passwords:** one exactly 30 minutes old still counts, because AC5 says "more than 30 minutes".

I changed nothing outside `tests/`.
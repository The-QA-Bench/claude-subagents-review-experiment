I had the tests written, reviewed and then fixed for all 8 gaps the reviewer found. The suite now has 56 tests (43 original plus 13 new), and I re-ran it myself: all pass. Only `tests/test_grooming.py` was written; `shop/grooming.py` wasn't changed, and no failures against AC1–AC5 turned up.

The original test-writer couldn't be resumed for the fixes, so a second test-writer did them from the full list of gaps.

| Gap | What the tests had missed |
|---|---|
| 1 (AC2) | Overlaps when the diary has several bookings |
| 2 (AC5) | Cancelling a booking other than the first |
| 3 (AC4) | Moving a booking other than the first |
| 4 (AC5) | Fees at or after the start time |
| 5 (AC4) | Moving onto the same customer's other booking |
| 6 (AC1, AC4) | A large booking keeping its 90 minutes after a move |
| 7 (AC1) | The booking window for large pets |
| 8 (AC5) | Late fees on large bookings |

The second test-writer reports that it put faulty versions of the code in copies outside the project, and the suite caught each one. I didn't repeat that check, and the reviewer didn't look at the new tests. Those copies are still in `<temp>\tmp.4QoMGN2RaJ`.

**Questions for whoever owns REQ-09:**
- **Started or finished bookings:** can they be cancelled or moved? The code allows it and charges £10. The gap 4 tests assume that's correct (noted in a comment), so change them if it isn't.
- **Already cancelled bookings:** what should a second cancel or a move do? The reviewer found that the code returns a fee again, and "moves" the booking without putting it back in the diary. The requirement doesn't cover this, and it looks worth fixing.
- **Smaller points:** the requirement also doesn't say which message wins when several rules are broken, or whether a late "move" to the same time should cost £10. Nor does it say how daylight-saving changes affect the 24-hour and 14-day limits.
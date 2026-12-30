**Review of `tests/test_grooming.py` against REQ-09**

There are 8 gaps. I worked out each faulty implementation by reading the tests; I did not run any of them. I found no place where the current `shop/grooming.py` breaks an acceptance criterion. No files were changed.

Files are under `<project>`:
- `requirements\REQ-09.md`
- `shop\grooming.py`
- `tests\test_grooming.py`

## Test gaps, most serious first

**1. AC2: overlap is never tested with more than one existing booking.**
- **Slips through:** `if others and all(overlaps(b) for b in others)` in place of `any(...)`, which allows double-booking once the diary has two separate entries. Checking only `others[0]` or `others[-1]` also passes.
- **Test:** Book three separate slots for different customers. Try to book over the middle one and expect `TAKEN`. Repeat for the first and last.

**2. AC5: every cancel test cancels the first or only booking.**
- **Slips through:** `cancel` does `self.bookings.pop(0)` whichever booking is passed in, so it removes someone else's slot.
- **Test:** Book Sam, then Alex, then Jo. Cancel Alex's and assert the list is exactly `[sam, jo]`. Then rebook Alex's time.

**3. AC4: every move test moves the first booking in the diary.**
- **Slips through:** `others = self.bookings[1:]`, or writing the new time to `self.bookings[0]`. A later booking would then clash with itself, or the wrong booking would move.
- **Test:** Book Sam, then Alex. Move Alex's by 30 minutes. Assert that it succeeds, Alex's time changed and Sam's did not.

**4. AC5: no cancel or move happens at or after the start time.**
- **Slips through:** `fee = 1000 if timedelta(0) < start - now < 24h else 0`, or `abs(start - now) >= 24h` meaning free. A no-show could then cancel for nothing.
- **Test:** Cancel at `START` and at `START + HOUR` and expect 1000. A second case at `START + 2 * DAY` catches the `abs` version. Do the same for `move`. This assumes these actions are allowed at all (see question A).

**5. AC4 with AC2: no move targets the same customer's other booking.**
- **Slips through:** `move` leaves all of that customer's bookings out of the overlap check, not only the one being moved.
- **Test:** Sam books `START` and `START + DAY`. Move the second onto `START`, expect `TAKEN` and no change.

**6. AC1 and AC4: a large booking's length is not checked after a successful move.**
- **Slips through:** `move` also resets `booking["large"] = False`. `test_moved_large_booking_keeps_its_90_minute_length` checks only `start` after the move.
- **Test:** Move a large booking. Then expect `TAKEN` at new start + 89 minutes and success at + 90.

**7. AC1: the booking window is only tested with normal pets.**
- **Slips through:** the 14-day limit is applied to the slot's end (`end - now <= 14 days + 60 minutes`), so a large pet cannot book exactly 14 days ahead.
- **Test:** A large booking at exactly `NOW + 14 * DAY` is accepted. Add the large-pet cases at `+ 1 second` and at the 2-hour boundary.

**8. AC5: fees are only tested on normal bookings (minor).**
- **Slips through:** a large booking is charged a different late fee, such as 1500.
- **Test:** Late cancel and late move of a large booking both return 1000.

## Questions about the requirement (not test gaps)

- **A.** Can a booking that has started or finished be cancelled or moved? The code allows both, charging £10. `test_moving_a_started_booking_cannot_exceed_the_limit` also relies on moving a started booking being a normal operation.
- **B.** If a request breaks several rules (for example, the slot is taken and the customer already has 3), which message should show? The code checks window, then overlap, then limit. No test fixes that order.
- **C.** Does a late "move" to the same time cost £10? The code charges it.
- **D.** Are "24 hours" and "14 days" elapsed time or local clock and calendar time? They can differ across a daylight-saving change, and the code and tests use naive datetimes.
- **E.** What should happen on cancelling or moving an already cancelled booking? The code returns a fee again for a second cancel, and "moves" a cancelled booking without putting it back in the diary.

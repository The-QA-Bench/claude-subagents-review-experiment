I wrote 33 tests for REQ-09 in `tests/test_grooming.py`, and all of them pass. I found no place where `shop/grooming.py` disagrees with the requirement.

| Criterion | What's checked |
|---|---|
| **AC1** | 60- and 90-minute slot lengths, both ends of the booking window (exactly on the limit and one second outside), a past time, and the error message |
| **AC2** | Each kind of overlap, and back-to-back bookings on either side |
| **AC3** | The third booking is allowed and the fourth refused; the limit is per customer; started and cancelled bookings don't count |
| **AC4** | The window, clash and limit rules on `move`; no clash with itself or counting towards its own limit; a refused move changes nothing |
| **AC5** | The fee for both cancel and move at exactly 24 hours and just under; a move's fee depends on the old time; cancelled slots can be rebooked |

One test rests on my reading of AC3 and AC4 together: `test_move_that_would_make_a_fourth_upcoming_booking_is_refused`. If a customer has 3 upcoming bookings and tries to move an already-started one into the future, the test expects "You already have 3 bookings". If started bookings shouldn't be movable at all, the requirement needs to say so.

I only added that one file. To run it: `python -m unittest tests.test_grooming`.
# REQ-09: Grooming bookings

As a pet owner, I want to book a grooming slot, so that my pet looks its best.

Code: `shop/grooming.py`

## Acceptance criteria

- **AC1.** A slot is 60 minutes, or 90 minutes for a large pet. It can be booked from 2 hours to 14 days ahead, both included. Otherwise: "Choose a time from 2 hours to 14 days ahead".
- **AC2.** There is one table. Bookings can't overlap: "This slot has just been taken". One may start exactly when another ends.
- **AC3.** A customer can have at most 3 bookings that haven't started yet. One more shows "You already have 3 bookings".
- **AC4.** `move` changes the time of a booking. All the rules above apply to the new time, but the booking doesn't clash with itself or count towards its own limit. If the move is refused, the booking stays as it was.
- **AC5.** Cancelling or moving is free 24 hours or more before the booking starts. Later than that, it costs £10.00. A cancelled slot can be booked again.

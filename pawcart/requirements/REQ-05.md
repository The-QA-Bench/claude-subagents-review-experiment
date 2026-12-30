# REQ-05: Sign-in lock

As a customer, I want my account locked after wrong passwords, so that nobody can guess their way in.

Code: `shop/signin.py`

## Acceptance criteria

- **AC1.** `sign_in` returns "ok" for the right password and "wrong password" for a wrong one. The 5th wrong password in a row returns "locked" and locks the account for 15 minutes.
- **AC2.** While it is locked, every try returns "locked" and has no other effect.
- **AC3.** When a lock ends, the count of wrong passwords starts again from zero.
- **AC4.** If the account is locked again without a successful sign-in in between, each lock lasts twice as long as the one before: 15, 30, 60 minutes, and so on, up to 4 hours. A successful sign-in resets this to 15 minutes.
- **AC5.** Wrong passwords more than 30 minutes older than the latest try don't count towards the 5.
- **AC6.** `reset_password` sets a new password, ends any lock, and clears the count and the lock length.

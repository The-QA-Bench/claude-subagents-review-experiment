# REQ-04: Changing a password

As a customer, I want clear password rules, so that my account is protected.

Code: `shop/password.py`

## Acceptance criteria

- **AC1.** A new password is 12 to 64 characters long, with at least one letter and one digit. Problem texts: "Use 12 to 64 characters" and "Use a letter and a digit".
- **AC2.** It doesn't contain the part of the email before the @, whatever the capital letters. This rule is skipped when that part is shorter than 3 characters. Problem text: "Don't use your email name".
- **AC3.** It isn't the current password or either of the 2 before it. Problem text: "Don't reuse a recent password".
- **AC4.** `change` returns every problem, in the order above, and changes nothing if there are any. If there are none, it changes the password and returns an empty list.
- **AC5.** A customer can change their password once in 24 hours. Too soon, the only problem returned is "You changed your password recently". A refused change doesn't count.

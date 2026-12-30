# REQ-02: Discount codes

As a shopper, I want to use a discount code, so that I pay less.

Code: `shop/discount.py`

## Acceptance criteria

- **AC1.** A code takes off a percentage or a fixed amount. `discount(...)` returns the amount taken off, in pence.
- **AC2.** Sale items are never discounted, but they do count towards a code's minimum spend. Below the minimum: "Spend £X or more to use this code", with pounds and pence.
- **AC3.** The discount is worked out on the total of the items that aren't on sale, rounded down to a whole penny. It is never more than that total.
- **AC4.** A percentage code can have a cap, the most it can take off.
- **AC5.** A code works up to and including its end date. After that: "This code has expired". Some codes work only on a customer's first order. Otherwise: "This code is for first orders". An unknown code: "This code isn't valid".
- **AC6.** If several messages apply, show the first of: not valid, expired, first orders, minimum spend.

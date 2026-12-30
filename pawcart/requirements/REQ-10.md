# REQ-10: Loyalty points

As a regular customer, I want to earn points, so that I'm rewarded for coming back.

Code: `shop/points.py`

## Acceptance criteria

- **AC1.** A delivered order earns 1 point for every full £1, worked out for each order. Gold members earn double points. A customer is Gold once their delivered orders, less refunds, come to £500.00 or more. The order that takes them there earns normal points.
- **AC2.** Points last 365 days. They can still be used on day 365 after they were earned, but not later.
- **AC3.** `swap` turns every full 100 points into £5.00 vouchers at once and returns their value in pence. Points left over are kept. The oldest points are used first. With fewer than 100: "You need 100 points".
- **AC4.** When an order is refunded, the points it earned that haven't been used or run out are taken away. Points from other orders aren't touched.
- **AC5.** Delivering or refunding the same order twice has no extra effect.

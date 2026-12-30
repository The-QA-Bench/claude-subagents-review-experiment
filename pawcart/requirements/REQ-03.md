# REQ-03: Delivery charges

As a shopper, I want to see the delivery charge, so that there are no surprises.

Code: `shop/delivery.py`

## Acceptance criteria

- **AC1.** Standard delivery costs £3.95, and is free when the basket is £40.00 or more after any discount. Express costs £6.95 and is never free.
- **AC2.** Delivery to a remote area adds £4.00, even when standard delivery is free. Express isn't available there: "Express isn't available in your area".
- **AC3.** Oversized items add £5.00 once for the whole basket, however many there are.
- **AC4.** Members pay half the total delivery charge, extras included, rounded down to a whole penny.
- **AC5.** When standard delivery isn't free, the message is "Spend £X more for free delivery", where X is the amount still needed. Otherwise there is no message.
- **AC6.** A basket with only gift cards has no charge and no message. Gift cards don't count towards the £40.00.

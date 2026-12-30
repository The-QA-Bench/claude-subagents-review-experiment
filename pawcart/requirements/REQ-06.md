# REQ-06: Returning items

As a shopper, I want to return items, so that I get my money back.

Code: `shop/returns.py`

## Acceptance criteria

- **AC1.** Items can be returned up to and including 30 days after delivery, or 60 days for members. Later: "The return window has closed".
- **AC2.** An order line can be returned in parts. Returning more than is left shows "You can return up to N", where N is what is left.
- **AC3.** The refund is what the customer paid. If the line had a discount, it is shared equally between the items, each refund is rounded down to a whole penny, and the return that empties the line gets whatever is left of the money paid.
- **AC4.** Refunds go to the card. Sale items, and anything returned after day 30, are refunded as store credit.
- **AC5.** Opened food can't be returned: "Opened food can't be returned". Other opened items can.
- **AC6.** A refused return changes nothing. If several messages apply, show the first of: window closed, opened food, too many.

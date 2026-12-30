I wrote 32 tests for REQ-10 in `tests/test_points.py`, and all of them pass. I found no places where `shop/points.py` disagrees with the requirement.

| Criterion | What the tests check |
|---|---|
| **AC1** Earning and Gold | Full pounds counted per order, the £500.00 boundary (and 1p below it), the order that reaches Gold earning normal points, and refunds removing Gold |
| **AC2** Expiry | Points usable on day 365 but not on day 366, with each order expiring by its own date |
| **AC3** Swap | £5.00 per 100 points, several vouchers at once, leftovers kept, oldest used first, expired points left out, and the exact error message |
| **AC4** Refunds | Only the refunded order's unused points are removed, including when they were partly used or had expired |
| **AC5** Repeats | A second delivery or refund changes neither the balance, the expiry date nor Gold status |

One test failed on the first run because I had worked out the points wrongly in the test itself. I fixed the test, and I changed nothing outside `tests/`.

The requirement doesn't say what should happen when you refund an order that was never delivered. The code currently raises a `KeyError`, and I didn't write a test for it. If that case can happen, such as an order cancelled before delivery, add the expected behaviour to REQ-10.
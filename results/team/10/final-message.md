All 12 gaps the reviewer found now have tests, and one of them exposes a real bug. I re-ran `tests/test_points.py`: 50 tests, 49 pass, 1 fails.

**The bug (AC3, "oldest points are used first")**

`_usable()` in `shop/points.py` spends points in the order deliveries were recorded, not by delivery date. In the failing test:

1. Order B (8000, dated day 100) is recorded first.
2. Order A (8000, dated day 0) is recorded second.
3. A swap on day 100 spends B's points before A's.
4. A's leftover points then expire, so the balance on day 366 is 0 instead of 60.

The customer loses 60 points. This can only happen if a delivery can be recorded late or backdated, and REQ-10 doesn't say whether it can.

I left the test failing and didn't touch `shop/points.py`, since you asked for tests. The fix is to sort by date in `_usable()`; the test-writer tried that on a temporary copy and all 50 tests passed. I can apply it if you like.

**How the work went**
- **Review:** the reviewer only read the code. It found the bug above and 11 other places where a wrong implementation would have passed the original 38 tests.
- **Fixes:** the original test-writer couldn't be resumed, so a new one added the 12 tests. It reported that each one fails against the wrong implementation it targets.

**Questions REQ-10 leaves open (no tests settle these)**
- **Refund before delivery:** refunding an order that hasn't been recorded raises `KeyError`, and a later delivery of it still earns points.
- **Late-recorded orders and Gold:** which order takes a customer to Gold, and so which later orders earn double, also depends on recording order rather than date.
- **Partial refunds:** `refunded()` takes only an order ID, so the tests treat every refund as covering the whole order.
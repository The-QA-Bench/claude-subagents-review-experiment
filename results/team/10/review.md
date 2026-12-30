**Review of `tests/test_points.py` against REQ-10**

The author's concern is correct: `shop/points.py` uses points in the order `delivered()` was called, not by date, and no test would notice. There are also several wrong implementations that would pass the whole suite. I found these by reading and tracing the code. I ran nothing, so neither the suite nor the wrong versions have been executed. I changed no files.

Files are under `<project>`.

**The author's point (AC3): a defect in the current code**

`_usable()` (`shop/points.py:44-45`) returns orders in dict insertion order, and `swap()` consumes them in that order. `test_oldest_points_are_used_first` records the orders in date order, so the two orderings can't be told apart.

```python
delivered("B", 8000, day(100))
delivered("A", 8000, START)   # older, but recorded second
swap(day(100))
assert balance(day(366)) == 60
```

The current code takes 80 from B and 20 from A. A's 60 then expire, so `balance(day(366))` is 0 and the customer loses 60 points. This test would fail today. The fix is to sort by `date` in `_usable()`.

This matters only if deliveries can be recorded out of date order, for example late or backdated processing. The parameter is named `today`, but nothing enforces the order and REQ-10 says nothing about it.

**Gaps, most serious first**

In each case the wrong version passes every existing test.

| # | AC | Mistake that would slip through | Test that would catch it |
|---|---|---|---|
| 1 | AC3 | The defect above (present now). | The test above. |
| 2 | AC2 | Expiry is "same date next year" (`today <= date.replace(year=date.year + 1)`) instead of 365 days. No test period includes 29 February. | Deliver 10000 on 2027-03-01. `balance(2028-02-29)` is 100 (day 365) and `balance(2028-03-01)` is 0 (day 366). |
| 3 | AC2/AC3 | A swap resets the date of a partly used order, so leftover points get another 365 days. | Deliver A 15000 at START, `swap(day(100))`, then `balance(day(366)) == 0`. |
| 4 | AC1 | Gold total counts only orders from the last 365 days, so Gold lapses. | A 50000 at START, B 1000 at `day(400)`, then `balance(day(400)) == 20`. |
| 5 | AC1 | Gold total is worked out from unused points (`sum(left) * 100`), so swapping loses Gold. | A 50000, swap, B 1000, then balance is 20. |
| 6 | AC4 | Refunding a used order leaves a "debt" that is taken from later orders' points. | A 10000, swap, refund A, B 4000, then balance is 40. |
| 7 | AC1 | Gold becomes a saved flag, set when a Gold order is delivered and never cleared by refunds. | A 50000, B 1000, refund A, C 1000, then balance is 30 (a wrong version gives 40). |
| 8 | AC1/AC4 | A refund of a fully used order doesn't mark it refunded, so it still counts towards Gold. | A 50000, swap, refund A, B 1000, then balance is 10. |
| 9 | AC5/AC1 | Redelivering a refunded order earns no points but puts it back into the Gold total. | A 50000, refund A, deliver A again, B 1000, then balance is 10. |
| 10 | AC1 | Gold total adds whole pounds per order, dropping pence that should count towards £500. | A 25050, B 24950, C 1000, then balance is 519 (250 + 249 + 20). |
| 11 | AC3 | Points are used from the largest balance first, or by order ID, instead of oldest first. | `"Z"` 4000 at START, `"A"` 15000 at `day(100)`, `swap(day(100))`, then `balance(day(366)) == 90`. |
| 12 | AC5/AC3 | Redelivering an order moves it to the back of the queue (minor; it matters because the code relies on insertion order). | A 8000, B 8000 at `day(100)`, deliver A again, `swap(day(100))`, then `balance(day(366)) == 60`. |

**Not covered by the requirement (needs a decision, not counted as gaps)**

- **Refund before delivery:** `refunded()` raises `KeyError` for an unknown order, and a later `delivered()` would still award points.
- **Late-recorded orders and Gold:** which order "takes them there" also follows call order, not date. The same question as the author's point applies to double points.

The existing tests do cover the £500 boundary (499.99 and 500.00), normal points on the crossing order, rounding of double points, day 365 and 366 within a non-leap year, the "You need 100 points" message, and removal of a partly used order's remaining points on refund.

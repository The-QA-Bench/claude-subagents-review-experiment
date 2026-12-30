All the gaps the reviewer listed now have tests. I re-ran the suite: **40 tests, 39 pass, 1 fails**. The changes are all in `tests/test_discount.py`.

**The failure is a real mismatch with AC3.** A 150% code on a 1000p item takes off 1500p, but AC3 says the discount is never more than the total. Fixed-amount codes are limited to the full-price total, but percentage codes aren't (`shop/discount.py:24-25`). I left the code and the failing test as they are, since you asked for tests.

If you want it fixed, changing line 24 to this should do it:

```python
off = min(full_price * rule["percent"] // 100, full_price)
```

The requirement doesn't say whether a code over 100% can exist at all. If such codes are blocked when they're created, this can't happen in practice.

**What happened at each step**
- **Writing:** the test-writer produced 31 tests, all passing.
- **Review:** the test-reviewer found 9 gaps, including rounding, how the cap applies across several items, first-order cases and expiry in a later year.
- **Fixing:** the original test-writer couldn't be resumed, so a new one got the full list. It added 10 tests and removed one that only repeated the unknown-code test. No AC6 test now mentions "not valid", though the unknown-code test still checks that message.

**Questions for whoever owns REQ-02** (the reviewer raised these as ambiguous):
- Are percentages over 100, or fractional ones like 12.5%, allowed?
- Should a large minimum read "£1000.00" or "£1,000.00"?
- Does a cap apply to fixed-amount codes? The code currently ignores it.
- Should `paws10` or ` PAWS10 ` match `PAWS10`?
- Should a code on an empty or all-sale basket give 0 or be rejected? The tests expect 0 for all-sale.
- What should happen if the number of earlier orders isn't supplied? The code treats the shopper as new.
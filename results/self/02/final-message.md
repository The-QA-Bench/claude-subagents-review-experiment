I wrote 33 tests for REQ-02 in `tests/test_discount.py`. **32 pass and 1 fails, because the code breaks AC3.**

**The failure:** a 150% code on a basket with £10 of full-price items takes off £15 (1500 pence). AC3 says the discount is never more than the full-price total, so it should be £10. Fixed-amount codes are limited correctly, but percentage codes in `shop/discount.py:24-25` aren't.

I left the code unchanged, as only `tests/` was in scope. The fix is to replace line 25 with `return min(off, rule.get("cap", off), full_price)`; all 33 tests passed with that change on a temporary copy. If codes over 100% can never be created, the risk is only theoretical, but nothing in this function prevents them.

**Review of my first 28 tests** (they all passed, but missed these, most serious first):

| # | Criterion | Mistake that would have slipped through | Test added |
|---|---|---|---|
| 1 | AC3 | A percentage over 100 takes off more than the full-price total | A 150% code is limited to the full-price total (the failing test) |
| 2 | AC2 | Minimum spend is only checked for percentage codes | A fixed-amount code below its minimum is refused |
| 3 | AC5 | Only customers with exactly one earlier order are refused | A first-order code is refused after 5 orders |
| 4 | AC5 | `first_order: False` is treated as first-order only | That code works for a returning customer |
| 5 | AC5 | A customer is treated as returning when `orders_before` is left out | A first-order code works without it |

All five gaps are now covered. For gaps 2–5, I put each mistake into a temporary copy of the code and the tests caught it.

**AC6:** an unknown code has no end date, minimum or first-order setting, so no other message can really apply alongside "This code isn't valid". The test for that case only checks that an unknown code gets that message, even with an empty basket and earlier orders.
**Review of `tests/test_discount.py` against REQ-02**

The main paths, the exact message texts, the end-date and minimum-spend boundaries and the AC6 ordering are well covered. There are gaps in rounding, the cap, the never-more-than-total rule and first orders. I worked these out by reading the code and did not run anything.

Paths are under `<project>\`: `tests\test_discount.py`, `requirements\REQ-02.md`, `shop\discount.py`.

## Gaps, most serious first

**1. AC3, floating-point rounding can lose a penny**
- Wrong code that passes: `off = int(full_price * (rule["percent"] / 100))`
- Effect: 29% of 100p returns 28 instead of 29. Every percentage in the tests (10 and 100) happens to come out right.
- Test: `self.assertEqual(apply({"percent": 29}, [item(100)]), 29)`

**2. AC4, cap applied to each line instead of the whole discount**
- Wrong code that passes: `off = sum(min(i["price"] * i["quantity"] * p // 100, cap) for i in full_price_items)`, rounding left aside. All three cap tests use a single line.
- Effect: two 10000p lines with a 1000p cap take off 2000p. To keep the rounding test passing, the wrong code can floor the total when there is no cap and use per-line capping only when there is one.
- Test: `self.assertEqual(apply({"percent": 10, "cap": 1000}, [item(10000), item(10000)]), 1000)`

**3. AC3, "never more than that total" is untested for percentage codes, and the current code breaks it**
- `shop\discount.py` lines 24-25 do not limit a percentage to `full_price`. `{"percent": 150}` on 1000p returns 1500.
- Only fixed amounts and exactly 100% are tested.
- Test: `self.assertEqual(apply({"percent": 150}, [item(1000)]), 1000)`. This should fail against the current code.
- Whether a code over 100% can exist at all is open (see below).

**4. AC5, first-order code with more than one earlier order**
- Wrong code that passes: `if rule.get("first_order") and orders_before == 1:`
- Only 1 earlier order is tested for rejection.
- Test: `assertRejected(FIRST_ORDERS, {"amount": 500, "first_order": True}, [item(2000)], orders_before=5)`

**5. AC5, `first_order: False` treated as first-order only**
- Wrong code that passes: `if "first_order" in rule and orders_before > 0:`
- Test: `self.assertEqual(apply({"amount": 500, "first_order": False}, [item(2000)], orders_before=3), 500)`

**6. AC5, expiry that ignores the year**
- Wrong code that passes: `if (today.month, today.day) > (rule["ends"].month, rule["ends"].day):`
- Every date tested is in 2026.
- Test: `assertRejected(EXPIRED, {"amount": 500}, [item(2000)], today=date(2027, 1, 1))`

**7. AC2, all-sale basket below the minimum**
- Wrong code that passes: `if all(i["sale"] for i in items): return 0`, placed before the minimum check.
- Test: `assertRejected("Spend £25.00 or more to use this code", {"amount": 500, "minimum": 2500}, [item(1000, sale=True)])`

**8. AC4, cap value ignored (minor)**
- Wrong code that passes: `return min(off, 1000) if "cap" in rule else off`
- Every cap test uses 1000.
- Test: `self.assertEqual(apply({"percent": 10, "cap": 300}, [item(20000)]), 300)`

**9. AC5, expiry and first-order never tried on a percentage code (minor, less likely mistake)**
- Wrong code that passes: both checks made only when `"amount" in rule`.
- Test: the day-after and returning-customer rejections repeated with `{"percent": 10}`.

**A test that cannot check what it names:** `test_not_valid_is_shown_when_other_problems_could_apply` (line 164) looks up `NOPE`, which has no rule, so no other message could apply to it. It only repeats the unknown-code test. This is harmless, since AC6's "not valid first" follows from there being no rule.

## Ambiguities in the requirement (not counted as test gaps)

- **Percentages over 100:** AC3 says the discount is never more than the total, but not whether such a code is valid input. This affects gap 3.
- **Thousands separator:** should a £1,000 minimum read "£1000.00" or "£1,000.00"? Tests stop below £100.
- **Whole pounds:** "with pounds and pence" reads as "£25.00", which the tests assume. This is reasonably clear.
- **Cap on a fixed-amount code:** AC4 mentions caps only for percentage codes. The current code ignores a cap on an amount code.
- **Code matching:** nothing says whether `paws10` or a code with surrounding spaces should match `PAWS10`.
- **Nothing to discount:** on an all-sale or empty basket that meets the conditions, should the code return 0 or be rejected? The tests assume 0 for all-sale.
- **Fractional percentages** such as 12.5: not addressed. With a float, the current `//` returns a float rather than whole pence as an int.
- **Omitted `orders_before`:** the code defaults it to 0, treating the shopper as new. The requirement does not say, and no successful first-order test relies on the default.

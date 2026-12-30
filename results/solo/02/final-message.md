I wrote 25 tests in `tests/test_discount.py`, covering all six acceptance criteria. 24 pass and 1 fails. I left the failing test in because the code disagrees with the requirement, and I changed nothing outside `tests/`.

**The failure:** `test_percentage_over_100_never_takes_off_more_than_the_total`
- **Requirement:** AC3 says the discount is never more than the total of the items that aren't on sale.
- **Code:** a 150% code on a £10.00 basket takes off £15.00 (`1500 != 1000`).
- **Cause:** in `shop/discount.py`, the fixed-amount branch is limited to the full-price total, but the percentage branch is only limited by `cap`.
- **How likely:** it only happens if a code is set up with more than 100%. The requirement doesn't say whether such a code can exist.

If it can, the fix is to limit the percentage result to `full_price` as well. If codes over 100% are rejected when they're created, somewhere outside this module, you can delete the test.
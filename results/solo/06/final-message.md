I wrote 29 tests for REQ-06 in `tests/test_returns.py`, covering all six acceptance criteria, and all of them pass. I changed nothing outside `tests/`.

| Criterion | What the tests check |
|---|---|
| AC1: return window | Day 0, days 30 and 31 for non-members, and days 31, 60 and 61 for members |
| AC2: partial returns | Returning in parts, and the "You can return up to N" message, including N = 0 |
| AC3: refund amount | Rounding down, the last return getting the leftover pennies, and a refused return not affecting later refunds |
| AC4: card or store credit | Full-price and sale items, and days 30 and 31 |
| AC5: opened items | Opened food refused; unopened food and opened non-food accepted |
| AC6: refusals | Message priority for each combination; every refusal test also checks that the line is unchanged |

**A gap outside the criteria:** `return_items` accepts a negative quantity. I tried -1 on a 1000p line of 4 items: it returned a refund of -250p and left the line with `returned = -1`. That would let someone later return more items than were bought. REQ-06 doesn't say what should happen here, so I didn't write a test for it. If shoppers or other code can pass a quantity of zero or less, add a rule to the requirement saying it must be refused, and I can write the test for it.

**One reading of AC3:** I took "each refund is rounded down" to mean the total for each return is rounded down once, not each item separately. For example, returning 2 of 3 items on a 1000p line refunds 666p, which is what the code does.
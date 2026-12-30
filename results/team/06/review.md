**REQ-06 test review**

Files are under `<project>`: `requirements\REQ-06.md`, `shop\returns.py` and `tests\test_returns.py`.

I changed nothing. I had no way to run code here, so the faulty variants below were traced by hand against the tests, not executed. I found no case where the current `shop\returns.py` breaks an acceptance criterion as I read it (see ambiguity A1 and the note on quantities at the end).

The boundaries are well covered: days 30/31 and 60/61, every pairing in the message order, and unchanged state after each of the three refusals. The gaps are in combinations the tests never try.

**Gaps, most serious first**

1. **AC3: a multi-item part return followed by the emptying return can over-refund.**
   - Faulty code that passes: it pays `paid * quantity // self.quantity` but records `self.refunded += (paid // self.quantity) * quantity`.
   - Effect: on 200p for 3 items, returning 2 then 1 pays 133 + 68 = 201p, more than was paid.
   - Why it passes: no test returns several items as a part and then empties the line.
   - Test needed: `paid=200, quantity=3`, return 2 then 1, expect `[133, 67]`.

2. **AC4: the destination of a part return is never checked.**
   - Faulty code that passes: the part-refund branch always says `"card"`, and only the emptying branch applies the sale and day-30 rules.
   - Why it passes: every destination test returns the whole of a 1-item line.
   - Test needed: return 1 of 3 from a sale line, and 1 of 3 as a member on day 31. Both expect `"store credit"`.

3. **AC4: a member returning a sale item is never tried.**
   - Faulty code that passes: `"store credit" if days > 30 or (self.sale and not member) else "card"`.
   - Test needed: `sale=True`, `member=True`, day 5, expect `"store credit"`.

4. **AC5: opened food is only tried on day 5.**
   - Faulty code that passes: `if opened and self.food and days <= 30`, so a member can return opened food on days 31 to 60.
   - Test needed: `food=True`, `opened=True`, `member=True`, day 45, expect "Opened food can't be returned".

5. **AC4: opened items and food never have their destination checked.**
   - Faulty code that passes: `opened` or `self.food` also sends the refund to store credit.
   - Test needed: assert `to == "card"` for an opened non-food item and for unopened food, both full price on day 5.

6. **AC3: float rounding can lose a penny.**
   - Faulty code that passes: `int(self.paid * (quantity / self.quantity))`.
   - Effect: `29 / 100 * 100` evaluates to 28.999999999999996, so the refund is a penny short.
   - Test needed: `paid=100, quantity=100`, return 29, expect 29. This is lower priority because the quantities are unusual.

**Ambiguities in the requirement (not test gaps as such)**

- **A1. AC3, "each refund is rounded down".** This could mean each return or each item. For 2 of 3 items at 200p, it is 133p or 132p. The code and `test_several_items_are_rounded_down_once_per_return` assume per return, and the test says so in a comment. The product owner should confirm.
- **A2. AC2, zero or negative quantities.** The requirement says nothing about them. The code accepts them: `return_items(-1, ...)` on an unreturned line gives a negative refund and drives `returned` below zero. No test covers this. I would raise it even though no criterion forbids it; the expected message or error needs deciding first.
- **A3. AC1, a return dated before delivery.** The behaviour is not stated. The code accepts it.
- **A4. AC5, a multi-item return where only some items are opened.** `opened` applies to the whole request, and the requirement does not say how a mixed return should work.

I wrote the tests for REQ-06 in `tests/test_returns.py`, reviewed them, and closed the gaps. All 33 tests pass, and I found no place where `shop/returns.py` breaks the requirement.

For the review, I planted 13 deliberate bugs in a temporary copy of the code. The first 24 tests missed 9 of them; the 33 tests now catch all 13.

**Gaps found and fixed, most serious first**

| # | Rule | Mistake that would have slipped through | Test that now catches it |
|---|---|---|---|
| 1 | AC3 (refund amount) | Rounding one item's price and then multiplying: 2 of 3 items on 200p gives 132p, not 133p | `test_several_items_are_rounded_together_not_one_by_one` |
| 2 | AC3 | Rounding a running total: refunds of 66, 67, 67 instead of 66, 66, 68 | `test_each_return_is_rounded_down_on_its_own` |
| 3 | AC3 | Decimal (float) arithmetic losing a penny: 7 of 14 items on 122p gives 60p, not 61p | `test_exact_share_does_not_lose_a_penny` |
| 4 | AC6 (refusals change nothing) | A refusal wiping the earlier return or refund history; the tests only tried untouched order lines | `test_refusals_after_a_part_return_change_nothing` |
| 5 | AC4 (card or store credit) | Members always getting store credit, even within 30 days | `test_member_within_30_days_is_refunded_to_card` |
| 6 | AC4 | Members getting a card refund on sale items | `test_sale_item_is_store_credit_for_members_too` |
| 7 | AC5 (opened food) | Opened food accepted if it was a sale item | `test_opened_sale_food_is_refused` |
| 8 | AC5 | Opened food accepted from members | `test_opened_food_is_refused_for_members` |

I also added `test_what_is_left_adds_up_over_several_returns` for AC2 (partial returns). A wrong running count was already caught, but only by an AC3 test.

**One assumption to check:** for AC3, I read "each refund is rounded down" as rounding once per return, not once per item. That's why 2 of 3 items on 200p should refund 133p. If you meant per item, the code and test 1 would both need to change.

**Outside the requirement:** `return_items` accepts zero or negative quantities. Returning -1 of 4 items on 1000p gives a refund of -250p and leaves 5 available to return. REQ-06 doesn't say what should happen, so I didn't write a test for it. It's worth adding a rule if nothing else checks the quantity before it gets here.
I wrote `tests/test_basket.py`, reviewed it against REQ-01, and filled the gaps I found. All 39 tests pass, and I found nothing in `shop/basket.py` that contradicts the requirement. Nothing outside `tests/` was changed.

**Gaps found in the first 32 tests, most serious first.** All are now fixed.

| # | Rule | Mistake that would have slipped through | Test added |
|---|---|---|---|
| 1 | AC1, AC5 | `move_to_basket` refuses a total of exactly 20 | `test_move_can_make_exactly_20` |
| 2 | AC1, AC5 | `move_to_basket` refuses taking all of the stock | `test_move_can_take_all_of_the_stock` |
| 3 | AC3, AC5 | `move_to_basket` refuses the 10th different item | `test_move_can_fill_the_10th_place` |
| 4 | AC4 | The saved total is silently cut down to the stock level | `test_saved_total_can_exceed_stock` |
| 5 | AC2 | `update` checks the old plus new quantity against stock | `test_update_checks_only_the_new_quantity_against_stock` |
| 6 | AC2 | Updating to 0 also deletes the saved copy | `test_update_to_0_leaves_the_saved_copy` |
| 7 | AC6 | Saving an item that isn't in the basket creates a saved entry of 0 | `test_saving_or_moving_an_absent_item_changes_neither_list` |

I checked these by running the tests against deliberately broken copies of the module:
- **Gaps 1–4, 6 and 7:** the broken versions passed the original tests and now fail.
- **Gap 5:** the original tests caught one version of this mistake only by accident, so I added a direct test.
- **Gap 7:** my first attempt at this test still missed the mistake, and I corrected it.

**Two things REQ-01 doesn't say**, which you may want to settle:
- **Both limits broken:** asking for 21 of an item with 5 in stock could show either message. The code shows "Choose a quantity from 1 to 20", and no test fixes that choice.
- **Absent items:** calling `save_for_later` or `move_to_basket` on an item that isn't there raises a plain `KeyError`, not a `BasketError` with a message. The test only checks that both lists stay unchanged.
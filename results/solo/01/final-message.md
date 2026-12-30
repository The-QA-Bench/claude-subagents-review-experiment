I wrote 32 tests for REQ-01 in `tests/test_basket.py`, covering AC1 to AC6, and all of them pass. I found no disagreement between `shop/basket.py` and the requirement in the cases tested. I changed nothing outside `tests/`.

AC6 is checked on every refusal test: each one confirms the error message and that both the basket and the saved list are unchanged.

The requirement doesn't cover these cases, so I didn't write tests for them:

- **Missing items:** calling `save_for_later` on an item that isn't in the basket, or `move_to_basket` on one that isn't saved, raises a plain `KeyError` rather than a `BasketError`. If a shopper can trigger this, for example by clicking twice, you may want the requirement to say what should happen.
- **Adding zero or less:** `add` refuses it with "Choose a quantity from 1 to 20", even if the item is already in the basket.
- **Two rules broken at once:** for example, asking for 25 when only 5 are in stock. The code shows the 1 to 20 message first.
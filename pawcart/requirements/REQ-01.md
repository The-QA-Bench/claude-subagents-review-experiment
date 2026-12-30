# REQ-01: Basket and saved items

As a shopper, I want to change my basket and save things for later, so that I buy the right amount.

Code: `shop/basket.py`

## Acceptance criteria

- **AC1.** The basket holds 1 to 20 of an item, and never more than is in stock. Breaking the first rule shows "Choose a quantity from 1 to 20". Breaking the second shows "Only N left", where N is the stock.
- **AC2.** `add` adds to what is there. `update` replaces it, and updating to 0 takes the item out of the basket.
- **AC3.** The basket holds up to 10 different items. One more shows "Your basket is full".
- **AC4.** `save_for_later` moves an item, with its quantity, from the basket to the saved list. Saved items don't count towards any basket limit. If the item was already saved, the quantities are added together.
- **AC5.** `move_to_basket` moves the whole saved quantity back, adding it to any already in the basket. The basket rules apply.
- **AC6.** When something is refused, the basket and the saved list stay as they were.

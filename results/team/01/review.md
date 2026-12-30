**Review of `tests/test_basket.py` against REQ-01**

The tests have gaps. I found them by reading the code and reasoning through faulty variants; I ran nothing, and changed no files. Apart from the points at the end, I found no place where `shop/basket.py` breaks a written criterion. The faults below are ones that could be introduced without any test failing.

Files are under `<project>`:
- `requirements\REQ-01.md`
- `shop\basket.py`
- `tests\test_basket.py`

**Gaps, most serious first**

The snippets use the existing `setUp`, `fill_basket` and `assertRefused`. All should pass on the current code.

**1. AC3: the limit could count units instead of different items**
- **Fault:** `len(self.items) >= 10` becomes `sum(self.items.values()) >= 10`. A shopper with 10 of one food could not add a toy.
- **Why it survives:** `fill_basket` adds one of each, so units and items are equal. No test adds a new item to a basket that holds 10 or more units and expects success.
```python
def test_item_limit_counts_different_items_not_units(self):
    self.basket.add("food", 20)
    self.basket.add("toy", 1)
    self.assertEqual(self.basket.items, {"food": 20, "toy": 1})
```

**2. AC5: moving one item could wipe the whole saved list**
- **Fault:** `del self.saved[item]` becomes `self.saved.clear()`, losing everything else the shopper saved.
- **Why it survives:** every successful move test has only one saved item and expects `saved == {}`.
```python
def test_move_leaves_other_saved_items(self):
    self.save("food", 2)
    self.save("toy", 1)
    self.basket.move_to_basket("food")
    self.assertEqual(self.basket.saved, {"toy": 1})
```

**3. AC3: `update` could add an 11th item**
- **Fault:** `update` writes to `items` after checking only quantity and stock, skipping the full-basket check.
- **Why it survives:** `update` is only tested on a full basket with an item already in it.
```python
def test_update_cannot_add_an_eleventh_item(self):
    self.fill_basket()
    self.assertRefused(FULL_MESSAGE, self.basket.update, "item10", 1)
```

**4. AC2: updating to 0 could also delete the saved copy**
- **Fault:** the zero branch also runs `self.saved.pop(item, None)`.
- **Why it survives:** no test updates to 0 while the same item is saved.
```python
def test_update_to_zero_keeps_saved_copy(self):
    self.basket.add("food", 4)
    self.basket.save_for_later("food")
    self.basket.add("food", 2)
    self.basket.update("food", 0)
    self.assertEqual(self.basket.items, {})
    self.assertEqual(self.basket.saved, {"food": 4})
```

**5. AC1: adding 0 to an item already in the basket could be silently accepted**
- **Fault:** `quantity < 1` in `add` becomes `quantity < 0`.
- **Why it survives:** `add(..., 0)` is only tried on an absent item, where the total of 0 is refused anyway.
- **Weight:** this assumes adding 0 should be refused, as the code does now. AC1 does not say so outright.
```python
def test_add_refuses_zero_for_item_already_there(self):
    self.basket.add("food", 5)
    self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", 0)
```

**Lower priority**

These would only matter if the paths stopped sharing `_set`, or for edge behaviour the requirement barely covers.

**6. AC5 and AC1: a saved quantity over 20 is never moved into a basket that lacks the item.** A move that checks the limit only when merging would pass.
```python
def test_move_refuses_saved_quantity_over_twenty(self):
    self.save("food", 15)
    self.save("food", 15)
    self.assertRefused(RANGE_MESSAGE, self.basket.move_to_basket, "food")
```

**7. AC1 and AC2: `update` is never shown accepting 1, 20 or the whole stock.** An off-by-one limit specific to `update` would pass.
```python
def test_update_accepts_the_limits(self):
    self.basket.add("food", 2)
    for quantity in (20, 1):
        self.basket.update("food", quantity)
        self.assertEqual(self.basket.items["food"], quantity)
    self.basket.add("toy", 1)
    self.basket.update("toy", 5)
    self.assertEqual(self.basket.items["toy"], 5)
```

**8. AC2: updating an absent item to 0 is untested.** Changing `pop(item, None)` to `pop(item)` would raise `KeyError`. This assumes it should do nothing, as it does now.
```python
def test_update_absent_item_to_zero_does_nothing(self):
    self.basket.update("food", 0)
    self.assertEqual(self.basket.items, {})
```

**Questions for the requirement owner**

These have no agreed expected result, so settle them before writing tests.
- **Two rules broken at once (AC1, AC3):** `add("toy", 21)` with 5 in stock shows the 1 to 20 message, not "Only 5 left". An out-of-stock 11th item shows "Only 0 left", not "Your basket is full". The requirement gives no order, and no test fixes one.
- **Fractional quantities (AC1):** `add("food", 1.5)` is accepted by the current code. If quantities must be whole numbers and nothing upstream enforces it, this is a real defect that no test would catch.
- **Missing items (AC4, AC5):** `save_for_later` on an item not in the basket, and `move_to_basket` on one not saved, raise a bare `KeyError` rather than `BasketError`. Neither is tested.

**Review of `tests/test_delivery.py` against REQ-03**

The suite covers the main path of all six criteria, including the £39.99/£40.00 boundary, rounding down and the exact message text. There are still gaps. I worked these out by reading the code and tests; I could not run anything, so the "would still pass" claims are untested. No files were changed.

Inputs use the test helper `item(price, quantity=1, oversized=False, gift_card=False)`, with money in pence.

**Gaps, most serious first**

1. **AC5: no test checks the message for express, and the code may be wrong.**
   - **Below £40:** `quote([item(1000)], express=True)`. `shop/delivery.py` (lines 17-23) returns `message: None`. Read literally, AC5 says standard delivery isn't free for this basket, so the result should be `{"charge": 695, "message": "Spend £30.00 more for free delivery"}`. It could also mean "only when standard is the chosen option", which makes `None` correct. The requirement owner needs to decide this, and then a test should fix the answer.
   - **£40 or more:** `quote([item(5000)], express=True)` should give `{"charge": 695, "message": None}` under either reading. A bug giving express the message without checking the threshold ("Spend £-10.00 more...") would pass.

2. **AC3: an oversized item that isn't last in the basket is never tested.**
   - **Bug that passes:** checking only `parcels[-1]["oversized"]`, or a loop that overwrites a flag on each item. In every current test with an oversized item, the last line is oversized.
   - **Test:** `quote([item(600, oversized=True), item(500)])` should give a charge of 895.

3. **AC1/AC5: discounts are only tested on a single line with quantity 1.**
   - **Bug that passes:** taking the discount off every line or every unit instead of once off the basket.
   - **Test:** `quote([item(2500), item(2000)], discount=500)` should give `{"charge": 0, "message": None}`.
   - **Same for quantity:** `quote([item(2250, quantity=2)], discount=500)` should give the same result.

4. **AC6: a gift-card-only basket with express and remote together is never tested.**
   - **Bug that passes:** moving the express/remote check above the gift-card return, so this basket raises `DeliveryError`. The loop at line 151 tries each option only on its own.
   - **Test:** `quote([item(1000, gift_card=True)], express=True, remote=True)` should give `{"charge": 0, "message": None}`. This assumes AC6 takes priority over AC2, as the code does now.

5. **AC3/AC6: an oversized gift card in a mixed basket is never tested.**
   - **Bug that passes:** looking for oversized items in `items` instead of `parcels`.
   - **Test:** `quote([item(1000), item(500, oversized=True, gift_card=True)])` should give a charge of 395. This only matters if a gift card can be flagged oversized.

6. **AC2: members are never tested with express to a remote area.**
   - **Bug that passes:** the refusal being skipped when `member=True`.
   - **Test:** `quote([item(1000)], express=True, remote=True, member=True)` should raise `DeliveryError` with "Express isn't available in your area".

7. **AC1/AC5: a chargeable basket that comes to £0 is never tested.**
   - **Bug that passes:** treating a zero total like a gift-card-only basket (`if to_pay <= 0: return` no charge).
   - **Test:** `quote([item(1000)], discount=1000)` should give `{"charge": 395, "message": "Spend £40.00 more for free delivery"}`.

**A question for the requirement owner**

REQ-03 does not say what happens when a discount is larger than the non-gift-card goods. For `quote([item(1000), item(5000, gift_card=True)], discount=1500)`, the code returns "Spend £45.00 more for free delivery", which is more than the £40.00 threshold. If such a discount is possible, the expected result is probably £40.00, but that is my inference.

**AC4** has no gap I consider worth a test. Rounding down, halving the extras and free-delivery cases are all covered.

Files are in `<project>`:
- `requirements\REQ-03.md`
- `shop\delivery.py`
- `tests\test_delivery.py`

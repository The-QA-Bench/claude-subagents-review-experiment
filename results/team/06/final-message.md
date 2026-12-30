I had tests written for REQ-06, reviewed, and all six gaps the reviewer found fixed. `tests/test_returns.py` now has 38 tests, and I re-ran the suite myself: all pass. `shop/returns.py` wasn't changed.

| Gap fixed | What could have slipped through |
|---|---|
| AC3: part return, then the rest | Refunding more than was paid (201p on 200p) |
| AC4: part returns | A sale item or late return refunded to card instead of store credit |
| AC4: member returning a sale item | Refunded to card |
| AC5: opened food after day 30 | A member being allowed to return it |
| AC4: opened non-food and unopened food | Wrongly refunded as store credit |
| AC3: decimal rounding | Losing a penny |

The first test-writer couldn't be resumed, so a second one made the fixes from the full gap list. It added 8 tests and checked that each one fails against a deliberately broken copy of the code. Some of those broken versions were its own reconstruction of the reviewer's descriptions. The reviewer didn't do a second pass.

**For you to decide**
- **Zero or negative quantities:** this looks like a real bug. From reading the code, `return_items(-1, ...)` is accepted, gives a negative refund and lowers the returned count. REQ-06 doesn't say what should happen, so there's no test for it. I'd reject any quantity below 1, unless something upstream already does.
- **AC3 rounding:** returning 2 of 3 items bought for 200p gives 133p if you round once per return, or 132p if you round each item. The code and tests assume once per return.
- **Also unspecified:** a return dated before delivery (the code accepts it), and a multi-item return where only some items are opened.
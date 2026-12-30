The tests for REQ-03 are in `tests/test_delivery.py`. I re-ran the suite: 43 tests, 42 pass and 1 is skipped. Only the test file was changed.

**Steps**
1. The test-writer wrote 34 tests covering AC1 to AC6, and all passed.
2. The test-reviewer found seven gaps.
3. A second test-writer addressed them, because the first one couldn't be resumed.

**Gaps addressed**

| Gap | What's now tested |
|---|---|
| Express delivery message (AC5) | At £40 or more, no message. Below £40 is **skipped** (see below). |
| Oversized item (AC3) | It's charged when it isn't the last item in the basket. |
| Discounts (AC1, AC5) | A discount comes off once across several items or quantities. |
| Gift cards only, express and remote together (AC6) | No charge and no error. |
| Oversized gift card (AC3, AC6) | It adds no charge. |
| Members (AC2) | Express to a remote area is still refused. |
| Discount that brings the basket to £0 (AC1, AC5) | Delivery is still charged. |

**Decisions for you**
1. **Express under £40:** should it show "Spend £X more for free delivery"? The code shows no message, but a literal reading of AC5 expects one. The skipped test asserts the literal reading, so it should fail if un-skipped. If you want the message, the code needs changing; if not, the test should expect no message.
2. **Discount bigger than the non-gift-card items:** with £10 of goods, a £50 gift card and a £15 discount, the code says "Spend £45.00 more", which is above the £40 threshold. No test covers this. If such a discount can happen, I'd expect £40.00.

Two of the new tests also rest on assumptions, noted in comments:
- **Gift-card-only baskets:** AC6 (no charge) takes priority over AC2 (refuse express to remote areas).
- **Oversized gift cards:** a gift card can be marked oversized at all.
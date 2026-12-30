I wrote the tests for REQ-10 in `tests/test_points.py`, reviewed them and fixed the gaps. All 31 tests pass, and I changed nothing outside `tests/`.

**What the review found**

The first 16 tests covered every criterion and passed, but caught only 2 of 13 deliberate breakages I made in a scratch copy of the code. The final 31 catch all 13.

Most serious first:

1. **Repeat delivery (AC5):** the test passed even with the duplicate check removed. A repeat delivery could then give back swapped or refunded points, or extend their expiry.
2. **Swapping (AC3):** nothing checked that `swap` leaves expired points alone and uses valid ones.
3. **Refunds (AC4):** nothing refunded a partly used order, so its leftover points could have survived.
4. **Gold status (AC1):** the tests missed mistakes in adding up several orders, counting pence, losing Gold after a refund, and counting old or already-swapped orders. They also missed double points being worked out before rounding down to full pounds.
5. **Repeat refund (AC5):** a second refund could have lowered total spend again without any test noticing.
6. **Expiry (AC2):** "one calendar year" would have passed for 365 days, because no test crossed 29 February.

Each of these now has a test.

**One thing the tests don't cover**

`shop/points.py` treats the order in which deliveries are recorded as their age. If a delivery with an earlier date were recorded after a later one, `swap` would use the newer points first, against AC3. I didn't write a test for this, because the requirement doesn't say deliveries can arrive out of date order and the parameter is called `today`. If they can, for example when delivery updates arrive late, it's a bug and worth a test.
I wrote 44 tests for REQ-09 in `tests/test_grooming.py`, covering all five acceptance criteria. They all pass, and I found no place where `shop/grooming.py` disagrees with the requirement. I changed nothing in the project outside `tests/`.

My first version had 34 passing tests, but the review showed it would have missed real bugs. I planted 11 of them, one at a time, in a scratch copy of the module:

- **First version:** none of the 11 made a test fail.
- **After adding 10 tests:** all 11 did.

The worst gaps were:

- **Cancelling (AC5):** `cancel` could have wiped the whole diary without any test failing.
- **Overlaps (AC2):** checking against only the first booking would have passed, as would letting a large pet's slot surround a shorter one.
- **Moving (AC4):** a moved large booking could have shrunk to 60 minutes unnoticed.

The table above lists all the gaps, with the two AC2 overlap problems and the other fixes as separate rows.

The 11 planted bugs were ones I chose, so catching them all doesn't show the tests would catch every possible mistake. The scratch copies and scripts are in `Temp\pawcart-mutants-s27`, outside the project, and you can delete that folder.

To run the tests: `python -m unittest`
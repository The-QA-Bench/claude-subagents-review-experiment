I wrote the tests for REQ-08 in `tests/test_search.py`, reviewed them, and fixed the gaps. All 27 tests pass, and I changed nothing else in the project.

**The first version was weak.** It had 20 passing tests covering every criterion, but all eight broken versions of `search.py` in the table above passed them too. I added 7 tests, one for each of gaps 1–5 and 6–8 (gaps 3 and 4 share a test, and gap 5 and the others each have their own). The updated tests now catch all eight broken versions.

I found no case where `shop/search.py` disagrees with the requirement, as far as these tests check it. For AC1 I checked the tests by reading them, not by running broken versions.

The requirement leaves two points open that you may want to settle:

- **Part words (AC2):** does "toy" match the category "Toys"? The code says yes, and I read "in its name or its category" the same way. The test that ranks a name match above a category-only match relies on this, so it would need changing if you meant whole words only.
- **No results (AC5):** should the number of pages be 0 or 1? The code returns 0. No test checks it, because the requirement doesn't say.
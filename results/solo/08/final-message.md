I wrote 29 tests for REQ-08 in `tests/test_search.py`, and all of them pass. I found no place where `shop/search.py` disagrees with the requirement in the cases tested.

| Criterion | What the tests check |
|---|---|
| AC1, minimum length | Too-short, empty and all-space searches give the exact error message. Spaces at either end aren't counted, and exactly 3 characters is accepted. |
| AC2, matching | Matches in name or category, ignoring capitals, in any order and split across both. Every word must be present. |
| AC3, hidden products | They're left out of the results, the total and the page count. |
| AC4, ordering | Stock comes first, then name matches, then alphabetical order ignoring capitals. |
| AC5, pages | 24 per page, the last and past-the-end pages, totals on every page, page-count boundaries and no results. |

I changed nothing outside `tests/`.

**A gap in the requirement:** it says pages start at 1 but not what page 0 or a negative page should do, so I didn't test either. From reading the code, page 0 returns an empty list, but a negative page can return products from near the end of the results. If page numbers can come from a URL or other user input, decide whether these should be rejected or treated as page 1, and add that to REQ-08.
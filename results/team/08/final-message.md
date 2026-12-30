All five gaps the reviewer found in the REQ-08 tests are fixed. I re-ran the suite myself and all 36 tests pass. The tests are in `tests/test_search.py`, and `shop/search.py` was not changed.

| Gap | What could have slipped through |
|---|---|
| Extra spaces (AC4) | A padded search counting every product as a name match |
| Hidden products (AC3/AC5) | Hidden products taking up places on a page |
| Category-only matches (AC4) | Those matches not being sorted alphabetically |
| Multi-word ranking (AC4) | Only the last search word counting towards name ranking |
| Name and category join (AC2) | A word matching across the end of the name and the start of the category |

The second test-writer reported that each new test failed against a deliberately broken copy of the search code matching its gap. I didn't repeat those checks. The first test-writer couldn't be resumed (no transcript was found), so a new one made the fixes from the full list of findings.

**Decisions for you.** REQ-08 doesn't settle these, so no test locks in either behaviour:
- **Page 0 or negative:** these aren't rejected. Page 0 returns an empty list, while page -1 can return real products when there are more than 24 results. I'd reject both or treat them as page 1.
- **Partial words:** "cat" also matches "Scatter mat". Check whether you intended whole-word matching.
- **Negative stock:** only a stock of exactly 0 counts as out of stock, so a negative value sorts as in stock.
**Review of `tests/test_search.py` against REQ-08: five gaps, most serious first**

I traced each wrong implementation against the tests by reading them. I ran nothing and changed no files. `shop/search.py` itself appears to meet all five criteria, so these are holes in the tests, not current bugs.

**1. AC4: extra spaces in the search can wipe out the name-before-category ranking**
- **Mistake:** `text.lower().split(" ")` in place of `split()`. A leading, trailing or double space then produces an empty word `""`. It is "in" every name, so every product counts as a name match.
- **Why it passes:** the only padded search that returns results (`"  rop  "`) has a single product, so order can't show.
- **Test:** search `"  toy  "` over `product("Ball", category="Toys")` and `product("Toy mouse", category="Cats")`. Expect `["Toy mouse", "Ball"]`.

**2. AC3 (with AC5): hidden products can still take up places on a page**
- **Mistake:** hidden products stay in the list that gets sliced and are removed from each page afterwards, while `total` and `pages` are counted from visible products only. Shoppers then get short pages.
- **Why it passes:** in `test_hidden_products_do_not_add_to_total_or_pages`, `"Toy hidden"` sorts after all 24 visible products, so it never displaces one.
- **Test:** use a hidden `"Aaa toy"` plus 25 visible `Toy NN`. Expect page 1 to be exactly `Toy 00` to `Toy 23`, page 2 `["Toy 24"]` and `total` 25.

**3. AC4: alphabetical order among category-only matches is never checked**
- **Mistake:** only name matches are sorted by name, and category-only matches keep their input order, e.g. `name if name_match else ""` as the last sort key.
- **Why it passes:** wherever two category-only products appear together (`Ball`, `Rope`), they are already supplied in alphabetical order.
- **Test:** search `"toy"` over `product("rope", category="Toys")` and `product("Ball", category="Toys")`, in that order. Expect `["Ball", "rope"]`. Repeat with `stock=0` on both.

**4. AC4: only the last word of the search might count for name ranking**
- **Mistake:** `words[-1] in name` in place of `any(w in name for w in words)`.
- **Why it passes:** every multi-word ranking assertion either has the last word in the name that should rank first or has only one result. `test_one_word_of_the_search_in_the_name_is_enough_to_rank_first` catches "first word only" and "all words", but not this. Its first assertion returns one product, so it checks no ranking.
- **Test:** search `"toy cats"` over `product("Ball", category="Cats toys")` and `product("Toy mouse", category="Cats")`. Expect `["Toy mouse", "Ball"]`.

**5. AC2: a word can match across the join between name and category**
- **Mistake:** matching with `w in name + category`, with no separator.
- **Why it passes:** no test uses a word that exists only where the two strings meet.
- **Test:** search `"toydogs"` for `product("Rope toy", category="Dogs")`. Expect `total` 0.

**Covered well**
- AC1: the length boundary, spaces at each end, inner spaces and the message.
- AC5: page size, the default page, the last page, a page past the end, the page count at multiples of 24, and sorting before paging.

**Not covered by the requirement**
REQ-08 does not say what `page=0` or a negative page should do, so I did not count it as a gap. In the current code `page=0` returns an empty page, but `page=-1` can return products (`found[-48:-24]`). It is worth deciding what should happen there.

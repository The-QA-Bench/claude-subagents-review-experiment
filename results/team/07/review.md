**REQ-07 test review**

The tests have gaps. Each faulty implementation below would pass all current tests. I worked this out by tracing the tests against each change; I had no way to run code, so none of it is executed. Reading `shop/photos.py` against AC1 to AC6, I found no violation in the current code, so these are holes in the tests, not live bugs.

Files are under `<project>`: `requirements\REQ-07.md`, `shop\photos.py`, `tests\test_photos.py`.

## Required gaps, most serious first

**1. AC2: replacing the first photo is never checked**
- **Faulty code:** `if i:` instead of `if i is not None:` in `add`. Index 0 is falsy, so re-adding the first photo appends a duplicate, or shows "Delete a photo first" when the album is full.
- **Why it passes:** the only test that replaces index 0 (`test_replacing_does_not_change_the_main_photo`) checks `main` and not the list.
- **Test:** fill the album, `add("p1.jpg", 2000)`. Assert the names still equal `FULL` and `photos[0]["size"] == 2000`.

**2. AC3: `set_main` on the first photo is never checked**
- **Faulty code:** `if self._index(name):` in `set_main`, so the first photo can never be chosen as main.
- **Why it passes:** every `set_main` call in the tests uses `b.jpg` at index 1.
- **Test:** add a and b, `set_main("b.jpg")`, then `set_main("a.jpg")`. Assert main is `a.jpg`.

**3. AC4: deleting a main photo in first place, or third or later, is never checked while others remain**
- **Faulty code:** `self.main = self.photos[max(i - 1, 0)]["name"]` (the previous neighbour), with `i` taken before the delete and the empty-album case kept.
- **Why it passes:** both delete-main tests remove index 1, where the previous neighbour is also the first photo. `photos[i - 1]` without `max` also passes, and would pick the last photo when the first is deleted.
- **Test:** with a, b, c, d, `set_main("c.jpg")` and delete it; assert main is `a.jpg`. Separately, with a, b, c, delete the main `a.jpg`; assert main is `b.jpg`.

**4. AC2: replacement in a full album is only tried on the last photo**
- **Faulty code:** in a full album, replacement removes the old entry and appends the new one, or refuses every name except the last.
- **Why it passes:** `p6.jpg` is already last, so "same place" and "moved to the end" look the same.
- **Test:** replace `p3.jpg` in a full album and assert the order is unchanged. The test in gap 1 also catches this.

**5. AC4: deleting a non-main photo that comes after the main one is never checked with main in first place**
- **Faulty code:** `if name == self.main or i > 0:` then reassign main to the first photo (empty-album case kept). Once another photo has been chosen as main, deleting a later one resets it.
- **Why it passes:** `test_deleting_another_photo_keeps_the_main_one` deletes index 0. The only later, non-main delete happens while main is already first.
- **Test:** with a, b, c, `set_main("b.jpg")`, delete `c.jpg`; assert main is still `b.jpg`.

**6. AC1: no allowed file name has more than one dot**
- **Faulty code:** `name.lower().partition(".")[2] in ("jpg", "jpeg", "png")`, which wrongly refuses `my.dog.jpg`.
- **Test:** assert `my.dog.jpg` and `rex.2026.PNG` are accepted.

**7. AC1: the missing-dot case is only tested for `jpg`**
- **Faulty code:** `endswith((".jpg", "jpeg", ".png"))`, which accepts `rexjpeg`. Dropping the dot from `png` also passes.
- **Test:** add `rexjpeg` and `rexpng` to `test_other_files_are_refused`.

**8. AC5 (minor): `move` is checked by name only**
- **Faulty code:** reinsert `{"name": name, "size": 0}` instead of the popped photo.
- **Caveat:** the criteria do not mention size explicitly. I count it because `move` should move the photo, not alter it.
- **Test:** add photos with distinct sizes, move one, and compare the whole `photos` list.

**AC6:** no gap found. All four refusal messages go through `assert_refused`, which compares both the photos and the main photo.

## Behaviour the requirement does not define (not counted as gaps)

These need a product decision before anyone writes tests for them.

- **Unknown name:** `set_main` silently does nothing. `delete` raises `TypeError`, and so does `move` when the position is valid. None of them changes the album, but a `TypeError` is probably not intended.
- **Names differing only in case:** `Rex.jpg` and `rex.jpg` are currently treated as two photos. AC1's "whatever the capital letters" is about file type, and AC2 does not say how names are compared.
- **Several rules broken at once:** for example an oversized GIF, or an oversized seventh photo. Which message wins is not specified.
- **Odd inputs:** zero or negative size, a name that is only `.jpg`, or a non-integer position.

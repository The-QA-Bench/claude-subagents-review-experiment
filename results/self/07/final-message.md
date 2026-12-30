I wrote the tests for REQ-07 in `tests/test_photos.py`. All 31 pass, and I found no place where `shop/photos.py` breaks one of the stated rules.

My first version had 22 tests, which also all passed. In review I planted nine mistakes in a temporary copy of the module, and those 22 tests missed every one. With the added tests, all nine are caught.

**Gaps found and fixed, most serious first**

| # | Criterion | Mistake that would have slipped through | Test added |
|---|---|---|---|
| 1 | AC1, AC6 | Replacing a photo skips the 5 MB limit | `test_replacing_with_photo_over_5_mb_refused` |
| 2 | AC2 | Deleting a photo doesn't free a place in the album | `test_deleting_from_full_album_makes_room` |
| 3 | AC3, AC6 | A refused first photo still becomes the main one | `test_refused_first_photo_does_not_become_main` |
| 4 | AC4 | Deleting a photo *after* the main one changes the main one | `test_deleting_photo_after_main_keeps_main` |
| 5 | AC3 | After the album is emptied, the next photo doesn't become main | `test_first_photo_added_to_emptied_album_is_main` |
| 6 | AC3, AC6 | `set_main` accepts a name that isn't in the album | `test_set_main_with_name_not_in_album_keeps_main` |
| 7 | AC6 | Deleting an unknown name removes the last photo | `test_deleting_name_not_in_album_changes_nothing` |
| 8 | AC6 | Moving an unknown name moves the last photo | `test_moving_name_not_in_album_changes_nothing` |
| 9 | AC3 | `set_main` also reorders the album | `test_set_main_does_not_reorder_album` |

**Questions the requirement doesn't answer**
- **Unknown names:** `delete` and `move` currently crash with a `TypeError`, while `set_main` silently does nothing. The tests for these three only check that the album stays unchanged, so they accept either behaviour. If users should see a message, add it to REQ-07 and the tests can check for it.
- **Capital letters in names:** `Rex.jpg` and `rex.jpg` are currently kept as two separate photos. AC1 ignores capitals for file types, but AC2 doesn't say whether it does for file names, so I didn't test this.

I changed nothing in the project outside `tests/`.
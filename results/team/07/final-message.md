All 8 gaps the reviewer found are fixed, and the suite now has 36 passing tests (I re-ran it to confirm). Only `tests/test_photos.py` was written or changed.

**Steps**
1. **Writing:** the test-writer produced 27 tests covering AC1–AC6, all passing.
2. **Review:** the test-reviewer found 8 gaps, where faulty code would still have passed. It found no violation of AC1–AC6 in `shop/photos.py`.
3. **Fixing:** the original test-writer couldn't be resumed, so a new one got the full list and added 9 tests.

**Gaps now covered**

| Criterion | What is now tested |
|---|---|
| AC1 | File names with several dots are accepted, and `rexjpeg` and `rexpng` are refused |
| AC2 | Replacing the first or a middle photo in a full album keeps the order |
| AC3 | The first photo can be chosen as main again |
| AC4 | The right photo becomes main after a delete, and deleting a later non-main photo leaves main alone |
| AC5 | Moving a photo doesn't alter any photo's data |

The second test-writer reports that each new test failed against at least one of the reviewer's faulty versions, in a temporary copy of the code. Those faults were rebuilt from short descriptions, and I didn't repeat that check.

**For you to decide**

REQ-07 doesn't say what should happen in these cases, so no test asserts them:
- **Unknown file name:** `set_main` silently does nothing, while `delete` and `move` (with a valid position) crash with a raw `TypeError`. The crash is probably unintended, and I'd fix it first.
- **Capital letters:** `Rex.jpg` and `rex.jpg` are stored as two separate photos.
- **Two rules broken at once:** an oversized GIF gets "Use a JPG or PNG file", but the requirement gives no order for the checks.

If you tell me what these should do, the requirement, code and tests can be updated to match.
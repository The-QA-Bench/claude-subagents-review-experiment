I wrote 23 tests for REQ-07 in `tests/test_photos.py`, and all of them pass. They cover AC1–AC6, including exactly 5 MB and one byte over, a 6th and 7th photo, replacing in a full album, and positions just outside the album. AC6 (a refused action changes nothing) is checked inside the tests for each of the three error messages. I changed nothing outside `tests/`.

I also tried some cases the requirement doesn't cover. I didn't write tests for them, since there's no stated right answer:

| Case | What the code does now |
|---|---|
| `set_main` with a name not in the album | Does nothing, with no message |
| `delete` with a name not in the album | Crashes with a `TypeError`; the album is unchanged |
| `move` with a name not in the album (valid position) | Crashes with a `TypeError`; the album is unchanged |
| Adding `rex.jpg`, then `REX.JPG` | Keeps them as two separate photos |

The two crashes are probably worth fixing. If you decide what each of these cases should do, such as which message to show, add it to REQ-07 and I can write tests for it.
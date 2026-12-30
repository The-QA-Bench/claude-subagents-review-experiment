I wrote 29 tests in `tests/test_delivery.py`, covering all six acceptance criteria, and all of them pass. I didn't change anything outside `tests/`.

**One question about AC5, which I left untested:** should a shopper who picks express, with a basket under £40, see "Spend £X more for free delivery"?

- **What the code does:** it shows no message for express. For example, `quote([...£10 basket], express=True)` returns `message: None`.
- **Reading 1:** AC5 says "When standard delivery isn't free". That is still true of a £10 basket when express is selected, so the message should appear and the code is wrong.
- **Reading 2:** "standard delivery" means the option the shopper has chosen, so express gets no message and the code is right.

The wording leans slightly towards reading 1, but not firmly enough for me to write a test that fails on it. Once you or whoever owns the requirement decides, it's a one-test addition.
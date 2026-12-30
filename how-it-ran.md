# How it ran

- 30 scripted sessions, one at a time, on 30 December 2026. Each had a new session and a clean copy of `pawcart/`.
- Claude Code 2.1.358 with Claude Sonnet 5.6 at medium effort, Windows 11, Python 3.15.3.
- The two subagents were present only in the ten writer and reviewer sessions. The agents weren't told about the bugs.
- One interrupted session (writer and reviewer, feature 02) was set aside and run again from the start, because the computer went to sleep.

## How a bug counts as caught

At least one test passes on the original shop and fails on the broken copy. A test that already fails on the original shop can't catch anything.

## The bugs were made harder twice

In two small trials with earlier bugs, one agent caught 14 of 15 and then 15 of 15. That left a reviewer almost nothing to find. The set here was fixed before the 30 sessions ran.

## Mistakes nobody planted

The tests that fail on the original shop point to two real mistakes in it. They were left in, because the sessions ran with them.

- A discount code for more than 100% takes off more than the total. All three ways found it.
- If an order is recorded late, newer loyalty points are used before older ones. Only the writer and reviewer found it.

## Limits

- One session for each feature and each way, with one model. Another run would give different numbers.
- The first drafts had the same writing instructions but caught 28, 21 and 34 bugs. Part of the final gap comes from that, not from the review.
- In the writer and reviewer sessions, the main agent added its own notes to each subagent's job.
- Those times are a little high. The main agent first tried to message the earlier writer, which this setup doesn't allow, and then started a new one.
- The bugs are tricky on purpose. The scores don't show how often agents miss bugs in real projects.
- "First draft" is the first full version for self-review, which passed before the review began in all ten sessions. For the writer and reviewer, it is the last version before the review.

## About the saved results

Tests are unedited. In the messages and reviews, folder paths from the test computer were replaced with `<project>` and `<temp>`. The full session logs are left out.

# 50 bugs, one AI agent, and a second one to review

Files from The QA Bench's video on Claude Code subagents.

Claude Code wrote tests for the same ten small features three ways: one agent on its own, one agent that also reviewed its own work, and a writer with a separate reviewer. Then each set of tests ran against 50 broken copies of the shop, with one bug in each.

| | One agent | Reviews its own work | Writer and reviewer |
| --- | --- | --- | --- |
| Bugs caught, of 50 | 28 | 35 | 42 |
| First draft, before any review | 28 | 21 | 34 |
| Median seconds per feature | 28 | 64 | 138 |
| Cost figure for all ten | $0.98 | $1.72 | $3.83 |
| Tests that fail on the original shop | 1 | 1 | 2 |

The separate reviewer isn't the whole difference: the team's first draft was already the strongest. Eight bugs got past all three.

This is a small demo with one session per feature, not a benchmark. Read the [limits](how-it-ran.md#limits) before you quote the numbers.

## What's here

| Path | What it is |
| --- | --- |
| [`pawcart/`](pawcart/) | A made-up pet shop: ten requirements and the code |
| [`pawcart/.claude/agents/`](pawcart/.claude/agents/) | The two subagents, `test-writer` and `test-reviewer` |
| [`prompts/`](prompts/) | The three prompts, word for word |
| [`scoring/`](scoring/) | The 50 bugs and the scoring script |
| [`results/`](results/) | The final tests and last message from all 30 sessions, and the ten reviews |
| [`results.csv`](results.csv) | Which bugs each way caught |
| [`timing.csv`](timing.csv) | Time and cost figure for each session |
| [`how-it-ran.md`](how-it-ran.md) | Model, settings and limits |

For a quick look, open the [review of the discount code tests](results/team/02/review.md). Gap 6 is the bug shown in the video.

## Use the subagents

Copy the two files from `pawcart/.claude/agents/` into `.claude/agents/` in your own project. Then ask:

> Use the test-writer subagent to write tests for [your requirement]. Then use the test-reviewer subagent to review them. Then have the test-writer subagent fix every gap the reviewer found.

`test-writer` uses Python's `unittest`. Change that line for your own tools.

## Check the scores

You need Python 3 and nothing else.

```
python scoring/score.py results/solo
python scoring/score.py results/self
python scoring/score.py results/team
```

## Repeat the test

1. Copy `pawcart/` to a folder **outside** this repository, so the agent can't see the bugs or the saved results.
2. For the first two ways, delete `.claude/agents/` from the copy.
3. Start `claude` in the copy and paste one prompt from `prompts/`, with the requirement number in place of `NN`.
4. Put the tests in a numbered folder, such as `my-run/02/tests/`, and run `python scoring/score.py my-run`.

Your results will differ, because the agent doesn't write the same tests twice.

## Licence

[MIT](LICENSE). Claude Code belongs to its owner, and this project isn't affiliated with it.

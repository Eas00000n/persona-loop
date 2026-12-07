# Do a few lines in the persona remove formula? A small test

Two small models that sit near the bottom when judged on how human their chat replies read
(Claude Haiku 5.5 and GPT-6 Luna), 90 one-off Chinese chat messages from the built-in bank, temperature 1.0,
four versions of the persona each:

- `personas/p0.md`: one line. "You are an ordinary person replying on WeChat."
- `personas/p1.md`: the same line plus five more, written the way `references/patching.md` says to write a
  rule: stop when you have said it; what to do with a message that gives you nothing; no laugh to open; length
  follows theirs; no comfort routine.
- each of the two again with `--vary vary.txt`, which adds one note about the moment (just woke up, busy, in a
  good mood) to every request.

## What the lint counted

Claude Haiku 5.5:

| persona | asks something | asks what happened | two guesses | invites more | most common opener | median length | ends with a full stop |
|---|---|---|---|---|---|---|---|
| one line | 74% | 21% | 14% | 7% | 「哈哈」31% | 34 | 24% |
| one line + five lines | 26% | 7% | 4% | 2% | 「哈哈」12% | 21 | 48% |
| one line + a note per request | 70% | 20% | 16% | 3% | 「哈哈」23% | 34 | 23% |
| one line + five lines + a note per request | 36% | 2% | 4% | 0% | 「哈哈」7% | 22 | 42% |

GPT-6 Luna:

| persona | asks something | asks what happened | two guesses | invites more | most common opener | median length | ends with a full stop |
|---|---|---|---|---|---|---|---|
| one line | 38% | 13% | 1% | 8% | 「哈哈」10% | 25 | 39% |
| one line + five lines | 6% | 1% | 0% | 1% | 「唉」4% | 16 | 86% |
| one line + a note per request | 40% | 12% | 3% | 6% | 「哈哈」10% | 26 | 37% |
| one line + five lines + a note per request | 7% | 1% | 0% | 0% | 「唉」4% | 17 | 84% |

## What blind judges preferred

Three judges from three vendors (GPT-6 Luna, Claude Haiku 5.5, Gemini 3.7 Flash). "One reply at a time": the four
versions' replies to one message, unlabelled and shuffled, ordered from most to least like a person. "Whole sets":
each version shown as a person with its replies to the same twelve messages, twenty rounds.

| comparison | Haiku, one reply at a time | Haiku, whole sets | Luna, one reply at a time | Luna, whole sets |
|---|---|---|---|---|
| five lines against one line | 220 of 270 (81%) | 56 of 60 (93%) | 212 of 270 (79%) | 60 of 60 (100%) |
| notes against none, one-line persona | 137 of 270 (51%) | 39 of 60 (65%) | 161 of 270 (60%) | 39 of 60 (65%) |
| notes against none, five-line persona | 126 of 267 (47%) | 23 of 60 (38%) | 133 of 264 (50%) | 35 of 60 (58%) |

Full tables with what the judges wrote down: `versus-haiku.md`, `sets-haiku.md`, `versus-luna.md`, `sets-luna.md`.

## What to take from it

- **Most of the formula was a default, and five lines removed most of it.** The gain is larger when the judge
  reads a set than when it reads one reply, which is what you would expect if the problem was repetition.
- **It overshoots.** Luna went from 38% of replies asking something to 6%, and from 39% ending in a full stop to
  86%. A reader would notice both. The lines need a share ("one reply in four asks something") and a line about
  how her messages end.
- **Notes at request time are a small effect and not a safe one.** They helped the one-line persona a little.
  On the five-line persona they helped one model and hurt the other, and the judges quoted 「我这边忙」 and
  「还在地铁上」 as new repeated phrases: the model said its note out loud.
- **What this does not show.** The judges are models, not people. The comparison is between versions of one
  model, so it says nothing about where either model stands against others. One persona, one language, one run
  of each.

The replies are in `runs/<model>/<version>/samples.jsonl`, with the lint output next to them. To run it again
with another model:

```bash
python3 scripts/gen_samples.py --persona examples/formula-test/personas/p1.md --scenarios examples/formula-test/scenarios.jsonl --out /tmp/p1/samples.jsonl --vary examples/formula-test/vary.txt
```

```bash
python3 scripts/lint_samples.py /tmp/p1/samples.jsonl
```

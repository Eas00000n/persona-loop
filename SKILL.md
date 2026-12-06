---
name: persona-loop
description: Tune an AI character's persona (system prompt) until its replies read like a real person and stay in character, by running a loop - draft the persona, generate hundreds of sample replies from the model that will play it, have reviewers judge each one on "would a human actually say this?", patch the persona, and repeat until a measurable gate passes. Use this skill whenever the user wants to create, write, tune, fix or humanize a persona, character prompt, bot personality, roleplay character, companion or VTuber-style account, or says the bot "sounds like an AI", "太 AI 了", "没有人味", "像客服", "人设不稳", "OOC", "调人设", "写人设", "角色设定", "活人感", even if they only ask to "improve the system prompt" of a chat character.
---

# persona-loop

A persona that looks right on the page usually fails in the chat. The description says "playful,
a little lazy, loves rice", and the model answers every message with a rice joke, an exclamation
mark and a question back. You cannot see that by reading the persona. You can only see it by
reading a few hundred replies, and then the fix is rarely "add a rule": it is finding which line
of the persona caused the habit.

So the method is a loop, and the persona is whatever survives it:

```
draft persona ─▶ sample 200+ replies ─▶ lint + review every reply ─▶ diagnose ─▶ patch ─┐
      ▲                (from the real model)   ("would a person say this?")              │
      └──────────────────────── until the gate passes ◀────────────────────────────────┘
```

This is the method behind @dafeifish, an AI character account on X that grew past 17K followers
in under seven weeks; her persona went through more than twenty revisions this way. The lessons
from those revisions are in `references/`.

## What you need before starting

1. **Who the character is and where it talks.** Platform, who writes to it, what a typical
   incoming message looks like, reply length, language(s). If the user already has a persona or
   real transcripts, get them: real transcripts are the best scenarios there are.
2. **The model that will play it, reachable from here.** Samples must come from that model with
   the settings it runs with, because the habits you are hunting belong to that model under this
   prompt. Your own imitation of the character proves nothing. See `references/backends.md` for
   setup (any OpenAI-compatible endpoint, or any shell command such as `claude -p` or `ollama run`).
   The API key stays in an environment variable; never write it into a file or print it.
3. **Hard rules** the user cares about (topics to refuse, facts that must hold, things it must
   never claim).

Ask only for what is missing. If the user gave a one-line idea, draft from it and let the loop
expose what is undecided; a wrong first draft costs one round.

Work in a folder of its own, `persona-work/<character>/`, laid out like this:

```
persona.md          the current persona (the whole file is the system prompt)
brief.md            what reviewers are told about the character (step 3)
custom.txt          scenarios written for this character
CHANGELOG.md        one entry per round: what changed, why, what it was expected to move
r1/ r2/ ...         scenarios.jsonl, samples.jsonl, lint.json, reviews/, report.md, scores.json
versions/           persona-v0.md, persona-v1.md, ... a copy before every patch
```

All scripts are in this skill's `scripts/` folder, need only Python 3.8+, and explain themselves
with `--help`. The commands below are written as `scripts/...` for short: run them from the
work folder using the full path to this skill's folder.

Hard rules go in two places: in `persona.md` as what the character does ("when someone asks
for medication advice she sends them to a doctor"), and in `brief.md` as what the reviewers
check ("never gives medical advice").

## The loop

### 1. Draft the persona (v0)

Read `references/persona-writing.md` first; it is short and it changes what you write. Start
from `assets/persona-template.md`. Keep v0 lean (well under 1,500 characters of rules): every
line you add now is a line you may have to hunt down later as the cause of a habit. Save it as
`persona.md` and copy it to `versions/persona-v0.md`.

### 2. Build the scenario set

Write 40-80 scenarios that only this character would get, in `custom.txt` (format: one message
per line under `# category` headers, ` || ` between the turns of a multi-turn exchange; see
`references/scenario-design.md` for what to cover). Then:

```bash
python3 scripts/make_scenarios.py --lang zh --custom custom.txt --n 240 --round 1 --out r1/scenarios.jsonl
```

The set has a **core** part that stays the same every round (so rounds compare), a **holdout**
part drawn fresh each round (so a persona that merely memorised the core set gets caught), and
**probes**: one message asked five times, to measure variety (reported in a table of their own,
outside the scores). Keep `--seed` unchanged for the whole loop and raise `--round` each time. 240 is a good default; go below 150 only for a smoke test.

### 3. Write the reviewer brief

`brief.md` is the only thing reviewers know about the character. Keep it to what is needed to
judge, not the persona's own wording (a reviewer who has read the prompt starts forgiving
replies for following it):

- **Speaker card**, 2-3 lines: who is supposedly typing, on what, to whom. ("A lazy, playful girl in
  her early twenties replying to fans on X from her phone.")
- **Facts** that must hold (age, likes, what she can and cannot know, what she never has).
- **Hard rules** (never gives medical advice, admits being an AI when sincerely asked, ...).
- **Signature elements and their budgets** ("rice jokes: at most one reply in five").

### 4. Generate the samples

```bash
python3 scripts/gen_samples.py --persona persona.md --scenarios r1/scenarios.jsonl --out r1/samples.jsonl
```

Run a smoke test with `--limit 5` first and read the five replies (the same `--out` is fine:
the full run picks up from it). Match production: same
model, same temperature, and if the bot wraps incoming messages in a template, pass it with
`--wrap`. The run resumes if interrupted.

### 5. Lint

```bash
python3 scripts/lint_samples.py r1/samples.jsonl --watch 招牌词:0.2,另一个:0.1 --out r1/lint.json
```

This counts what no reader can count: how many replies open the same way, end with a question,
carry an emoji, contain a stock assistant phrase, repeat a phrase, and how alike the five
answers to one probe are. `--watch` takes the persona's signature words with their budgets.
From round 2 on add `--prev r1/lint.json`. Treat the flags as leads for step 7, not as verdicts.

### 6. Review every sample

```bash
python3 scripts/split_batches.py r1/samples.jsonl --dir r1/reviews --size 40
```

Batches are evened out (200 samples at size 40 is five batches of about 40; 60 samples is two
of 30). Give each batch to a separate reviewer, in parallel if you can spawn subagents. Each reviewer
gets exactly three things: the path to `agents/reviewer.md` (its instructions), the path to
`brief.md`, and its batch file. It writes `batch-NN.verdicts.jsonl` (one verdict per sample)
and `batch-NN.patterns.md` (what it noticed across the batch). Do not show reviewers the
persona, the lint output, earlier rounds, or each other's work: fresh eyes are the point, and a
reviewer who knows what you fixed will see it fixed.

If you cannot spawn subagents, review the batches yourself one at a time, following
`agents/reviewer.md` to the letter, and finish each batch's two files before opening the next.
You wrote the persona, so you will be lenient; counter it by asking of every reply "if a friend
sent me this, would I notice anything?" and failing it when the honest answer is yes.

The standard reviewers apply is in `references/review-rubric.md`. Read it yourself once: you
need it for the next step.

Then merge:

```bash
python3 scripts/merge_reviews.py r1            # round 2 on: add --prev r1/scores.json
```

It checks that every sample got one valid verdict, writes `r1/report.md` and `r1/scores.json`,
and prints the gate. Fix any verdict-file problem it reports (ask that reviewer to redo the
missing ids) before trusting the numbers.

### 7. Diagnose, then patch

Read `report.md` in full and the lint flags, then read `references/patching.md` before touching
the persona. The short version:

- Group the problems by **cause**, not by symptom. Ten tags often trace back to two lines.
- For each cause, look first for the **line in the persona that produces it** and change or
  delete that line. Adding a prohibition on top of the line that causes the habit gives you a
  persona arguing with itself.
- Say what to do **instead**. "Don't always say thank you when praised" leaves a hole; "when
  praised she can gloat, praise back, or change the subject" fills it.
- Do not paste failing samples, or your rewrites of them, into the persona as examples. The
  model will repeat them word for word.
- Some problems cannot be fixed in a prompt (variety across separate replies, most of all).
  Note those as runtime recommendations instead of adding rules that cannot work.

Copy `persona.md` to `versions/persona-vN.md`, make the edits, and write a `CHANGELOG.md` entry:
each change, the problem it answers, and the number it should move. A change with no expected
effect is a guess; next round, revert the changes whose numbers did not move.

After round 1, show the user the report's headline numbers and a dozen samples (the best, the
worst, the typical) before patching. They know the character better than any rubric, and one
"she would never say that" from them is worth a round.

### 8. Go again

New round folder, `--round N+1` (fresh holdout, same core), regenerate, lint with `--prev`,
review with **new** reviewers, merge with `--prev`. Compare:

- Did each change move its number? If not, revert it.
- Did anything get worse? Fixes leak: toning down exclamation marks can flatten the whole voice.
- Is the holdout score close to the core score? A gap above about 6 points means the persona is
  being fitted to the core scenarios; undo the most scenario-specific rules.

Scores are noisy. The holdout is drawn fresh and the reviewers are new each round, so the same
persona can land four or five points apart on two runs (in the bundled example, one persona
scored 89.4% and then a near-identical one 80.6%). Treat a move of under about 5 points as no
move, judge a change by the specific number it was meant to shift rather than by the headline,
and never quote the best single round as the result: when a number matters, run the same
persona once more and report both.

### When to stop

Stop when the gate passes two rounds running: at least 90% of replies read as a person, at most
3% fail, at least 97% in character, holdout within 6 points of core (all counted over the core
and holdout samples). These are the defaults of
`merge_reviews.py`; change them only if the user asks.

Also stop when two rounds in a row fail to gain (within the noise above): you have reached what
a prompt can do with this model. Say so plainly, and list what is left with where the fix belongs (runtime code,
a different model, a decision the user has to make). Rounds are cheap, but more than six
usually means the character itself is underspecified; go back to the user rather than adding rules.

## What you hand over

- `persona.md`, final, with its length in characters
- the round-by-round scores as a small table (reads as a person / fails / in character / holdout gap)
- `CHANGELOG.md`
- **Runtime recommendations**: what the persona cannot do alone, from `references/patching.md`
  ("What a prompt cannot fix")
- 15-20 samples from the last round, picked to be representative rather than flattering
- what you did not test (languages, long conversations, images, real traffic)

Report the numbers as they are. If the gate did not pass, the deliverable is the best persona
so far plus an honest list of what still fails.

## Reference files

- `references/persona-writing.md`: how to write a persona that survives contact with a model. Read before step 1.
- `references/scenario-design.md`: what the custom scenarios should cover. Read before step 2.
- `references/review-rubric.md`: what "a person would not say this" looks like, with the tag list. Read before step 6.
- `references/patching.md`: turning findings into edits, and what a prompt cannot fix. Read before step 7.
- `references/backends.md`: connecting the model that plays the persona.
- `agents/reviewer.md`: the reviewer's instructions (hand this path to each reviewer).
- `assets/persona-template.md`: skeleton for v0.

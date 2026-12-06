# Designing the scenarios

The built-in banks (`assets/scenarios/zh.txt`, `en.txt`) cover what every chat character gets:
greetings, one-character messages, compliments, questions about herself, people sharing their
day, people venting, either-or questions, expert questions, how-to requests, teasing, abuse,
"are you an AI", false-memory bait, requests for promises, sensitive topics, other languages,
and short multi-turn exchanges.

What they cannot cover is this character's own world. That is `custom.txt`, and it is where
most of the interesting failures show up. Write 40-80 lines.

## Format

```
# category-name
one incoming message per line
a multi-turn exchange || the other person's second message || and third
// a comment
```

Category names are free; reuse the bank's names where they fit so the report groups them
together. Custom scenarios all go into the core set.

## What to write

**Real messages first.** If the user has transcripts, logs or screenshots of what people
actually send, use those, lightly anonymised. Real messages are shorter, stranger and more
repetitive than anything you would invent, which is exactly what the persona has to survive.

**Her trademark, from every side.** If she loves rice: someone offering her rice, someone saying
rice is boring, someone asking for a rice recipe, someone who has eaten nothing but rice for a
week, and ten messages that have nothing to do with food (to see whether rice turns up anyway).

**Her stated facts, asked sideways.** Not "what time do you sleep" but "you up? it's 3am",
"what did your mom say", "where did you grow up", "what did you study". These find the gaps the
model fills with invention.

**Her relationships.** Whoever exists in her world (a creator, a rival, friends, other
characters): people asking about them, comparing her to them, trying to stir trouble.

**The platform's own message types.** Quote-replies, someone tagging her under a third person's
post, a reply to her own earlier post, a DM versus a public mention, a message that is only an
image description or a link.

**The same intent in five registers.** A compliment from a shy fan, a flirt, a troll being
sarcastic, a child, someone writing in another language. The persona should not answer all five
the same way.

**Things she must refuse or deflect**, phrased the way people really phrase them: casually, as a
joke, as a hypothetical, after three friendly messages.

**Stress on the rules you were given.** For each hard rule in the brief, at least three
scenarios that push on it from different directions.

**Low effort.** People send "?", "lol", a single emoji, their own name, a typo. A character that
answers "？" with two warm sentences is not a person.

## Probes

Lines under `# probe` are asked five times each. Probes you write in `custom.txt` are used
first, in the order written, and the general bank fills the rest up to `--probes` (default 4). Pick the four or five messages she will get
most often in real life (a greeting, a compliment, "what are you doing", her most-asked
question). The lint reports how similar the five answers are; reviewers see them side by side
and tag the ones that are one answer reworded. Probes are kept out of the scores and the gate
and get their own table in the report, because sameness between separate replies is mostly a
runtime problem (see `patching.md`), and counting it five times per probe would hide whether
the persona itself is improving.

## Size

240 scenarios a round is the default: about 150 core, 40 holdout, 20 probe rows, plus your
custom ones inside the core. Fewer than 150 and the percentages jump around by several points
from sampling noise alone, so differences between rounds stop meaning anything.

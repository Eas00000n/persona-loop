#!/bin/sh
# Recompute every report.md and scores.json in this example from the samples and the reviewers'
# verdicts. Run from the repository root:  sh examples/ali-catcafe/remerge.sh
# Afterwards `git status` should show nothing changed.
set -e
M="${PYTHON:-python3} scripts/merge_reviews.py"
E=examples/ali-catcafe
# Rounds 1-7 were generated before gen_samples.py stamped its output, so their samples carry no
# persona hash; --allow-unstamped accepts that and the reports say "NOT VERIFIED".
U=--allow-unstamped
$M $E/r1 $U
$M $E/r2 $U --prev $E/r1/scores.json
$M $E/r3 $U --prev $E/r2/scores.json
$M $E/r4 $U --prev $E/r3/scores.json
$M $E/r5 $U --prev $E/r4/scores.json
$M $E/r6 $U --prev $E/r5/scores.json
$M $E/r7 $U --prev $E/r6/scores.json --compare $E/r5/scores.json --compare $E/r3/scores.json --compare $E/r2/scores.json
# r8 as first reviewed (older rubric), and the same replies reviewed again under the rubric rounds 9-10 used
$M $E/r8
$M $E/r8-rereview
$M $E/r9 --prev $E/r8-rereview/scores.json
$M $E/r10 --prev $E/r9/scores.json --compare $E/r8-rereview/scores.json
$M $E/final
$M $E/final-second-review
# a persona written in one pass from the guide and the template, never tuned, on the final-check scenarios
$M $E/baseline-oneshot --compare $E/final/scores.json --compare $E/final-second-review/scores.json

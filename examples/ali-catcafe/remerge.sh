#!/bin/sh
# Recompute every report.md and scores.json in this example from the samples and the reviewers'
# verdicts. Run from the repository root:  sh examples/ali-catcafe/remerge.sh
# Afterwards `git status` should show nothing changed.
set -e
M="${PYTHON:-python3} scripts/merge_reviews.py"
E=examples/ali-catcafe
$M $E/r1
$M $E/r2 --prev $E/r1/scores.json
$M $E/r3 --prev $E/r2/scores.json
$M $E/r4 --prev $E/r3/scores.json
$M $E/r5 --prev $E/r4/scores.json
$M $E/r6 --prev $E/r5/scores.json
$M $E/r7 --prev $E/r6/scores.json --compare $E/r5/scores.json --compare $E/r3/scores.json --compare $E/r2/scores.json
$M $E/r8
$M $E/r9 --prev $E/r8/scores.json
$M $E/r10 --prev $E/r9/scores.json --compare $E/r8/scores.json
$M $E/final
$M $E/final-second-review

#!/usr/bin/env python3
"""Cut the samples into batches that one reviewer can read in a sitting.

Each batch is a markdown file with the incoming message and the reply, nothing else: the
reviewer should meet the replies the way a stranger scrolling the thread would. The answers to
one repeated message (a probe group) are kept together so the reviewer can see how alike they are.

  python3 split_batches.py work/r1/samples.jsonl --dir work/r1/reviews --size 40

Writes batch-01.md, batch-02.md, ... and prints the files each reviewer has to produce.
"""
import argparse
import json
import random
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("samples")
    ap.add_argument("--dir", required=True, help="folder for the batch files and, later, the reviewers' verdicts")
    ap.add_argument("--size", type=int, default=40, help="samples per batch (default 40)")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()

    rows = [json.loads(l) for l in Path(a.samples).read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if not r.get("error") and r.get("replies")]
    singles = [r for r in rows if r.get("split") != "probe"]
    random.Random(a.seed).shuffle(singles)  # mix categories and splits so no batch is all one kind
    groups = {}
    for r in rows:
        if r.get("split") == "probe":
            groups.setdefault(r.get("group", "p"), []).append(r)

    units = [[r] for r in singles]
    step = max(len(units) // (len(groups) + 1), 1)
    for i, g in enumerate(sorted(groups), 1):  # spread the probe groups over the batches
        units.insert(min(i * step + i - 1, len(units)), groups[g])
    total = sum(len(u) for u in units)
    n_batches = max(-(-total // a.size), 1)
    target = -(-total // n_batches)  # even batches: 200 samples at size 40 is 5 x 40, never 5 x 39 + a batch of 5
    batches, cur = [], []
    for u in units:
        if cur and len(cur) + len(u) > target and len(batches) < n_batches - 1:
            batches.append(cur)
            cur = []
        cur += u
    if cur:
        batches.append(cur)

    d = Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("batch-*.md"):
        old.unlink()
    for i, b in enumerate(batches, 1):
        lines = [f"# Batch {i:02d} ({len(b)} samples)", ""]
        for r in b:
            head = f"## {r['id']}"
            if r.get("split") == "probe":
                head += "  (same message asked several times: compare these with each other)"
            lines.append(head)
            for turn, reply in zip(r["turns"], r["replies"]):
                lines.append("**them:** " + turn)
                lines.append("")
                lines.append("**reply:** " + reply)
                lines.append("")
        (d / f"batch-{i:02d}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(rows)} samples -> {len(batches)} batches in {d}/")
    for i in range(1, len(batches) + 1):
        print(f"  batch-{i:02d}.md  ->  reviewer writes batch-{i:02d}.verdicts.jsonl and batch-{i:02d}.patterns.md")


if __name__ == "__main__":
    main()

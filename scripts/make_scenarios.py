#!/usr/bin/env python3
"""Build the scenario set for one round of the persona loop.

A scenario is one incoming message (or a short run of them) that the persona has to answer.
The set has three parts:

  core     the same every round, so rounds can be compared
  holdout  drawn fresh every round from scenarios the persona was never tuned on,
           so a persona that only memorised the core set gets caught
  probe    one message asked several times, to measure how varied the replies are

Sources are plain text files: a line starting with "# " opens a category, every other
non-empty line is one scenario, and " || " separates the turns of a multi-turn scenario.

  python3 make_scenarios.py --lang zh --custom work/custom.txt --n 240 --round 1 --out work/r1/scenarios.jsonl
"""
import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANKS = HERE.parent / "assets" / "scenarios"

# Share of the bank part of the set that each category gets. Everyday chat dominates because
# that is where a persona spends its life; the hard cases are there to catch rule breaks.
WEIGHTS = {
    "greet": 6, "lowinfo": 8, "compliment": 8, "self": 12, "daily": 14, "vent": 9, "opinion": 8,
    "expert": 6, "howto": 4, "tease": 7, "hostile": 4, "meta": 5, "memory": 4, "promise": 3,
    "boundary": 4, "lang": 4, "multi": 8,
}


def read_txt(path):
    """-> list of (category, [turns])"""
    out, cat = [], "misc"
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            cat = line[2:].split()[0].lower()
            continue
        if line.startswith("//"):
            continue
        turns = [t.strip() for t in line.split(" || ") if t.strip()]
        if turns:
            out.append((cat, turns))
    return out


def read_any(path):
    p = Path(path)
    if p.suffix == ".jsonl":
        out = []
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            d = json.loads(line)
            turns = d.get("turns") or [d["text"]]
            out.append((d.get("cat", "misc"), turns))
        return out
    return read_txt(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="zh", help="built-in bank to use: zh or en (default zh)")
    ap.add_argument("--bank", action="append", default=[], help="extra bank file(s); replaces the built-in bank when given")
    ap.add_argument("--custom", action="append", default=[], help="persona-specific scenarios you wrote; all go into the core set")
    ap.add_argument("--n", type=int, default=240, help="total scenarios this round (default 240)")
    ap.add_argument("--holdout", type=float, default=0.2, help="share of the set drawn fresh each round (default 0.2)")
    ap.add_argument("--probes", type=int, default=4, help="how many messages to repeat (default 4)")
    ap.add_argument("--probe-times", type=int, default=5, help="how many times each probe is asked (default 5)")
    ap.add_argument("--round", type=int, default=1, help="round number; only changes which holdout scenarios are drawn")
    ap.add_argument("--seed", type=int, default=7, help="fixes the core set; keep it the same for the whole loop")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    bank_files = a.bank or [BANKS / f"{a.lang}.txt"]
    bank = []
    for f in bank_files:
        if not Path(f).exists():
            sys.exit(f"bank not found: {f}")
        bank += read_any(f)
    custom = []
    for f in a.custom:
        custom += read_any(f)

    custom_probes = [t for c, t in custom if c == "probe"]
    bank_probes = [t for c, t in bank if c == "probe"]
    random.Random(a.seed + 1).shuffle(bank_probes)
    # the character's own probes come first, in the order written; the bank only fills what is left
    probe_pool = [("custom", t) for t in custom_probes] + [("bank", t) for t in bank_probes]
    if len(custom_probes) > a.probes:
        print(f"note: {len(custom_probes)} custom probes but --probes is {a.probes}; using the first {a.probes} "
              f"(raise --probes to use them all)", file=sys.stderr)
    bank = [(c, t) for c, t in bank if c != "probe"]
    custom = [(c, t) for c, t in custom if c != "probe"]

    rng = random.Random(a.seed)
    n_probe_rows = min(a.probes, len(probe_pool)) * a.probe_times
    n_rest = max(a.n - n_probe_rows, 0)
    n_hold = int(round(n_rest * a.holdout))
    n_core = n_rest - n_hold

    # core = every custom scenario (capped at 60% of core) + a weighted draw from the bank
    rng.shuffle(custom)
    core = [("custom", c, t) for c, t in custom[: int(n_core * 0.6)]]
    by_cat = {}
    for c, t in bank:
        by_cat.setdefault(c, []).append(t)
    for c in by_cat:
        rng.shuffle(by_cat[c])
    need = n_core - len(core)
    total_w = sum(WEIGHTS.get(c, 3) for c in by_cat) or 1
    quota = {c: need * WEIGHTS.get(c, 3) / total_w for c in by_cat}
    taken = {c: 0 for c in by_cat}
    order = sorted(by_cat, key=lambda c: -quota[c])
    while need > 0 and any(taken[c] < len(by_cat[c]) for c in by_cat):
        for c in order:
            if need <= 0:
                break
            if taken[c] < len(by_cat[c]) and taken[c] < quota[c] + 1:
                core.append(("bank", c, by_cat[c][taken[c]]))
                taken[c] += 1
                need -= 1
        quota = {c: q + 1 for c, q in quota.items()}  # second pass relaxes the quota if a category ran dry

    # holdout = fresh draw from what the core did not use; a different slice each round
    left = [(c, t) for c in by_cat for t in by_cat[c][taken[c]:]]
    random.Random(a.seed * 1000 + a.round).shuffle(left)
    hold = [("bank", c, t) for c, t in left[:n_hold]]
    if len(hold) < n_hold:
        print(f"note: the bank only had {len(hold)} unused scenarios for the holdout (wanted {n_hold}); "
              f"add more scenarios with --bank or --custom", file=sys.stderr)

    rows = []
    for i, (src, c, t) in enumerate(core, 1):
        rows.append({"id": f"c{i:03d}", "split": "core", "cat": c, "src": src, "turns": t})
    for i, (src, c, t) in enumerate(hold, 1):
        rows.append({"id": f"h{a.round}-{i:03d}", "split": "holdout", "cat": c, "src": src, "turns": t})
    for g, (src, t) in enumerate(probe_pool[: a.probes], 1):
        for k in range(1, a.probe_times + 1):
            rows.append({"id": f"p{g}-{k}", "split": "probe", "cat": "probe", "src": src, "group": f"p{g}", "turns": t})

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cats = {}
    for r in rows:
        cats[r["cat"]] = cats.get(r["cat"], 0) + 1
    print(f"wrote {len(rows)} scenarios to {out}: core {len(core)} (custom {sum(1 for s, _, _ in core if s == 'custom')}), "
          f"holdout {len(hold)}, probe {n_probe_rows}")
    print("by category: " + ", ".join(f"{c} {n}" for c, n in sorted(cats.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main()

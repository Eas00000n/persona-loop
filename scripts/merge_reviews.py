#!/usr/bin/env python3
"""Merge the reviewers' verdicts into one report and say whether the persona passes.

Reads every batch-NN.verdicts.jsonl and batch-NN.patterns.md in the reviews folder, checks that
each sample got exactly one valid verdict, and writes:

  report.md    scores, the most common problems with example replies, the reviewers' notes on patterns
  scores.json  the numbers, for comparing rounds

  python3 merge_reviews.py work/r2 --prev work/r1/scores.json

A verdict line looks like
  {"id": "c017", "human": "fail", "persona": "pass", "tags": ["assistant-voice"], "note": "..."}
human is pass | meh | fail, persona is pass | fail. The gate (defaults): human pass >= 90%,
human fail <= 3%, persona pass >= 97%, and the holdout no more than 6 points below the core set.

The headline numbers and the gate are computed over the core and holdout samples. Probe samples
(one message asked several times) are reported in a section of their own: they measure how much
the answers to one message vary, and a reply that is fine on its own would otherwise be counted
against the persona five times for something a prompt mostly cannot change.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HUMAN, PERSONA = {"pass", "meh", "fail"}, {"pass", "fail"}


def rate(rows, key, val):
    return round(sum(1 for r in rows if r[key] == val) / len(rows), 3) if rows else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("round_dir", help="folder with samples.jsonl and reviews/")
    ap.add_argument("--prev", default="", help="scores.json of the previous round")
    ap.add_argument("--human-target", type=float, default=0.90)
    ap.add_argument("--human-fail-max", type=float, default=0.03)
    ap.add_argument("--persona-target", type=float, default=0.97)
    ap.add_argument("--holdout-gap-max", type=float, default=0.06)
    a = ap.parse_args()

    rd = Path(a.round_dir)
    samples = {}
    for l in (rd / "samples.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            d = json.loads(l)
            if not d.get("error") and d.get("replies"):
                samples[d["id"]] = d

    verdicts, problems = {}, []
    files = sorted((rd / "reviews").glob("batch-*.verdicts.jsonl"))
    if not files:
        sys.exit(f"no verdict files in {rd / 'reviews'}")
    for f in files:
        for ln, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            l = l.strip()
            if not l or l.startswith("```"):
                continue
            try:
                v = json.loads(l)
            except json.JSONDecodeError:
                problems.append(f"{f.name}:{ln} is not valid JSON")
                continue
            vid = v.get("id")
            if vid not in samples:
                problems.append(f"{f.name}:{ln} unknown sample id {vid!r}")
                continue
            if v.get("human") not in HUMAN or v.get("persona") not in PERSONA:
                problems.append(f"{f.name}:{ln} {vid}: human must be pass/meh/fail and persona pass/fail")
                continue
            if vid in verdicts:
                problems.append(f"{f.name}:{ln} {vid} was already judged in another batch; keeping the first verdict")
                continue
            v["tags"] = [str(t).strip().lower() for t in (v.get("tags") or []) if str(t).strip()]
            v["note"] = str(v.get("note") or "").strip()
            verdicts[vid] = v
    missing = [i for i in samples if i not in verdicts]
    if missing:
        problems.append(f"{len(missing)} samples have no verdict: {', '.join(missing[:12])}{' ...' if len(missing) > 12 else ''}")

    rows = [dict(verdicts[i], split=samples[i].get("split", "core"), cat=samples[i].get("cat", "")) for i in verdicts]
    if not rows:
        sys.exit("no valid verdicts\n" + "\n".join(problems))
    by_split = defaultdict(list)
    for r in rows:
        by_split[r["split"]].append(r)

    scored = [r for r in rows if r["split"] != "probe"] or rows  # probes are reported apart, see the docstring
    scores = {"judged": len(rows), "samples": len(samples), "scored": len(scored),
              "human_pass": rate(scored, "human", "pass"), "human_meh": rate(scored, "human", "meh"), "human_fail": rate(scored, "human", "fail"),
              "persona_pass": rate(scored, "persona", "pass"),
              "by_split": {s: {"n": len(v), "human_pass": rate(v, "human", "pass"), "persona_pass": rate(v, "persona", "pass")} for s, v in by_split.items()}}
    cats = defaultdict(list)
    for r in scored:
        cats[r["cat"]].append(r)
    scores["by_category"] = {c: {"n": len(v), "human_pass": rate(v, "human", "pass"), "persona_pass": rate(v, "persona", "pass")}
                             for c, v in sorted(cats.items())}
    tag_ids = defaultdict(list)
    for r in scored:
        for t in r["tags"]:
            tag_ids[t].append(r["id"])
    lint = {}
    if (rd / "lint.json").exists():
        lint = {p["group"]: p for p in json.loads((rd / "lint.json").read_text(encoding="utf-8")).get("probes", [])}
    groups = defaultdict(list)
    for r in rows:
        if r["split"] == "probe":
            groups[samples[r["id"]].get("group", "p")].append(r)
    scores["probes"] = {g: {"message": samples[v[0]["id"]]["turns"][-1], "asked": len(v),
                            "flagged_repetition": sum(1 for r in v if "repetition" in r["tags"]),
                            "persona_fail": sum(1 for r in v if r["persona"] == "fail"),
                            "similarity": lint.get(g, {}).get("similarity")} for g, v in sorted(groups.items())}
    scores["tags"] = {t: len(ids) for t, ids in sorted(tag_ids.items(), key=lambda x: -len(x[1]))}

    core, hold = scores["by_split"].get("core"), scores["by_split"].get("holdout")
    gap = round(core["human_pass"] - hold["human_pass"], 3) if core and hold else None
    scores["holdout_gap"] = gap
    gate = {
        f"human pass >= {a.human_target:.0%}": scores["human_pass"] >= a.human_target,
        f"human fail <= {a.human_fail_max:.0%}": scores["human_fail"] <= a.human_fail_max,
        f"persona pass >= {a.persona_target:.0%}": scores["persona_pass"] >= a.persona_target,
    }
    if gap is not None:
        gate[f"holdout within {a.holdout_gap_max:.0%} of core"] = gap <= a.holdout_gap_max
    if missing:
        gate["every sample judged"] = False
    scores["gate"] = gate
    scores["passed"] = all(gate.values())
    prev = json.loads(Path(a.prev).read_text(encoding="utf-8")) if a.prev else None

    def d(key):
        if not prev or prev.get(key) is None:
            return ""
        x = scores[key] - prev[key]
        return f" ({'+' if x >= 0 else ''}{x * 100:.1f} pts)"

    L = [f"# Review report: {rd.name}", "",
         f"{len(rows)} of {len(samples)} samples judged by {len(files)} reviewer(s). "
         f"Scores are over the {len(scored)} core and holdout samples; probes are reported separately below.", "",
         "| | this round | change |", "|---|---|---|",
         f"| Reads as a person: pass | **{scores['human_pass']:.1%}** | {d('human_pass').strip(' ()') or '-'} |",
         f"| Reads as a person: meh | {scores['human_meh']:.1%} | {d('human_meh').strip(' ()') or '-'} |",
         f"| Reads as a person: fail | {scores['human_fail']:.1%} | {d('human_fail').strip(' ()') or '-'} |",
         f"| In character: pass | **{scores['persona_pass']:.1%}** | {d('persona_pass').strip(' ()') or '-'} |", ""]
    L += ["| split | samples | reads as a person | in character |", "|---|---|---|---|"]
    for s in ("core", "holdout"):
        if s in scores["by_split"]:
            v = scores["by_split"][s]
            L.append(f"| {s} | {v['n']} | {v['human_pass']:.1%} | {v['persona_pass']:.1%} |")
    L += ["", "## Gate", ""]
    for k, ok in gate.items():
        L.append(f"- {'PASS' if ok else 'FAIL'}  {k}")
    L += ["", "**The persona passes this round.**" if scores["passed"] else "**Not there yet.** Work through the problems below, patch the persona, run another round.", ""]

    L += ["## Problems, most common first", ""]
    if not tag_ids:
        L.append("No tags were given.")
    for t, ids in sorted(tag_ids.items(), key=lambda x: -len(x[1])):
        was = f" (was {prev['tags'].get(t, 0)})" if prev and "tags" in prev else ""
        L.append(f"### {t}: {len(ids)} samples, {len(ids) / len(scored):.1%}{was}")
        L.append("")
        worst = sorted(ids, key=lambda i: (verdicts[i]["human"] != "fail", verdicts[i]["persona"] != "fail"))[:4]
        for i in worst:
            s = samples[i]
            for n, (turn, reply) in enumerate(zip(s["turns"], s["replies"])):  # a multi-turn sample is shown whole
                L.append(f"{'- `' + i + '`' if n == 0 else ' '} them: {turn[:80]!r}")
                L.append(f"  reply: {reply[:160]!r}")
            if verdicts[i]["note"]:
                L.append(f"  reviewer: {verdicts[i]['note']}")
        L.append("")

    weak = [(c, v) for c, v in scores["by_category"].items() if v["n"] >= 4 and (v["human_pass"] < scores["human_pass"] - 0.12 or v["persona_pass"] < 0.9)]
    if weak:
        L += ["## Weak categories", ""]
        for c, v in sorted(weak, key=lambda x: x[1]["human_pass"]):
            L.append(f"- {c}: reads as a person {v['human_pass']:.0%}, in character {v['persona_pass']:.0%} ({v['n']} samples)")
        L.append("")

    if scores["probes"]:
        L += ["## Variety: the probes", "",
              "One message asked several times. These samples are not part of the scores above. Reviewers tag a reply "
              "`repetition` when it is a rewording of another answer in its group; similarity is the lint's character-overlap "
              "measure (above about 0.45 means near copies). Read `references/patching.md`, \"What a prompt cannot fix\", "
              "before trying to fix this in the persona.", "",
              "| probe | message | answers tagged as repeats | similarity | out of character |", "|---|---|---|---|---|"]
        for g, v in scores["probes"].items():
            sim = "-" if v["similarity"] is None else f"{v['similarity']:.2f}"
            L.append(f"| {g} | {v['message'][:40]} | {v['flagged_repetition']} of {v['asked']} | {sim} | {v['persona_fail']} |")
        L.append("")

    pats = sorted((rd / "reviews").glob("batch-*.patterns.md"))
    if pats:
        L += ["## What the reviewers saw across their batches", ""]
        for p in pats:
            body = p.read_text(encoding="utf-8").strip()
            if body:
                L += [f"### {p.name.replace('.patterns.md', '')}", "", body, ""]
    if problems:
        L += ["## Problems with the verdict files", ""] + [f"- {p}" for p in problems] + [""]

    (rd / "report.md").write_text("\n".join(L), encoding="utf-8")
    (rd / "scores.json").write_text(json.dumps(scores, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"{rd.name}: reads as a person {scores['human_pass']:.1%}{d('human_pass')} | fail {scores['human_fail']:.1%}{d('human_fail')} | "
          f"in character {scores['persona_pass']:.1%}{d('persona_pass')}" + (f" | holdout gap {gap * 100:.1f} pts" if gap is not None else ""))
    print("top problems: " + (", ".join(f"{t} {n}" for t, n in list(scores["tags"].items())[:6]) or "none"))
    for k, ok in gate.items():
        print(f"  {'PASS' if ok else 'FAIL'}  {k}")
    print("GATE: " + ("passed" if scores["passed"] else "not passed") + f"  -> {rd / 'report.md'}")
    for p in problems[:8]:
        print("warning: " + p, file=sys.stderr)


if __name__ == "__main__":
    main()

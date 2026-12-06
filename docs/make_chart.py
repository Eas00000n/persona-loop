#!/usr/bin/env python3
"""Draw docs/example-scores.svg from the example's scores.json files.

  python3 docs/make_chart.py examples/ali-catcafe docs/example-scores.svg v0,v1,v2,v3,v4,v5,v4,v6,v7,v8,v8 --break 7 --minor 1,3,8

Every number in the chart is read from the round folders; nothing is typed in by hand.
--break N draws a divider after round N (where the rubric and the scenario protocol changed).
--minor 1,3,8 draws a thin line after each of those rounds (smaller rubric changes).
Folders that are not r<number> (r8-rereview) are not plotted as rounds; baseline-oneshot is drawn
as a hollow marker under the final check.
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("example")
ap.add_argument("out")
ap.add_argument("labels", help="persona version of each round, comma separated")
ap.add_argument("--break", dest="brk", type=int, default=0)
ap.add_argument("--minor", default="", help="rounds after which the rubric changed in a smaller way, comma separated")
a = ap.parse_args()

ex = Path(a.example)
labels = a.labels.split(",")
rounds = sorted((p for p in ex.glob("r*/scores.json") if p.parent.name[1:].isdigit()), key=lambda p: int(p.parent.name[1:]))
S = [json.loads(p.read_text(encoding="utf-8")) for p in rounds]
final = json.loads((ex / "final" / "scores.json").read_text(encoding="utf-8")) if (ex / "final" / "scores.json").exists() else None
second = ex / "final-second-review" / "scores.json"  # the same replies judged again by other reviewers
second = json.loads(second.read_text(encoding="utf-8")) if final and second.exists() else None
base = ex / "baseline-oneshot" / "scores.json"  # a persona written once and never tuned, on the final scenarios
base = json.loads(base.read_text(encoding="utf-8")) if final and base.exists() else None
minor = [int(x) for x in a.minor.split(",") if x.strip()]
pts = S + ([final] if final else [])
n = len(pts)

W, H = 1000, 470
x0, x1, y0, y1 = 70, 950, 350, 90
X = lambda i: x0 + (x1 - x0) * (i + 0.5) / n
Y = lambda v: y0 - (y0 - y1) * v
font = "-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif"
GREEN, BLUE, GOLD = "#5fd3a2", "#7fa7ff", "#ffd166"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Scores by round for the example character">',
     f'<style>.bg{{fill:#0f1b3d}}.ax{{stroke:#31488f;stroke-width:1}}.lab{{font:400 12.5px {font};fill:#a9b9e8}}'
     f'.ttl{{font:600 17px {font};fill:#f3f6ff}}.v{{font:700 13.5px {font}}}.note{{font:400 12px {font};fill:#ffd166}}</style>',
     f'<rect class="bg" width="{W}" height="{H}" rx="16"/>',
     f'<text class="ttl" x="{x0}" y="40">阿栗（示例角色）：每一轮的评审得分 · scores by round</text>',
     f'<text class="lab" x="{x0}" y="62">竖线是 95% 区间 · whiskers are 95% intervals</text>']
for g in (0, .25, .5, .75, 1):
    o.append(f'<line class="ax" x1="{x0}" x2="{x1}" y1="{Y(g):.0f}" y2="{Y(g):.0f}" stroke-dasharray="{"0" if g == 0 else "3 5"}"/>')
    o.append(f'<text class="lab" x="{x0 - 10}" y="{Y(g) + 4:.0f}" text-anchor="end">{int(g * 100)}%</text>')
o.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(.9):.0f}" y2="{Y(.9):.0f}" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="7 5"/>')
o.append(f'<text class="note" x="{x0 + 6}" y="{Y(.9) - 6:.0f}">90%</text>')
if a.brk and a.brk < len(S):
    xb = (X(a.brk - 1) + X(a.brk)) / 2
    o.append(f'<line x1="{xb:.0f}" x2="{xb:.0f}" y1="{y1 - 6}" y2="{y0}" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="2 4"/>')
    o.append(f'<text class="note" x="{xb + 8:.0f}" y="{y0 - 60}">评审标准收紧，holdout 不再复用</text>')
    o.append(f'<text class="note" x="{xb + 8:.0f}" y="{y0 - 44}">stricter rubric, no reused holdout</text>')
    o.append(f'<text class="note" x="{xb + 8:.0f}" y="{y0 - 28}">两侧的分数不能直接比 · not comparable across this line</text>')
for m in minor:
    if 0 < m < len(S):
        xm = (X(m - 1) + X(m)) / 2
        o.append(f'<line x1="{xm:.0f}" x2="{xm:.0f}" y1="{y1 - 6}" y2="{y0}" stroke="{GOLD}" stroke-width="1" stroke-dasharray="1 6" opacity="0.7"/>')
if minor:
    o.append(f'<text class="note" x="{x1}" y="62" text-anchor="end">细点线：评审标准有小改动 · dotted: smaller rubric changes</text>')
if base:
    xb2, yb2 = X(n - 1), Y(base["human_pass"])
    ci = base.get("human_pass_ci")
    if ci:
        o.append(f'<line x1="{xb2:.0f}" x2="{xb2:.0f}" y1="{Y(ci[0]):.0f}" y2="{Y(ci[1]):.0f}" stroke="{GREEN}" stroke-width="1.5" opacity="0.5"/>')
    o.append(f'<rect x="{xb2 - 6:.0f}" y="{yb2 - 6:.0f}" width="12" height="12" transform="rotate(45 {xb2:.0f} {yb2:.0f})" fill="#0f1b3d" stroke="{GREEN}" stroke-width="2"/>')
    o.append(f'<text class="v" x="{xb2 - 14:.0f}" y="{yb2 + 5:.0f}" text-anchor="end" fill="{GREEN}">{base["human_pass"] * 100:.1f}%</text>')
    o.append(f'<text class="lab" x="{xb2 - 14:.0f}" y="{yb2 + 22:.0f}" text-anchor="end">只写一遍，没调 · written once, untuned</text>')
for rr in sorted(ex.glob("r*-rereview/scores.json")):  # a round's replies reviewed again under the later rubric
    k = int(rr.parent.name[1:].split("-")[0]) - 1
    if 0 <= k < len(S):
        v = json.loads(rr.read_text(encoding="utf-8"))["human_pass"]
        o.append(f'<circle cx="{X(k):.0f}" cy="{Y(v):.0f}" r="5" fill="#0f1b3d" stroke="{GREEN}" stroke-width="2"/>')
        o.append(f'<text class="lab" x="{X(k) + 10:.0f}" y="{min(Y(v) - 6, Y(.9) - 5):.0f}" style="fill:{GREEN}">{v * 100:.1f}% 重审 re-reviewed</text>')

for key, col in (("persona_pass", BLUE), ("human_pass", GREEN)):
    line = " ".join(f"{X(i):.0f},{Y(s[key]):.0f}" for i, s in enumerate(S))
    o.append(f'<polyline points="{line}" fill="none" stroke="{col}" stroke-width="2.5" stroke-linejoin="round" opacity="{0.55 if key == "persona_pass" else 1}"/>')
    for i, s in enumerate(pts):
        x, y = X(i), Y(s[key])
        ci = s.get(key + "_ci")
        if ci and key == "human_pass":
            o.append(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="{Y(ci[0]):.0f}" y2="{Y(ci[1]):.0f}" stroke="{col}" stroke-width="1.5" opacity="0.7"/>')
        if s is final:
            o.append(f'<rect x="{x - 6:.0f}" y="{y - 6:.0f}" width="12" height="12" transform="rotate(45 {x:.0f} {y:.0f})" fill="{col}"/>')
        else:
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{5 if key == "human_pass" else 4}" fill="{col}"/>')
        if key == "human_pass":
            val = f"{s[key] * 100:.1f}%"
            if s is final and second:
                val += f" / {second[key] * 100:.1f}%"
            lo = ci[0] if ci else s[key]
            if i < 2:  # the line is steep here: put the label beside the point, not under it
                o.append(f'<text class="v" x="{x + 14:.0f}" y="{y + (5 if i else -8):.0f}" fill="{col}">{val}</text>')
            else:
                o.append(f'<text class="v" x="{x:.0f}" y="{Y(lo) + 18:.0f}" text-anchor="middle" fill="{col}">{val}</text>')
for i in range(len(S)):
    o.append(f'<text class="lab" x="{X(i):.0f}" y="{y0 + 22}" text-anchor="middle">{i + 1}</text>')
    o.append(f'<text class="lab" x="{X(i):.0f}" y="{y0 + 40}" text-anchor="middle">{labels[i] if i < len(labels) else ""}</text>')
if final:
    o.append(f'<text class="lab" x="{X(n - 1):.0f}" y="{y0 + 22}" text-anchor="middle" style="fill:#f3f6ff">验收 final</text>')
    o.append(f'<text class="lab" x="{X(n - 1):.0f}" y="{y0 + 40}" text-anchor="middle">{labels[-1]}</text>')
o.append(f'<text class="lab" x="{x0 - 10}" y="{y0 + 22}" text-anchor="end">轮</text>')
lx = x0
for col, name in ((GREEN, "读起来像人 reads as a person"), (BLUE, "符合人设 in character")):
    o.append(f'<rect x="{lx}" y="{H - 34}" width="14" height="14" rx="3" fill="{col}"/><text class="lab" x="{lx + 22}" y="{H - 22}">{name}</text>')
    lx += 270
if final:
    o.append(f'<rect x="{lx + 2}" y="{H - 32}" width="10" height="10" transform="rotate(45 {lx + 7} {H - 27})" fill="{GREEN}"/>'
             f'<text class="lab" x="{lx + 22}" y="{H - 22}">没见过的场景{"，两组 reviewer" if second else ""} · never-seen{", two panels" if second else ""}</text>')
o.append('</svg>')
Path(a.out).write_text("\n".join(o), encoding="utf-8")
print("wrote", a.out, [(s["human_pass"], s["persona_pass"]) for s in pts])

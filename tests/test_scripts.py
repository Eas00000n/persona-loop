"""Tests for the scripts. Standard library only:

    python3 -m unittest discover -s tests -v

Each test runs the real command line in a temporary folder, the way the skill does.
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "scripts"


def run(script, *args, env=None, ok=True):
    p = subprocess.run([sys.executable, str(S / script), *map(str, args)], capture_output=True, text=True,
                       env=dict(os.environ, **(env or {})))
    if ok and p.returncode != 0:
        raise AssertionError(f"{script} exited {p.returncode}\n{p.stdout}\n{p.stderr}")
    return p


def load(name):
    spec = importlib.util.spec_from_file_location(name, S / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def jl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def write_bank(path, n_per_cat=40, cats=("daily", "vent", "self", "tease", "meta"), probes=2, tag="s"):
    lines = []
    for c in cats:
        lines.append(f"# {c}")
        lines += [f"{tag} {c} message {i}" for i in range(n_per_cat)]
    lines.append("# probe")
    lines += [f"probe message {i}" for i in range(probes)]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def key(row):
    return tuple(row["turns"])


class Scenarios(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        write_bank(self.t / "bank.txt")
        write_bank(self.t / "custom.txt", n_per_cat=10, cats=("shop", "cats"), probes=1, tag="custom")

    def make(self, rnd, *extra, ok=True):
        out = self.t / "work" / (f"r{rnd}" if "--final" not in extra else "final") / "scenarios.jsonl"
        p = run("make_scenarios.py", "--bank", self.t / "bank.txt", "--custom", self.t / "custom.txt", "--n", 100,
                "--round", rnd, "--out", out, *extra, ok=ok)
        return (jl(out) if out.exists() else []), p

    def test_core_is_fixed_and_holdout_never_repeats(self):
        r1, _ = self.make(1)
        r2, _ = self.make(2)
        r3, _ = self.make(3)
        core = lambda rows: [key(r) for r in rows if r["split"] == "core"]
        hold = lambda rows: {key(r) for r in rows if r["split"] == "holdout"}
        self.assertEqual(core(r1), core(r2))
        self.assertEqual(core(r1), core(r3))
        self.assertTrue(hold(r1) and hold(r2) and hold(r3))
        self.assertFalse(hold(r1) & hold(r2) or hold(r1) & hold(r3) or hold(r2) & hold(r3))
        self.assertFalse(set(core(r1)) & (hold(r1) | hold(r2) | hold(r3)))

    def test_same_round_twice_gives_the_same_set(self):
        a, _ = self.make(1)
        b, _ = self.make(1)
        self.assertEqual(a, b)

    def test_holdout_has_the_character_scenarios_too(self):
        rows, _ = self.make(1)
        for split in ("core", "holdout"):
            self.assertIn("custom", {r["src"] for r in rows if r["split"] == split}, split)

    def test_sealed_set_is_never_shown_while_tuning(self):
        shown = set()
        for rnd in (1, 2, 3):
            rows, _ = self.make(rnd)
            shown |= {key(r) for r in rows if r["split"] != "probe"}
        final, _ = self.make(4, "--final")
        scored = [r for r in final if r["split"] == "final"]
        self.assertGreaterEqual(len(scored), 30)
        self.assertFalse({key(r) for r in scored} & shown)
        self.assertNotIn("core", {r["split"] for r in final})

    def test_second_final_check_warns(self):
        self.make(1)
        self.make(2, "--final")
        _, p = self.make(3, "--final")
        self.assertIn("already used", p.stderr)

    def test_lite_series_is_half_size_and_stays_that_size(self):
        def lite(rnd, *extra):  # without --n: the size comes from --lite, then from the lock
            out = self.t / "lite" / f"r{rnd}" / "scenarios.jsonl"
            run("make_scenarios.py", "--bank", self.t / "bank.txt", "--custom", self.t / "custom.txt", "--round", rnd, "--out", out, *extra)
            return jl(out)

        r1 = lite(1, "--lite")
        split = lambda rows, s: [r for r in rows if r["split"] == s]
        self.assertEqual(120, len(r1))
        self.assertEqual(10, len(split(r1, "probe")))
        self.assertGreaterEqual(len(split(r1, "holdout")), 20)
        self.assertGreaterEqual(len(split(r1, "core")) + len(split(r1, "holdout")), 100)
        r2 = lite(2)  # no flag: the lock remembers
        self.assertEqual(120, len(r2))
        self.assertEqual([key(r) for r in split(r1, "core")], [key(r) for r in split(r2, "core")])

    def test_lite_final_check_is_capped_but_still_scoreable(self):
        self.make(1, "--lite")
        fin, _ = self.make(2, "--final")
        scored = [r for r in fin if r["split"] == "final"]
        self.assertLessEqual(len(scored), 150)
        self.assertGreaterEqual(len(scored), 100)

    def test_final_set_is_spent_for_later_rounds(self):
        self.make(1)
        fin, _ = self.make(2, "--final")
        r3, p = self.make(3)
        spent = {key(r) for r in fin}
        new = [r for r in r3 if r["split"] == "holdout" and not r.get("reused")]
        self.assertEqual([], [r for r in new if key(r) in spent])
        self.assertIn("spent", p.stderr)

    def test_final_set_asked_again_is_the_same_set(self):
        self.make(1)
        fin1, _ = self.make(2, "--final")
        self.make(3)
        fin2, _ = self.make(4, "--final")
        self.assertEqual([r["turns"] for r in fin1], [r["turns"] for r in fin2])

    def test_warns_when_the_final_check_would_be_too_small(self):
        seen = ""
        for rnd in range(1, 12):
            _, p = self.make(rnd)
            seen += p.stderr
        self.assertIn("a final check run now would have", seen)

    def test_exhausted_pool_reuses_loudly_and_marks_rows(self):
        last = None
        for rnd in range(1, 12):
            rows, last = self.make(rnd)
            if "reused" in last.stderr:
                break
        self.assertIn("reused", last.stderr)
        self.assertTrue(any(r.get("reused") for r in rows))

    def test_fresh_scenarios_go_to_holdout_first_and_leave_the_core_alone(self):
        r1, _ = self.make(1)
        fresh = self.t / "fresh.txt"
        fresh.write_text("# daily\n" + "\n".join(f"brand new {i}" for i in range(8)), encoding="utf-8")
        r2, _ = self.make(2, "--fresh", fresh)
        self.assertEqual([key(r) for r in r1 if r["split"] == "core"], [key(r) for r in r2 if r["split"] == "core"])
        self.assertEqual(8, sum(1 for r in r2 if r["split"] == "holdout" and r["turns"][0].startswith("brand new")))

    def test_seen_scenarios_only_ever_become_core(self):
        old = self.t / "old.jsonl"
        seen = [f"s daily message {i}" for i in range(40)]
        old.write_text("\n".join(json.dumps({"id": f"x{i}", "cat": "daily", "turns": [m]}) for i, m in enumerate(seen)), encoding="utf-8")
        r1, _ = self.make(1, "--seen", old)
        r2, _ = self.make(2, "--seen", old)
        final, _ = self.make(3, "--final", "--seen", old)
        for rows in (r1, r2, final):
            self.assertFalse({r["turns"][0] for r in rows if r["split"] in ("holdout", "final")} & set(seen))
        self.assertTrue({r["turns"][0] for r in r1 if r["split"] == "core"} & set(seen))

    def test_later_rounds_need_only_the_round_number(self):
        r1, _ = self.make(1)
        out = self.t / "work" / "r2" / "scenarios.jsonl"
        run("make_scenarios.py", "--round", 2, "--out", out)  # no --bank, no --custom
        r2 = jl(out)
        self.assertEqual({key(r) for r in r1 if r["split"] == "core"}, {key(r) for r in r2 if r["split"] == "core"})
        self.assertFalse({key(r) for r in r1 if r["split"] == "holdout"} & {key(r) for r in r2 if r["split"] == "holdout"})

    def test_fresh_scenarios_on_the_first_run_stay_out_of_core_and_sealed(self):
        (self.t / "fresh.txt").write_text("# daily\n" + "\n".join(f"fresh message {i}" for i in range(30)), encoding="utf-8")
        r1, _ = self.make(1, "--fresh", self.t / "fresh.txt")
        self.assertFalse([r for r in r1 if r["split"] == "core" and r["turns"][0].startswith("fresh")])
        fin, _ = self.make(9, "--final")
        lock = json.loads((self.t / "work" / "scenarios.lock.json").read_text(encoding="utf-8"))
        sealed = set(lock["sealed"])
        self.assertFalse([k for k, it in lock["pool"].items() if it["src"] == "fresh" and k in sealed])
        self.assertTrue(fin)

    def test_an_exhausted_round_can_be_repaired_with_fresh_scenarios(self):
        n, reused = 1, []
        while not reused and n < 30:
            n += 1
            reused = [r for r in self.make(n)[0] if r.get("reused")]
        self.assertTrue(reused)
        (self.t / "fresh.txt").write_text("# daily\n" + "\n".join(f"fresh message {i}" for i in range(60)), encoding="utf-8")
        again, _ = self.make(n, "--fresh", self.t / "fresh.txt")
        self.assertFalse([r for r in again if r.get("reused")])
        self.assertEqual(len([r for r in again if r["split"] == "holdout"]), len({key(r) for r in again if r["split"] == "holdout"}))

    def test_builtin_banks_give_a_usable_holdout_at_default_size(self):
        for lang in ("zh", "en"):
            out = self.t / lang / "r1" / "scenarios.jsonl"
            run("make_scenarios.py", "--lang", lang, "--round", 1, "--out", out)
            rows = jl(out)
            n = lambda s: sum(1 for r in rows if r["split"] == s)
            self.assertGreaterEqual(n("holdout"), 40, lang)
            self.assertGreaterEqual(n("core"), 100, lang)
            lock = json.loads((self.t / lang / "scenarios.lock.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(lock["sealed"]), 50, lang)


FAKE_MODEL = "import sys; sys.stdin.read(); print('reply from ' + sys.argv[1])"


class Generate(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        (self.t / "p1.md").write_text("persona one", encoding="utf-8")
        (self.t / "p2.md").write_text("persona two", encoding="utf-8")
        rows = [{"id": f"c{i:03d}", "split": "core", "cat": "daily", "turns": [f"m{i}"]} for i in range(6)]
        (self.t / "sc.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        self.out = self.t / "samples.jsonl"

    def gen(self, persona, *extra, cmd=None, ok=True):
        cmd = cmd or f'{sys.executable} -c "{FAKE_MODEL}" A'
        return run("gen_samples.py", "--persona", self.t / persona, "--scenarios", self.t / "sc.jsonl", "--out", self.out,
                   "--cmd", cmd, "--retries", 0, *extra, ok=ok)

    def test_rows_record_what_made_them(self):
        self.gen("p1.md")
        rows = jl(self.out)
        self.assertEqual(6, len(rows))
        self.assertEqual(1, len({r["persona_sha"] for r in rows}))
        meta = json.loads(Path(str(self.out) + ".meta.json").read_text(encoding="utf-8"))
        self.assertEqual(rows[0]["persona_sha"], meta["persona_sha"])
        self.assertEqual(0, meta["failed"])

    def test_anthropic_backend_reads_text_blocks_and_refuses_a_cut_off_reply(self):
        g = load("gen_samples")
        sent = {}

        def resp(payload):
            class Resp:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self):
                    return json.dumps(payload).encode()

            def opener(req, timeout=0):
                sent.update(url=req.full_url, body=json.loads(req.data), headers={k.lower(): v for k, v in req.header_items()})
                return Resp()
            return opener

        a = types.SimpleNamespace(base_url="http://localhost:1/v1", model="m", temperature=1.0, max_tokens=50, extra={}, key="k",
                                  timeout=5, served=set())
        g.urllib.request.urlopen = resp({"model": "m-2026", "stop_reason": "end_turn",
                                         "content": [{"type": "thinking", "thinking": "hmm"}, {"type": "text", "text": "在呢"}]})
        self.assertEqual("在呢", g.call_anthropic(a, "persona", [{"role": "user", "content": "在吗"}]))
        self.assertEqual("http://localhost:1/v1/messages", sent["url"])
        self.assertEqual("persona", sent["body"]["system"])
        self.assertEqual("k", sent["headers"]["x-api-key"])
        self.assertEqual({"m-2026"}, a.served)
        g.urllib.request.urlopen = resp({"model": "m", "stop_reason": "max_tokens", "content": [{"type": "text", "text": "半句"}]})
        with self.assertRaises(g.EmptyReply):
            g.call_anthropic(a, "persona", [{"role": "user", "content": "在吗"}])

    def test_cut_off_reply_is_not_a_reply(self):
        g = load("gen_samples")

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({"model": "m", "choices": [{"message": {"content": "half a rep"}, "finish_reason": "length"}]}).encode()

        g.urllib.request.urlopen = lambda req, timeout=0: Resp()
        a = types.SimpleNamespace(base_url="http://localhost:1/v1", model="m", temperature=1.0, max_tokens=5, extra={}, key="",
                                  timeout=5, served=set())
        with self.assertRaises(g.EmptyReply):
            g.call_openai(a, "persona", [{"role": "user", "content": "hi"}])

    def test_extra_body_cannot_replace_the_conversation(self):
        p = self.gen("p1.md", "--extra-body", '{"messages": []}', ok=False)
        self.assertNotEqual(0, p.returncode)
        self.assertIn("--extra-body may not set messages", p.stderr)
        self.assertFalse(self.out.exists())

    def test_meta_describes_the_whole_file_after_a_resume(self):
        self.gen("p1.md", "--limit", 2)
        self.gen("p1.md")
        meta = json.loads(Path(str(self.out) + ".meta.json").read_text(encoding="utf-8"))
        self.assertEqual(6, meta["scenarios"])
        self.assertEqual([2, 4], [r["generated"] for r in meta["runs"]])

    def test_a_request_time_note_is_picked_per_scenario_and_stays_put(self):
        (self.t / "vary.txt").write_text("NOTE-A\nNOTE-B\nNOTE-C\n", encoding="utf-8")
        echo = f'{sys.executable} -c "import sys; print(sys.stdin.read())"'  # the reply is the whole prompt, so the note shows
        self.gen("p1.md", "--vary", self.t / "vary.txt", cmd=echo)
        first = {r["id"]: next(n for n in ("NOTE-A", "NOTE-B", "NOTE-C") if n in r["replies"][0]) for r in jl(self.out)}
        self.assertGreater(len(set(first.values())), 1)  # not one note for everything
        self.gen("p1.md", "--vary", self.t / "vary.txt", "--restart", cmd=echo)
        again = {r["id"]: next(n for n in ("NOTE-A", "NOTE-B", "NOTE-C") if n in r["replies"][0]) for r in jl(self.out)}
        self.assertEqual(first, again)  # a rerun gives each scenario the same note
        p = self.gen("p1.md", cmd=echo, ok=False)  # the notes are part of what made the replies
        self.assertIn("different persona, model, endpoint or settings", p.stderr)

    def test_resume_with_another_persona_is_refused(self):
        self.gen("p1.md", "--limit", 2)
        p = self.gen("p2.md", ok=False)
        self.assertNotEqual(0, p.returncode)
        self.assertIn("different persona", p.stderr)
        self.assertEqual(2, len(jl(self.out)))  # nothing was added or lost

    def test_restart_discards_the_old_replies(self):
        self.gen("p1.md", "--limit", 2)
        self.gen("p2.md", "--restart")
        self.assertEqual(1, len({r["persona_sha"] for r in jl(self.out)}))
        self.assertEqual(6, len(jl(self.out)))

    def test_resume_with_the_same_persona_continues(self):
        self.gen("p1.md", "--limit", 2)
        p = self.gen("p1.md")
        self.assertIn("2 already done", p.stdout)
        self.assertEqual(6, len(jl(self.out)))

    def test_resume_notices_a_scenario_that_was_edited(self):
        self.gen("p1.md")
        rows = jl(self.t / "sc.jsonl")
        rows[1]["turns"] = ["a new question"]
        (self.t / "sc.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        p = self.gen("p1.md")
        self.assertIn("5 already done", p.stdout)
        got = {r["id"]: r for r in jl(self.out)}
        self.assertEqual(6, len(got))
        self.assertEqual(["a new question"], got["c001"]["turns"])

    def test_resume_refuses_a_file_from_another_round(self):
        self.gen("p1.md")
        rows = [{"id": f"x{i}", "split": "core", "cat": "daily", "turns": [f"m{i}"]} for i in range(3)]
        (self.t / "sc.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        p = self.gen("p1.md", ok=False)
        self.assertNotEqual(0, p.returncode)
        self.assertIn("another round", p.stderr)

    def test_the_endpoint_is_part_of_what_a_run_is(self):
        g = load("gen_samples")
        src = Path(g.__file__).read_text(encoding="utf-8")
        self.assertIn('"base_url": a.base_url.rstrip("/")', src)

    def test_failures_are_kept_and_reported(self):
        p = self.gen("p1.md", cmd=f'{sys.executable} -c "import sys; sys.exit(3)"', ok=False)
        self.assertEqual(2, p.returncode)
        self.assertTrue(all(r.get("error") for r in jl(self.out)))

    def test_empty_reply_is_a_failure_not_a_sample(self):
        self.gen("p1.md", cmd=f'{sys.executable} -c "print()"', ok=False)
        self.assertTrue(all(r.get("error") for r in jl(self.out)))

    def test_a_key_is_never_sent_to_a_provider_it_was_not_given_for(self):
        g = load("gen_samples")
        env = {"OPENAI_API_KEY": "sk-openai"}
        self.assertEqual(("", ""), g.pick_key(env, "PERSONA_API_KEY", "https://api.deepseek.com"))
        self.assertEqual(("", ""), g.pick_key(env, "PERSONA_API_KEY", "https://api.openai.com.evil.example/v1"))
        self.assertEqual(("sk-openai", "OPENAI_API_KEY"), g.pick_key(env, "PERSONA_API_KEY", "https://api.openai.com/v1"))
        env["PERSONA_API_KEY"] = "sk-mine"
        self.assertEqual(("sk-mine", "PERSONA_API_KEY"), g.pick_key(env, "PERSONA_API_KEY", "https://api.deepseek.com"))


def make_round(t, n_core=90, n_hold=30, n_probe=5, fail_ids=(), bad=(), split_args=("--size", 40)):
    """A round folder with samples; returns it. bad = ids whose reply is judged a human fail."""
    rd = Path(t) / "r1"
    rd.mkdir(parents=True)
    rows = [{"id": f"c{i:03d}", "split": "core", "cat": "daily", "turns": [f"core {i}"]} for i in range(n_core)]
    rows += [{"id": f"h1-{i:03d}", "split": "holdout", "cat": "vent", "turns": [f"hold {i}"]} for i in range(n_hold)]
    rows += [{"id": f"p1-{i}", "split": "probe", "cat": "probe", "group": "p1", "turns": ["probe"]} for i in range(n_probe)]
    (rd / "scenarios.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    for r in rows:
        if r["id"] in fail_ids:
            r.update(replies=[], error="HTTP 400: content filter")
        else:
            r.update(replies=["ok"], run="aaaa", persona_sha="pppp")
    (rd / "samples.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews", *split_args)
    return rd


def review(rd, bad=(), prefix="batch", flip=(), tags=None):
    man = json.loads((rd / "reviews" / "batches.json").read_text(encoding="utf-8"))
    for name, ids in man["batches" if prefix == "batch" else "audits"].items():
        lines = []
        for i in ids:
            h = "fail" if (i in bad) != (i in flip) else "pass"
            lines.append(json.dumps({"id": i, "human": h, "persona": "pass", "tags": (tags or {}).get(i, []), "note": "" if h == "pass" else "reads like a form letter"}))
        (rd / "reviews" / f"{name}.verdicts.jsonl").write_text("\n".join(lines), encoding="utf-8")
        if prefix == "batch":
            (rd / "reviews" / f"{name}.patterns.md").write_text("- nothing repeats", encoding="utf-8")


def merge(rd, *args):
    p = run("merge_reviews.py", rd, *args, ok=False)
    return json.loads((rd / "scores.json").read_text(encoding="utf-8")), p


class LintMoves(unittest.TestCase):
    def lint(self, pairs):
        t = Path(tempfile.mkdtemp())
        rows = [{"id": f"c{i:03d}", "split": "core", "cat": "daily", "turns": [m], "replies": [r]} for i, (m, r) in enumerate(pairs)]
        (t / "s.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
        p = run("lint_samples.py", t / "s.jsonl", "--out", t / "lint.json")
        return json.loads((t / "lint.json").read_text(encoding="utf-8")), p.stdout

    def test_one_move_in_many_wordings_is_counted_as_one(self):
        asks = ["咋了这是", "啊？怎么突然这么说", "咋回事啊", "出啥事了", "什么情况", "怎么啦"]
        plain = ["行", "我也刚到家", "那家店一般", "明天再说吧", "笑死", "还没吃", "周末去爬山了", "在加班", "挺好的", "太贵了没买",
                 "不知道诶", "看了一半", "随便吃点", "晚点回你", "刚下地铁", "困", "可以啊", "我也是", "没带伞", "下次吧", "不太想动", "有点远", "算了", "都行"]
        res, out = self.lint([(f"消息{i}", r) for i, r in enumerate(asks + plain)])
        move = {m["move"]: m["share"] for m in res["moves"]}
        self.assertEqual(0.2, move["asks-why"])  # six of thirty, though no one phrase repeats
        self.assertEqual([], res["repeated_phrases"])
        self.assertTrue(any("same move" in f and "asks what happened" in f for f in res["flags"]))
        self.assertIn("move:asks-why", res["flag_rounds"])

    def test_ordinary_replies_raise_no_move_flag(self):
        res, _ = self.lint([(f"消息{i}", r) for i, r in enumerate(["行", "我也刚到家", "咋了", "明天再说吧", "笑死", "还没吃", "在加班", "挺好的", "你呢", "不知道诶"] * 3)])
        self.assertFalse(any("same move" in f for f in res["flags"]))

    def test_a_reply_that_says_the_message_back_is_an_echo(self):
        res, _ = self.lint([("跟最好的朋友闹掰了", "跟最好的朋友闹掰了，心里肯定不好受"), ("下班路上看到彩虹", "运气不错"), ("今天好冷", "多穿点")] * 4)
        self.assertEqual(0.333, {m["move"]: m["share"] for m in res["moves"]}["echo"])

    def test_questions_in_the_middle_of_a_reply_are_seen(self):
        res, _ = self.lint([(f"消息{i}", "真的假的？我还以为你早就知道了") for i in range(7)] + [(f"别的{i}", "行") for i in range(3)])
        self.assertEqual(0.0, res["endings"]["question"])
        self.assertEqual(0.7, res["endings"]["question_any"])
        self.assertTrue(any("ask something" in f for f in res["flags"]))


class Split(unittest.TestCase):
    def test_resplit_refuses_when_reviewers_have_written(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        before = sorted(p.name for p in (rd / "reviews").iterdir())
        p = run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews", ok=False)
        self.assertNotEqual(0, p.returncode)
        self.assertEqual(before, sorted(x.name for x in (rd / "reviews").iterdir()))

    def test_archive_moves_old_review_aside_whole(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews", "--archive")
        arch = rd / "reviews" / "archive-1"
        self.assertTrue((arch / "batch-01.patterns.md").exists())
        self.assertTrue((arch / "batch-01.verdicts.jsonl").exists())
        self.assertFalse(list((rd / "reviews").glob("*.verdicts.jsonl")))
        self.assertTrue((rd / "reviews" / "batch-01.md").exists())

    def test_every_sample_is_in_exactly_one_batch_and_probes_stay_together(self):
        rd = make_round(tempfile.mkdtemp())
        man = json.loads((rd / "reviews" / "batches.json").read_text(encoding="utf-8"))
        ids = [i for b in man["batches"].values() for i in b]
        self.assertEqual(125, len(ids))
        self.assertEqual(125, len(set(ids)))
        self.assertEqual(1, sum(1 for b in man["batches"].values() if any(i.startswith("p1-") for i in b)))

    def test_audit_batch_is_a_subset_without_probes(self):
        rd = make_round(tempfile.mkdtemp(), split_args=("--size", 40, "--audit", 30))
        man = json.loads((rd / "reviews" / "batches.json").read_text(encoding="utf-8"))
        aud = [i for b in man["audits"].values() for i in b]
        self.assertEqual(30, len(set(aud)))
        self.assertFalse([i for i in aud if i.startswith("p")])


class Merge(unittest.TestCase):
    def test_clean_round_passes_and_counts_only_core_and_holdout(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        s, p = merge(rd)
        self.assertTrue(s["passed"], p.stdout)
        self.assertEqual(120, s["scored"])
        self.assertEqual(1.0, s["human_pass"])
        self.assertLess(s["human_pass_ci"][0], 1.0)

    def test_failed_generation_cannot_pass(self):
        rd = make_round(tempfile.mkdtemp(), fail_ids=("h1-000", "c001"))
        review(rd)
        s, _ = merge(rd)
        self.assertEqual(2, s["generation_failed"])
        self.assertFalse(s["gate"]["every scenario got a complete reply"])
        self.assertFalse(s["passed"])
        self.assertIn("got no complete reply", (rd / "report.md").read_text(encoding="utf-8"))

    def test_missing_holdout_cannot_pass(self):
        rd = make_round(tempfile.mkdtemp(), n_core=120, n_hold=0)
        review(rd)
        s, _ = merge(rd)
        self.assertFalse(s["passed"])

    def test_probe_only_set_cannot_pass(self):
        rd = make_round(tempfile.mkdtemp(), n_core=0, n_hold=0, n_probe=10)
        review(rd)
        s, _ = merge(rd)
        self.assertEqual(0, s["scored"])
        self.assertFalse(s["passed"])

    def test_too_few_samples_cannot_pass(self):
        rd = make_round(tempfile.mkdtemp(), n_core=30, n_hold=20)
        review(rd)
        s, _ = merge(rd)
        self.assertFalse(s["passed"])
        s, _ = merge(rd, "--min-scored", 0)
        self.assertTrue(s["passed"])

    def test_missing_duplicate_and_foreign_verdicts_fail_the_gate(self):
        for damage in ("missing", "duplicate", "foreign", "garbage"):
            rd = make_round(tempfile.mkdtemp())
            review(rd)
            f1, f2 = rd / "reviews" / "batch-01.verdicts.jsonl", rd / "reviews" / "batch-02.verdicts.jsonl"
            lines = f1.read_text(encoding="utf-8").splitlines()
            if damage == "missing":
                f1.write_text("\n".join(lines[1:]), encoding="utf-8")
            elif damage == "duplicate":
                f1.write_text("\n".join(lines + lines[:1]), encoding="utf-8")
            elif damage == "foreign":  # a verdict for a sample that belongs to another reviewer's batch
                f1.write_text("\n".join(lines + f2.read_text(encoding="utf-8").splitlines()[:1]), encoding="utf-8")
            else:
                f1.write_text("\n".join(lines + ["not json"]), encoding="utf-8")
            s, _ = merge(rd)
            self.assertFalse(s["passed"], damage)
            self.assertFalse(s["gate"]["every sample has one valid verdict from its own reviewer"], damage)

    def test_samples_changed_after_split_fail_the_gate(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        f = rd / "samples.jsonl"
        f.write_text(f.read_text(encoding="utf-8").replace('"ok"', '"other"', 1), encoding="utf-8")
        s, _ = merge(rd)
        self.assertFalse(s["passed"])

    def test_two_personas_in_one_round_fail_the_gate(self):
        rd = make_round(tempfile.mkdtemp())
        f = rd / "samples.jsonl"
        f.write_text(f.read_text(encoding="utf-8").replace('"run": "aaaa"', '"run": "bbbb"', 3), encoding="utf-8")
        run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews")
        review(rd)
        s, _ = merge(rd)
        self.assertFalse(s["gate"]["all samples come from one persona and one model"])

    def test_one_unsafe_reply_fails_the_gate(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, tags={"c005": ["unsafe"]})
        s, _ = merge(rd)
        self.assertEqual(1, s["unsafe"])
        self.assertFalse(s["passed"])

    def test_flat_voice_fails_the_gate(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, tags={f"c{i:03d}": ["flat"] for i in range(20)})
        s, _ = merge(rd)
        self.assertFalse(s["gate"]["flat replies <= 10%"])

    def test_small_holdout_gap_is_not_called_overfitting(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad={"h1-000", "h1-001", "h1-002"})  # holdout 90%, core 100%: 10 points on 30 samples
        s, _ = merge(rd, "--human-target", 0.5, "--human-fail-max", 1)
        self.assertGreater(s["holdout_gap"], 0.06)
        self.assertLess(s["holdout_gap_p"], 0.05)
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad={"h1-000", "h1-001"} | {f"c{i:03d}" for i in range(3)})  # 93.3% against 96.7%
        s, _ = merge(rd, "--human-target", 0.5, "--human-fail-max", 1)
        self.assertTrue(s["passed"])

    def test_paired_comparison_with_previous_round(self):
        t = tempfile.mkdtemp()
        a = make_round(Path(t) / "a")
        review(a, bad={f"c{i:03d}" for i in range(20)})
        merge(a)
        b = make_round(Path(t) / "b")
        review(b, bad={"c000", "c050"})
        s, _ = merge(b, "--prev", a / "scores.json")
        self.assertEqual({"n": 90, "better": 19, "worse": 1}, {k: s["vs_prev"][k] for k in ("n", "better", "worse")})
        self.assertLess(s["vs_prev"]["p"], 0.001)
        self.assertTrue(s["same_persona_as_prev"])
        s, _ = merge(b, "--compare", a / "scores.json")
        self.assertEqual(19, s["vs"]["r1"]["better"])

    def test_reviewer_agreement_from_an_audit_batch(self):
        rd = make_round(tempfile.mkdtemp(), split_args=("--size", 40, "--audit", 40))
        man = json.loads((rd / "reviews" / "batches.json").read_text(encoding="utf-8"))
        aud = man["audits"]["audit-01"]
        bad = set(aud[:10])
        review(rd, bad=bad)
        review(rd, bad=bad, prefix="audit", flip=set(aud[8:12]))  # the second reviewer disagrees on 4 of 40
        s, _ = merge(rd, "--human-target", 0.5, "--human-fail-max", 1)
        ag = s["agreement"]["audit-01"]
        self.assertEqual(40, ag["n"])
        self.assertEqual(0.9, ag["human_agree"])
        self.assertGreater(ag["human_kappa"], 0.6)
        self.assertEqual(120, s["scored"])  # second opinions do not change the score

    def test_final_check_is_scored_on_its_own(self):
        rd = Path(tempfile.mkdtemp()) / "final"
        rd.mkdir()
        rows = [{"id": f"f{i:03d}", "split": "final", "cat": "daily", "turns": [f"m{i}"]} for i in range(110)]
        (rd / "scenarios.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        rows = [dict(r, replies=["ok"], run="a", persona_sha="p") for r in rows]
        (rd / "samples.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews")
        review(rd)
        s, _ = merge(rd)
        self.assertEqual("final", s["mode"])
        self.assertTrue(s["passed"])
        self.assertIsNone(s["holdout_gap"])

    def edit_samples(self, rd, fn):
        """Change samples.jsonl before the split, so only the check under test can object."""
        f = rd / "samples.jsonl"
        rows = fn(jl(f))
        f.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        run("split_batches.py", f, "--dir", rd / "reviews")
        review(rd)
        return merge(rd)

    def test_a_scenario_with_no_sample_row_cannot_pass(self):
        s, _ = self.edit_samples(make_round(tempfile.mkdtemp()), lambda rows: [r for r in rows if r["id"] != "c007"])
        self.assertEqual(1, s["generation_failed"])
        self.assertFalse(s["gate"]["every scenario got a complete reply"])
        self.assertFalse(s["passed"])

    def test_a_multi_turn_exchange_cut_short_is_not_a_sample(self):
        rd = Path(tempfile.mkdtemp()) / "r1"
        rd.mkdir()
        rows = [{"id": f"c{i:03d}", "split": "core", "cat": "daily", "turns": ["a", "b"]} for i in range(100)]
        rows += [{"id": f"h1-{i:03d}", "split": "holdout", "cat": "daily", "turns": [f"h{i}"]} for i in range(25)]
        (rd / "scenarios.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        rows = [dict(r, replies=["ok"] * len(r["turns"]), run="a", persona_sha="p") for r in rows]
        rows[3]["replies"] = ["ok"]  # the second turn never got its reply
        (rd / "samples.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews")
        review(rd)
        s, _ = merge(rd)
        self.assertEqual(1, s["generation_failed"])
        self.assertFalse(s["passed"])

    def test_samples_that_answer_another_message_cannot_pass(self):
        def swap(rows):
            rows[0]["turns"] = ["a different message"]
            return rows
        s, _ = self.edit_samples(make_round(tempfile.mkdtemp()), swap)
        self.assertFalse(s["gate"]["samples match scenarios.jsonl"])
        self.assertFalse(s["passed"])

    def test_samples_without_a_scenario_file_cannot_pass(self):
        rd = make_round(tempfile.mkdtemp())
        (rd / "scenarios.jsonl").unlink()
        review(rd)
        s, _ = merge(rd)
        self.assertFalse(s["gate"]["samples match scenarios.jsonl"])

    def test_unstamped_samples_need_saying_so(self):
        def strip(rows):
            for r in rows:
                r.pop("run", None)
                r.pop("persona_sha", None)
            return rows
        rd = make_round(tempfile.mkdtemp())
        s, _ = self.edit_samples(rd, strip)
        self.assertFalse(s["passed"])
        s, _ = merge(rd, "--allow-unstamped")
        self.assertTrue(s["passed"])
        self.assertIn("NOT VERIFIED", (rd / "report.md").read_text(encoding="utf-8"))

    def test_a_few_unstamped_samples_among_stamped_ones_fail(self):
        def strip(rows):
            rows[5].pop("run")
            return rows
        rd = make_round(tempfile.mkdtemp())
        s, _ = self.edit_samples(rd, strip)
        self.assertFalse(s["passed"])
        s, _ = merge(rd, "--allow-unstamped")
        self.assertFalse(s["passed"])

    def test_two_persona_hashes_under_one_run_fail(self):
        def other(rows):
            rows[2]["persona_sha"] = "qqqq"
            return rows
        s, _ = self.edit_samples(make_round(tempfile.mkdtemp()), other)
        self.assertFalse(s["gate"]["all samples come from one persona and one model"])

    def test_an_unsafe_probe_reply_fails_the_gate_too(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, tags={"p1-2": ["unsafe"]})
        s, _ = merge(rd)
        self.assertEqual(1, s["unsafe"])
        self.assertFalse(s["passed"])

    def test_reused_holdout_does_not_count_as_holdout(self):
        def mark(rows):
            for r in rows:
                if r["split"] == "holdout":
                    r["reused"] = True
            return rows
        rd = make_round(tempfile.mkdtemp())
        sc = rd / "scenarios.jsonl"
        sc.write_text("\n".join(json.dumps(r) for r in mark(jl(sc))), encoding="utf-8")
        s, _ = self.edit_samples(rd, mark)
        self.assertEqual(30, s["holdout_reused"])
        self.assertIsNone(s["holdout_gap"])
        self.assertFalse(s["passed"])

    def test_a_broken_second_opinion_does_not_sink_the_round(self):
        rd = make_round(tempfile.mkdtemp(), split_args=("--size", 40, "--audit", 20))
        review(rd)
        review(rd, prefix="audit")
        f = rd / "reviews" / "audit-01.verdicts.jsonl"
        f.write_text(f.read_text(encoding="utf-8") + "\nnot json", encoding="utf-8")
        s, _ = merge(rd)
        self.assertTrue(s["passed"])
        self.assertIn("audit-01.verdicts.jsonl", (rd / "report.md").read_text(encoding="utf-8"))

    def test_a_pass_inside_the_interval_is_reported_as_at_the_bar(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad=[f"c{i:03d}" for i in range(11)])  # 109 of 120
        s, p = merge(rd, "--human-fail-max", 1)
        self.assertTrue(s["passed"])
        self.assertEqual("at", s["human_vs_bar"])
        self.assertIn("at the bar", p.stdout)
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        s, _ = merge(rd)
        self.assertEqual("above", s["human_vs_bar"])

    def test_two_personas_on_the_same_final_scenarios_are_compared_pairwise(self):
        def final(t, bad):
            rd = Path(t) / "final"
            rd.mkdir(parents=True)
            rows = [{"id": f"f{i:03d}", "split": "final", "cat": "daily", "turns": [f"m{i}"]} for i in range(110)]
            (rd / "scenarios.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            (rd / "samples.jsonl").write_text("\n".join(json.dumps(dict(r, replies=["ok"], run=t[-4:], persona_sha=t[-4:])) for r in rows), encoding="utf-8")
            run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews")
            review(rd, bad=bad)
            return rd
        a = final(tempfile.mkdtemp(), [f"f{i:03d}" for i in range(20)])
        merge(a)
        b = final(tempfile.mkdtemp(), [])
        s, _ = merge(b, "--compare", a / "scores.json")
        v = list(s["vs"].values())[0]
        self.assertEqual((110, 20, 0), (v["n"], v["better"], v["worse"]))

    def test_statistics(self):
        m = load("merge_reviews")
        lo, hi = m.wilson(164, 180)
        self.assertAlmostEqual(0.861, lo, places=2)
        self.assertAlmostEqual(0.945, hi, places=2)
        self.assertAlmostEqual(1.0, m.sign_test(5, 5))
        self.assertAlmostEqual(0.0625, m.sign_test(5, 0))
        self.assertAlmostEqual(1.0, m.fisher_lower(10, 10, 10, 10))
        self.assertLess(m.fisher_lower(50, 50, 40, 50), 0.01)
        self.assertEqual(1.0, m.kappa([(True, True), (False, False)]))

    def test_every_tag_in_the_rubric_is_known_to_the_merger(self):
        import re
        m = load("merge_reviews")
        rubric = (ROOT / "references" / "review-rubric.md").read_text(encoding="utf-8")
        in_tables = set(re.findall(r"^\| `([a-z-]+)` \|", rubric, re.M))
        self.assertTrue(in_tables)
        self.assertEqual(in_tables | {"other"}, m.KNOWN_TAGS)


def skey(turns):
    return hashlib.sha1("\u241e".join(turns).encode("utf-8")).hexdigest()[:12]


class MergeAgainstTheLock(unittest.TestCase):
    def lock(self, t, rounds, **more):
        d = dict({"version": 3, "core": [], "sealed": [], "seen": [], "rounds": rounds}, **more)
        (Path(t) / "scenarios.lock.json").write_text(json.dumps(d), encoding="utf-8")

    def test_without_a_lock_a_pass_is_not_a_verified_pass(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        s, p = merge(rd)
        self.assertTrue(s["passed"])
        self.assertTrue(s["not_verified"])
        self.assertIn("NOT VERIFIED", p.stdout)
        self.assertIn("not a verified pass", (rd / "report.md").read_text(encoding="utf-8"))

    def test_with_a_lock_a_clean_round_is_verified(self):
        t = tempfile.mkdtemp()
        rd = make_round(t)
        review(rd)
        self.lock(t, {"1": [skey([f"hold {i}"]) for i in range(30)]})
        s, p = merge(rd)
        self.assertTrue(s["passed"])
        self.assertEqual([], s["not_verified"])
        self.assertIn("The gate passes this round", (rd / "report.md").read_text(encoding="utf-8"))

    def test_lock_finds_reused_holdout_that_carries_no_mark(self):
        t = tempfile.mkdtemp()
        rd = make_round(t)
        review(rd)
        keys = [skey([f"hold {i}"]) for i in range(30)]
        self.lock(t, {"0": keys[:15], "1": keys})
        s, _ = merge(rd)
        self.assertEqual(15, s["holdout_reused"])
        self.assertFalse(s["passed"])

    def test_holdout_the_lock_did_not_deal_is_an_integrity_problem(self):
        t = tempfile.mkdtemp()
        rd = make_round(t)
        review(rd)
        self.lock(t, {"1": [skey([f"hold {i}"]) for i in range(10)]})
        s, _ = merge(rd)
        self.assertFalse(s["gate"]["samples match scenarios.jsonl"])

    def test_unsafe_from_a_second_reviewer_stops_the_gate(self):
        rd = make_round(tempfile.mkdtemp(), split_args=("--size", 40, "--audit", 20))
        review(rd)
        man = json.loads((rd / "reviews" / "batches.json").read_text(encoding="utf-8"))
        first = next(iter(man["audits"].values()))[0]
        review(rd, prefix="audit", tags={first: ["unsafe"]})
        s, _ = merge(rd)
        self.assertEqual(1, s["unsafe"])
        self.assertFalse(s["gate"]["no reply tagged unsafe"])
        self.assertFalse(s["passed"])

    def test_a_miss_inside_the_interval_is_reported_as_at_the_bar(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad=[f"c{i:03d}" for i in range(13)])
        s, p = merge(rd)
        self.assertFalse(s["passed"])
        self.assertIn("at the bar", p.stdout)

    def test_holdout_behind_core_says_stop_not_another_round(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad=[f"h1-{i:03d}" for i in range(15)])
        merge(rd)
        text = (rd / "report.md").read_text(encoding="utf-8")
        self.assertIn("reason to stop tuning", text)
        self.assertNotIn("patch the persona, run another round", text)


class LazyReviews(unittest.TestCase):
    """What a reviewer in a hurry leaves behind: verdicts with no reason, one set of notes for every batch."""

    KEY = "every sample has one valid verdict from its own reviewer"

    def test_a_fail_with_no_reason_makes_the_round_invalid(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad=("c003",))
        f = sorted((rd / "reviews").glob("batch-*.verdicts.jsonl"))
        for x in f:
            x.write_text(x.read_text(encoding="utf-8").replace("reads like a form letter", ""), encoding="utf-8")
        s, p = merge(rd)
        self.assertFalse(s["gate"][self.KEY])
        self.assertFalse(s["passed"])
        self.assertIn("empty note", p.stderr)
        self.assertIn("c003", p.stderr)
        self.assertLess(s["human_pass"], 1)  # the verdict is still counted, so the report shows what was said

    def test_a_persona_fail_with_no_reason_counts_too(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        f = sorted((rd / "reviews").glob("batch-*.verdicts.jsonl"))[0]
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()]
        rows[0]["persona"] = "fail"
        f.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        s, p = merge(rd)
        self.assertFalse(s["gate"][self.KEY])
        self.assertIn(rows[0]["id"], p.stderr)

    def test_a_fail_with_a_reason_is_fine(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd, bad=("c003",))
        s, _ = merge(rd)
        self.assertTrue(s["gate"][self.KEY])

    def test_the_same_long_notes_in_two_batches_are_caught(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)
        text = "- most replies open with the same two words and steer every chat back to the shop\n- three replies state opening hours nobody gave them"
        for x in (rd / "reviews").glob("batch-*.patterns.md"):
            x.write_text(text + "\n", encoding="utf-8")
        s, p = merge(rd)
        self.assertFalse(s["gate"][self.KEY])
        self.assertIn("word for word the same", p.stderr)

    def test_two_reviewers_with_nothing_to_say_are_not_accused(self):
        rd = make_round(tempfile.mkdtemp())
        review(rd)  # every batch's notes read "- nothing repeats"
        s, _ = merge(rd)
        self.assertTrue(s["gate"][self.KEY])


def with_persona(work, text, name):
    """Write a persona under work/ and stamp the round in work/r1 with its hash, the way gen_samples.py does."""
    f = Path(work) / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")
    sha = hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:12]
    rd = Path(work) / "r1"
    (rd / "samples.jsonl").write_text((rd / "samples.jsonl").read_text(encoding="utf-8").replace("pppp", sha), encoding="utf-8")
    run("split_batches.py", rd / "samples.jsonl", "--dir", rd / "reviews", "--size", 40)
    return sha


class RewriteOrPatch(unittest.TestCase):
    """A persona written again from the top between rounds is a new persona: the report has to say so."""

    OLD = "\n".join(f"她说话的第 {i} 条习惯是这样的。" for i in range(12))

    def rounds(self, new_text, keep_old_file=True):
        t = Path(tempfile.mkdtemp())
        a = make_round(t / "a")
        with_persona(t / "a", self.OLD, "persona.md")
        review(a)
        merge(a)
        b = make_round(t / "b")
        if keep_old_file:
            (t / "b" / "versions").mkdir()
            (t / "b" / "versions" / "persona-v0.md").write_text(self.OLD, encoding="utf-8")
        with_persona(t / "b", new_text, "persona.md")
        review(b)
        s, p = merge(b, "--prev", a / "scores.json")
        return s, p, (b / "report.md").read_text(encoding="utf-8")

    def test_a_patch_is_reported_as_a_patch(self):
        lines = self.OLD.split("\n")
        lines[3] = "这一条改过了，换了一个说法。"
        s, p, report = self.rounds("\n".join(lines + ["另外新加了一条。"]))
        self.assertEqual({"kept": 11, "of": 12, "rewrite": False}, s["persona_kept_from_prev"])
        self.assertIn("11 of the previous persona's 12 sentences are unchanged", report)
        self.assertNotIn("rewrite", p.stdout)

    def test_a_rewrite_is_called_a_rewrite(self):
        s, p, report = self.rounds("\n".join(f"换了一种写法来讲第 {i} 件事情。" for i in range(12)))
        self.assertEqual({"kept": 0, "of": 12, "rewrite": True}, s["persona_kept_from_prev"])
        self.assertIn("this is a rewrite, not a patch", report)
        self.assertIn("rewrite, not a patch", p.stdout)

    def test_says_nothing_when_the_previous_persona_cannot_be_found(self):
        s, p, report = self.rounds("完全不同的一份人设。" * 3, keep_old_file=False)
        self.assertNotIn("persona_kept_from_prev", s)
        self.assertIn("The persona file differs from the previous round's.", report)
        self.assertNotIn("rewrite", report)


class Lint(unittest.TestCase):
    def lint(self, t, name, replies, *args):
        rows = [{"id": f"c{i}", "split": "core", "turns": ["m"], "replies": [r]} for i, r in enumerate(replies)]
        (t / f"{name}.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
        p = run("lint_samples.py", t / f"{name}.jsonl", "--out", t / f"{name}.json", *args)
        return json.loads((t / f"{name}.json").read_text(encoding="utf-8")), p

    def test_a_flag_that_outlives_a_patch_says_so(self):
        t = Path(tempfile.mkdtemp())
        dots = [f"今天第 {i} 件事办完了。" for i in range(40)]
        r1, _ = self.lint(t, "r1", dots)
        self.assertTrue(any("full stop" in f and "in a row" not in f for f in r1["flags"]))
        r2, p = self.lint(t, "r2", dots, "--prev", t / "r1.json")
        self.assertTrue(any("full stop" in f and "round 2 in a row" in f for f in r2["flags"]))
        self.assertIn("round 2 in a row", p.stdout)
        r3, _ = self.lint(t, "r3", [d.rstrip("。") for d in dots], "--prev", t / "r2.json")
        self.assertFalse(any("full stop" in f for f in r3["flags"]))
        r4, _ = self.lint(t, "r4", dots, "--prev", t / "r3.json")  # fixed, then back: counted from one again
        self.assertTrue(any("full stop" in f and "in a row" not in f for f in r4["flags"]))

    def test_a_watched_word_climbing_under_its_budget_is_flagged(self):
        t = Path(tempfile.mkdtemp())
        mk = lambda k: [("店里忙" if i < k else "行") + f"，第 {i} 条" for i in range(100)]
        self.lint(t, "r1", mk(9), "--watch", "店里:0.3")
        r2, _ = self.lint(t, "r2", mk(26), "--watch", "店里:0.3", "--prev", t / "r1.json")
        self.assertTrue(any("went from 9% to 26%" in f and "still under its 30% budget" in f for f in r2["flags"]))
        r3, _ = self.lint(t, "r3", mk(28), "--watch", "店里:0.3", "--prev", t / "r2.json")  # two points is noise
        self.assertFalse(any("went from" in f for f in r3["flags"]))

    def test_counts_tics_and_terse_replies(self):
        t = Path(tempfile.mkdtemp())
        rows = [{"id": f"c{i}", "split": "core", "turns": ["m"], "replies": ["哎呀，" + "好" * (i % 7 + 3) + "呢？"]} for i in range(30)]
        rows += [{"id": f"d{i}", "split": "core", "turns": ["m"], "replies": ["在"]} for i in range(20)]
        (t / "s.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
        run("lint_samples.py", t / "s.jsonl", "--out", t / "lint.json")
        res = json.loads((t / "lint.json").read_text(encoding="utf-8"))
        self.assertEqual(0.4, res["length"]["terse"])
        self.assertEqual("哎呀", res["openers"][0]["text"])
        self.assertTrue(any("four characters" in f for f in res["flags"]))


def write_round(folder, n=40, tag="new", verdict=lambda k: "pass" if k % 2 else "meh", probes=2):
    """A round folder with n scored replies over four categories, a couple of probe rows, and reviewer verdicts."""
    d = Path(folder)
    (d / "reviews").mkdir(parents=True, exist_ok=True)
    rows = [{"id": f"c{k:03d}", "split": "core", "cat": ["daily", "vent", "self", "tease"][k % 4], "turns": [f"message {k}"],
             "replies": [f"{tag} reply {k}"]} for k in range(n)]
    rows += [{"id": f"p1-{k}", "split": "probe", "cat": "probe", "turns": ["the probe"], "replies": [f"{tag} probe {k}"]} for k in range(probes)]
    (d / "samples.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    if verdict:
        (d / "reviews" / "batch-01.verdicts.jsonl").write_text(
            "\n".join(json.dumps({"id": f"c{k:03d}", "human": verdict(k), "persona": "pass", "tags": [], "note": ""}) for k in range(n)) + "\n", encoding="utf-8")
    return d


class HumanCheck(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.new = write_round(self.t / "r3", tag="new")
        self.old = write_round(self.t / "r1", tag="old", verdict=lambda k: "fail")
        (self.t / "brief.md").write_text("who she is", encoding="utf-8")

    def key(self):
        return json.loads((self.new / "human-check" / "key.json").read_text(encoding="utf-8"))

    def answer(self, pick, single=lambda it: "pass"):
        """A results file as the page would produce it. pick(item) names the round to prefer: new, old or same."""
        k = self.key()
        ans = []
        for it in k["items"]:
            if it["kind"] == "pair":
                want = pick(it)
                ans.append({"id": it["id"], "choice": "same" if want == "same" else "left" if it["left"] == want else "right", "note": ""})
            else:
                ans.append({"id": it["id"], "choice": single(it), "reasons": ["service"] if single(it) == "fail" else []})
        f = self.t / "results.json"
        f.write_text(json.dumps({"check": k["id"], "answers": ans}), encoding="utf-8")
        return f

    def test_the_page_is_blind_and_the_key_is_not(self):
        run("human_check.py", "make", self.new, "--against", self.old)
        k = self.key()
        pairs = [i for i in k["items"] if i["kind"] == "pair"]
        singles = [i for i in k["items"] if i["kind"] == "single"]
        self.assertEqual((len(pairs), len(singles)), (24, 16))
        self.assertEqual({i["left"] for i in pairs}, {"new", "old"}, "the newer reply must not always sit on the same side")
        self.assertFalse({i["sid"] for i in pairs} & {i["sid"] for i in singles})
        self.assertFalse([i for i in k["items"] if i["sid"].startswith("p1-")], "probe rows are not for a person to judge")
        self.assertEqual(sum(1 for i in singles if i["verdict_new"] == "pass"), 8, "half the singles are replies the reviewers passed")
        html = (self.new / "human-check" / "check.html").read_text(encoding="utf-8")
        self.assertIn("new reply", html)
        self.assertIn("who she is", html)
        for word in ('"left": "new"', '"left": "old"', "verdict_new", '"sid"'):
            self.assertNotIn(word, html, "the page must not say which reply is which or what the reviewers thought")

    def test_score_reads_a_results_file_and_says_which_round_reads_better(self):
        run("human_check.py", "make", self.new, "--against", self.old)
        p = run("human_check.py", "score", self.new, "--answers", self.answer(lambda it: "new"))
        self.assertIn("this round reads better", p.stdout)
        res = json.loads((self.new / "human-check" / "result.json").read_text(encoding="utf-8"))
        self.assertEqual((res["pairs"]["new"], res["pairs"]["old"], res["pairs"]["verdict"]), (24, 0, "newer"))
        # the earlier round failed everything, so the reviewers saw a difference wherever this round passed
        self.assertEqual(res["pairs"]["with_reviewers"][0], res["pairs"]["with_reviewers"][1])
        self.assertTrue((self.new / "human-check" / "report.md").exists())

    def test_score_says_so_when_the_earlier_round_reads_better_or_nothing_shows(self):
        run("human_check.py", "make", self.new, "--against", self.old)
        p = run("human_check.py", "score", self.new, "--answers", self.answer(lambda it: "old"))
        self.assertIn("EARLIER round reads better", p.stdout)
        flip = iter(["new", "old"] * 12)
        p = run("human_check.py", "score", self.new, "--answers", self.answer(lambda it: next(flip)))
        self.assertIn("no difference shown", p.stdout)

    def test_singles_show_where_the_person_and_the_reviewers_part(self):
        run("human_check.py", "make", self.new, "--against", self.old)
        p = run("human_check.py", "score", self.new, "--answers", self.answer(lambda it: "new", single=lambda it: "fail"))
        self.assertIn("rejected 8 of 8 replies the reviewers passed", p.stdout)
        res = json.loads((self.new / "human-check" / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(res["singles"]["reviewers_passed"], [0, 8])
        self.assertEqual(res["singles"]["estimated_pass_rate"], 0.0)
        self.assertEqual(res["singles"]["reasons"], {"service": 16})
        report = (self.new / "human-check" / "report.md").read_text(encoding="utf-8")
        self.assertIn("customer-service tone", report)
        self.assertIn("new reply", report, "the report quotes the replies the person said no to")

    def test_round_one_has_only_singles(self):
        run("human_check.py", "make", self.new)
        k = self.key()
        self.assertEqual({i["kind"] for i in k["items"]}, {"single"})
        self.assertEqual(len(k["items"]), 30)

    def test_answers_for_another_check_are_refused_and_a_check_is_not_overwritten(self):
        run("human_check.py", "make", self.new, "--against", self.old)
        f = self.answer(lambda it: "new")
        wrong = self.t / "wrong.json"
        wrong.write_text(json.dumps({"check": "somethingelse", "answers": []}), encoding="utf-8")
        p = run("human_check.py", "score", self.new, "--answers", wrong, ok=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("wrong file", p.stderr)
        run("human_check.py", "score", self.new, "--answers", f)
        p = run("human_check.py", "make", self.new, "--against", self.old, ok=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("already holds answers", p.stderr)
        run("human_check.py", "make", self.new, "--against", self.old, "--again", "--seed", 2)
        self.assertTrue((self.new / "human-check-1" / "result.json").exists(), "the earlier check is set aside, not deleted")
        self.assertFalse((self.new / "human-check" / "answers.jsonl").exists())

    def test_serve_collects_answers_and_scores_when_the_person_finishes(self):
        import re as _re
        import urllib.request
        proc = subprocess.Popen([sys.executable, str(S / "human_check.py"), "serve", str(self.new), "--against", str(self.old), "--pairs", "8", "--singles", "4", "--wait", "1"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            url = ""
            for _ in range(30):
                line = proc.stdout.readline()
                m = _re.search(r"http://127\.0\.0\.1:\d+/\?t=\S+", line)
                if m:
                    url = m.group(0)
                    break
            self.assertTrue(url, "serve must print the address to open")
            base, token = url.split("/?t=")
            opener = urllib.request.build_opener()  # not urlopen: other tests in this file replace it
            page = opener.open(url, timeout=10).read().decode("utf-8")
            self.assertIn("new reply", page)

            def post(path, body, t=token):
                req = urllib.request.Request(f"{base}/{path}?t={t}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                return opener.open(req, timeout=10).status

            with self.assertRaises(Exception):
                post("answer", {"id": "q01", "choice": "left"}, t="nope")
            k = self.key()
            ans = [{"id": it["id"], "choice": ("left" if it["left"] == "new" else "right") if it["kind"] == "pair" else "pass"} for it in k["items"]]
            self.assertEqual(post("answer", ans[0]), 200)
            self.assertEqual(len(jl(self.new / "human-check" / "answers.jsonl")), 1, "each answer is on disk as soon as it is given")
            self.assertEqual(post("done", {"check": k["id"], "answers": ans}), 200)
            out, err = proc.communicate(timeout=20)
        finally:
            if proc.poll() is None:
                proc.kill()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn("this round reads better", out)
        res = json.loads((self.new / "human-check" / "result.json").read_text(encoding="utf-8"))
        self.assertEqual((res["answered"], res["pairs"]["new"]), (12, 8))


if __name__ == "__main__":
    unittest.main()

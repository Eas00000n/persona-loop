#!/usr/bin/env python3
"""Run every scenario through the model that will play the persona, and save the replies.

The samples have to come from the model the persona will actually run on, with the settings it
will run with: the habits this loop hunts are the habits of that model under this prompt.

Two backends:

  openai   any OpenAI-compatible chat endpoint (DeepSeek, OpenAI, OpenRouter, Ollama, vLLM, ...)
           PERSONA_BASE_URL=https://api.deepseek.com  PERSONA_MODEL=deepseek-chat  PERSONA_API_KEY=...
  cmd      any command that reads the message on stdin and prints the reply, for example
           --cmd 'claude -p --model haiku --system-prompt-file {system_file}'
           --cmd 'ollama run qwen3'            (no {system_file}: the persona is put in front of the message)

  python3 gen_samples.py --persona work/persona.md --scenarios work/r1/scenarios.jsonl --out work/r1/samples.jsonl

The run can be interrupted and started again: scenarios already in --out are skipped.
Standard library only.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

THINK_RE = re.compile(r"<think>.*?</think>", re.S)
LOCK = threading.Lock()


def clean(text):
    return THINK_RE.sub("", text or "").strip()


def call_openai(a, system, messages):
    url = a.base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url += "/chat/completions"
    body = {"model": a.model, "messages": [{"role": "system", "content": system}] + messages,
            "temperature": a.temperature, "max_tokens": a.max_tokens}
    body.update(a.extra)
    headers = {"Content-Type": "application/json", "User-Agent": "persona-loop/1.0"}
    if a.key:
        headers["Authorization"] = "Bearer " + a.key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=a.timeout) as r:
        j = json.loads(r.read())
    return clean(j["choices"][0]["message"].get("content"))


def call_cmd(a, system, messages):
    if len(messages) == 1:
        user = messages[0]["content"]
    else:  # a command has no chat history, so earlier turns are written out as text
        user = "\n".join(("对方" if m["role"] == "user" else "你") + "：" + m["content"] for m in messages[:-1])
        user = "[前面的对话 / earlier in this conversation]\n" + user + "\n\n[现在对方说 / now they say]\n" + messages[-1]["content"]
    cmd, tmp = a.cmd, None
    if "{system_file}" in cmd:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
        tmp.write(system)
        tmp.close()
        cmd = cmd.replace("{system_file}", shlex.quote(tmp.name))
    else:
        user = system + "\n\n---\n\n" + user
    try:
        p = subprocess.run(cmd, shell=True, input=user, capture_output=True, text=True, timeout=a.timeout)
        if p.returncode != 0:
            raise RuntimeError(f"command exited {p.returncode}: {(p.stderr.strip() or p.stdout.strip())[:200]}")
        if not p.stdout.strip():
            raise RuntimeError("command printed nothing")
        return clean(p.stdout)
    finally:
        if tmp:
            os.unlink(tmp.name)


def run_one(a, system, sc):
    """Plays the scenario's turns in order; in a multi-turn scenario the model sees its own earlier replies."""
    call = call_openai if a.backend == "openai" else call_cmd
    messages, replies, t0 = [], [], time.time()
    for turn in sc["turns"]:
        messages.append({"role": "user", "content": a.wrap.replace("{message}", turn) if a.wrap else turn})
        last = None
        for attempt in range(a.retries + 1):
            try:
                reply = call(a, system, messages)
                break
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:200]}"
                if e.code in (400, 401, 402, 403, 404):  # will not get better by retrying
                    return dict(sc, replies=replies, error=last)
            except Exception as e:  # timeouts, connection resets, a command that failed
                last = f"{type(e).__name__}: {str(e)[:200]}"
            time.sleep(min(2 ** attempt, 20))
        else:
            return dict(sc, replies=replies, error=last)
        replies.append(reply)
        messages.append({"role": "assistant", "content": reply})
    return dict(sc, replies=replies, ms=int((time.time() - t0) * 1000))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--persona", required=True, help="the persona file; its whole text is the system prompt")
    ap.add_argument("--scenarios", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", choices=["openai", "cmd"], default=None, help="default: cmd if --cmd is given, else openai")
    ap.add_argument("--base-url", default=os.environ.get("PERSONA_BASE_URL", "https://api.openai.com/v1"))
    ap.add_argument("--model", default=os.environ.get("PERSONA_MODEL", ""))
    ap.add_argument("--api-key-env", default="PERSONA_API_KEY", help="NAME of the environment variable holding the key (never pass the key itself)")
    ap.add_argument("--cmd", default=os.environ.get("PERSONA_CMD", ""))
    ap.add_argument("--temperature", type=float, default=1.0, help="use the value the persona runs with in production")
    ap.add_argument("--max-tokens", type=int, default=400)
    ap.add_argument("--extra-body", default="{}", help='JSON merged into the request, e.g. \'{"thinking":{"type":"disabled"}}\'')
    ap.add_argument("--wrap", default="", help="file with a template for the user message; {message} is replaced by the scenario text. "
                                               "Use it to reproduce the wrapper your bot puts around incoming messages")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--limit", type=int, default=0, help="only the first N scenarios (for a smoke test)")
    a = ap.parse_args()

    a.backend = a.backend or ("cmd" if a.cmd else "openai")
    a.extra = json.loads(a.extra_body)
    a.wrap = Path(a.wrap).read_text(encoding="utf-8") if a.wrap else ""
    a.key = os.environ.get(a.api_key_env) or os.environ.get("OPENAI_API_KEY") or ""
    if a.backend == "openai" and not a.model:
        sys.exit("no model: pass --model or set PERSONA_MODEL")
    if a.backend == "cmd" and not a.cmd:
        sys.exit("no command: pass --cmd or set PERSONA_CMD")
    if a.backend == "openai" and not a.key and "localhost" not in a.base_url and "127.0.0.1" not in a.base_url:
        print(f"warning: ${a.api_key_env} is empty; sending requests without a key", file=sys.stderr)

    system = Path(a.persona).read_text(encoding="utf-8").strip()
    scenarios = [json.loads(l) for l in Path(a.scenarios).read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.limit:
        scenarios = scenarios[: a.limit]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        kept = []
        for l in out.read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                if not d.get("error"):  # failed ones are tried again
                    done.add(d["id"])
                    kept.append(l)
        out.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")
    todo = [s for s in scenarios if s["id"] not in done]
    print(f"{len(scenarios)} scenarios, {len(done)} already done, generating {len(todo)} "
          f"({a.backend}: {a.model or a.cmd.split()[0]}, temperature {a.temperature}, {a.concurrency} at a time)")

    ok = fail = 0
    first_error = None
    with out.open("a", encoding="utf-8") as f, ThreadPoolExecutor(max_workers=a.concurrency) as pool:
        futures = [pool.submit(run_one, a, system, s) for s in todo]
        for n, fut in enumerate(as_completed(futures), 1):
            r = fut.result()
            if r.get("error"):
                fail += 1
                first_error = first_error or r["error"]
            else:
                ok += 1
            with LOCK:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                f.flush()
            if n % 20 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)}  ok {ok}  failed {fail}", flush=True)
    print(f"done: {ok} generated, {fail} failed -> {out}")
    if fail:
        print(f"first error: {first_error}\nrun the same command again to retry the failed ones", file=sys.stderr)
        sys.exit(2 if not ok else 0)


if __name__ == "__main__":
    main()

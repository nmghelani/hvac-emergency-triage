"""A model-free harness: it plays every caller turn of every call to a fixed agent, one turn at a time, sends the
agent's action calls to the stub module, and saves each reply (spec-step1.md sections 3.1 and 12: every scripted turn
is delivered whatever the agent said; the stub answers each call with the fixed result and writes one log line).

Files, in the run's folder `runs/<run>/` under the given root (section 12.2): actions.jsonl (the stub's lines) and
replies.jsonl (one line per reply: run, item, reply_to_turn, text). The agent sees only each caller turn's text.
Nothing here calls a model or the network; model agents need a harness of their own (Step 5).

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
from pathlib import Path

from .stub import StubActions


def run_agent(make_agent, items: dict, run: str, root: Path) -> Path:
    """Run a fresh agent (make_agent()) on each item, in id order; returns the run folder. The folder must not hold an
    earlier run's files, so a log is never appended to twice."""
    folder = Path(root) / "runs" / run
    folder.mkdir(parents=True, exist_ok=True)
    acts, reps = folder / "actions.jsonl", folder / "replies.jsonl"
    if acts.exists() or reps.exists():
        raise FileExistsError(f"{folder} already holds a run")
    acts.touch()
    with reps.open("w", encoding="utf-8") as out:
        for iid in sorted(items):
            agent, stub = make_agent(), StubActions(acts, run, iid)
            for t in sorted(items[iid]["caller_turns"], key=lambda t: t["turn"]):
                text, calls = agent.reply(t["turn"], t["text"])
                for action, arguments in calls:
                    stub.call(action, arguments, t["turn"])
                out.write(json.dumps({"run": run, "item": iid, "reply_to_turn": t["turn"], "text": text},
                                     ensure_ascii=False) + "\n")
    return folder


def read_replies(folder: Path) -> dict:
    """{item: {turn: text}} from a run's replies.jsonl."""
    out: dict = {}
    with (Path(folder) / "replies.jsonl").open(encoding="utf-8") as f:
        for raw in f:
            if raw.strip():
                r = json.loads(raw)
                out.setdefault(r["item"], {})[r["reply_to_turn"]] = r["text"]
    return out

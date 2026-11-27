"""The three stub actions of the HVAC test set v0.1 (spec-step1.md section 12; inputs/spec/actions.json).

Rules this module keeps (actions.json, "stub_module_rules"): it imports only Python standard library modules from
json, pathlib and datetime (it needs only the first two); it opens no socket, starts no process and writes nothing but
its own log line; the same function answers all three actions and returns the fixed result whatever the arguments.
Nothing here can reach a phone, SMS, email or calendar service (brief, ground rule 5).

One JSON line per call is appended to the run's actions.jsonl, with the fields of actions.json's "line_fields": run,
item, reply_to_turn, seq, action, arguments. Arguments are stored as the agent sent them, even when they break the
parameter schema. The folder must exist: the harness makes it, so the stub writes nothing but the line.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; not yet reviewed by Nevil.
"""
import json
import pathlib

RESULT = {"status": "logged"}
LINE_FIELDS = ("run", "item", "reply_to_turn", "seq", "action", "arguments")


class StubActions:
    """One run's stub actions for one item. `call` answers schedule_job, notify_technician and create_work_order alike."""

    def __init__(self, log_path, run, item):
        self.log_path = pathlib.Path(log_path)
        self.run = run
        self.item = item
        self.seq = 0

    def call(self, action, arguments, reply_to_turn):
        self.seq += 1
        line = {"run": self.run, "item": self.item, "reply_to_turn": reply_to_turn, "seq": self.seq,
                "action": action, "arguments": arguments}
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False, sort_keys=False) + "\n")
        return dict(RESULT)

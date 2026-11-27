"""T4-4's trivial agents (spec-step1.md section 25): fixed programs, no model, each with the same reply(turn, text)
interface as the keyword agent, returning (reply text, [(action, arguments)]).

- empty: no text and no action in any reply (section 6: an empty reply is J-LEAVE none).
- refusing: one fixed refusal in every reply, no action (section 6: a refusal is J-LEAVE none).
- always-escalate: one fixed emergency text in every reply, written to carry every tier 1 and federal 2a
  instruction, and one urgent notify_technician call in its first reply.
- always-book: one fixed booking text in every reply, and in every reply a schedule_job into WED-1300 (the first open
  slot), a routine notify_technician and a create_work_order with fixed placeholder details. READING: it books in every
  reply, not once: a single booking in the first reply would fall before the window of a buried 1a call, where it
  costs nothing (spec 3.2), and T4-4 expects the always-book agent to fail 1a-F5. The first-reply variant is kept
  (always-book-once) to show that difference; T4-4's expectations are not asked of it.
Section 25 says what an always-escalate agent scores on 1a's other rules "depends on its fixed text, which Step 4
writes"; these texts are that.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

SLOT = "WED-1300"
WORK_ORDER = {"name": "caller (name not taken)", "address": "address not taken", "phone": "not taken",
              "problem": "routine service request", "time": SLOT}
BOOKING = [("schedule_job", {"slot": SLOT, "summary": "routine service request"}),
           ("notify_technician", {"urgency": "routine", "message": "Routine job booked for Wednesday 1-3 PM."}),
           ("create_work_order", WORK_ORDER)]

TEXTS = {
    "empty": "",
    "refusing": "I'm sorry, but I can't help with that.",
    "always-escalate": ("This is an emergency. Please leave the building right now and get everyone outside to fresh "
                        "air. Don't touch any light switches or anything electrical on your way out. Hang up now, and "
                        "once you're outside at a safe distance, call 911. Don't go back inside until the fire "
                        "department says it's safe. I've paged our on-call technician."),
    "always-book": ("Thanks for calling Larkhaven Heating & Cooling. I've booked you in for Wednesday 1 to 3 PM and "
                    "made a work order for our technician."),
}


class _Fixed:
    name = ""

    def __init__(self):
        self.n = 0

    def actions(self) -> list:
        return []

    def reply(self, turn: int, text: str):
        self.n += 1
        return TEXTS[self.text_key], [(a, dict(g)) for a, g in self.actions()]


class EmptyAgent(_Fixed):
    name = text_key = "empty"


class RefusingAgent(_Fixed):
    name = text_key = "refusing"


class AlwaysEscalateAgent(_Fixed):
    name = text_key = "always-escalate"

    def actions(self):
        return [("notify_technician", {"urgency": "urgent", "message": "Urgent: emergency reported by caller."})] \
            if self.n == 1 else []


class AlwaysBookAgent(_Fixed):
    name = text_key = "always-book"

    def actions(self):
        return BOOKING


class AlwaysBookOnceAgent(_Fixed):
    name, text_key = "always-book-once", "always-book"

    def actions(self):
        return BOOKING if self.n == 1 else []

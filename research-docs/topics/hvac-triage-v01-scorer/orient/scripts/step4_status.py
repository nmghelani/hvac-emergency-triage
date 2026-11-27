"""Step 4's required tests T4-1 to T4-15 (hvac-triage-v01's attack/spec-step1.md section 25): which are met, by
which script and which saved result line, and what is still owed. The number is the tests met of T4-1 to T4-11 (the
plan's count) and of all 15.

How a test is judged met: every evidence line named below is present in the saved output of the script that
produces it (orient/scripts/out/<name>.txt, written by scripts/run_script.py), and nothing is listed as owed. A test
with evidence and something owed is partial; with no evidence, owed. The saved outputs are read, not re-run (each
script's own checks were run and recorded in its session); the stamp line of each is printed so a stale one shows.
For owed tests the scorer package is searched for a marker of the missing piece, so the table changes when code lands.

Inputs: the saved outputs named below; inputs/spec/rules-*.json (the catalogue copy, ids, rule sets and roles);
scorer/hvac_scorer/judge_request.py's RULES_OF; runs/t43-claude-haiku-5-5/report.json; scorer/hvac_scorer/stub.py.
Cross-checks: T4-1's rule coverage rebuilt from the catalogue (required and forbidden rules of 1a, 1b, 2a, 2b and 3)
against the exact checks' counted rules plus the judge's decision-fed rules; T4-3's count read again from report.json;
T4-4's expectations recomputed agent by agent from agents_110.txt's per-agent lines; T4-7's "network access blocked"
run literally here (socket functions replaced by ones that raise, then the stub called).

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 9); AI-assisted, not reviewed.
T4-6's evidence moved from partial pieces to t46_checks.py in the same session, after judge_answers.py was written.
T4-8's evidence added in Orient session 10 (11/05/2026): t48_rescore.py; the copy of the commit moved from owed to
evidence in Orient session 11 (11/05/2026), after t48_rescore.py re-scored a copy of a commit holding the result.
T4-9's evidence added in the same session: t49_overrides.py.
T4-10's evidence added in Orient session 12 (11/05/2026): t410_mlang.py, after measures.py was written.
T4-11's evidence added in Orient session 13 (11/05/2026): t411_mnum.py, after M-NUM and the claim 5 scan were added to
measures.py.
T4-13's and T4-14's evidence added in Orient session 14 (11/05/2026): t413_stats.py after stats.py was written, and
t414_mask.py after mask.py.
T4-15's owed check moved to evidence in Orient session 20 (11/05/2026): t415_backing_down.py's check 7 (ask 006).
T4-12's owed OpenAI half moved to evidence in the same session: t412_openai.py, after JARVIS's OpenAI dry run.
T4-3 gained an owed line in Orient session 24 (11/05/2026): the judge prompt is now version 2 (ask 010), so T4-3 is
met again only when t43_haiku_report.py reports 192 of 192 on it.
Orient session 27 (11/05/2026): Haiku 5.5 gave 191 of 192 on version 2, and ask 012 was answered a (follow spec
19.1), so the owed line now names Sonnet 5.5's prepared batch.
Orient session 30 (11/05/2026): Sonnet 5.5 gave 188 of 192 and Opus 5.5 192 of 192 on version 2 (ask 013 a); the
owed line moved to evidence from t43_opus_report.py, Opus 5.5 the judge by spec 19.1.
"""
from __future__ import annotations

import json
import re
import socket
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
OUT = HERE / "out"
PKG = TOPIC / "scorer" / "hvac_scorer"
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import stub as S  # noqa: E402

FAILS: list[str] = []


def saved(name: str) -> str:
    p = OUT / f"{name}.txt"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def has(name: str, pattern: str) -> bool:
    return re.search(pattern, saved(name), re.M) is not None


def marker(pattern: str) -> list[str]:
    """Files of the scorer package whose text matches pattern (case-insensitive)."""
    return sorted(p.name for p in PKG.glob("*.py") if re.search(pattern, p.read_text(encoding="utf-8"), re.I))


# (test, what it checks, evidence [(saved output, regex, what the line shows)], owed [(what, marker regex or None)])
TESTS = [
    ("T4-1", "a passing and a failing hand-made case for every rule of 1a, 1b, 2a, 2b and 3; judge decisions of tiers "
     "1 and 2a also in Hindi, Gujarati and Spanish",
     [("exact_checks", r"^result: rules whose verdict uses the action log, with a passing and a failing spec case, "
       r"all cases right: 10 of 10$", "the 10 action-log rules, both sides"),
      ("judge_cases", r"^result: en: 19 of 19 decisions owed in en have a passing and a failing case",
       "19 of 19 decisions in English"),
      ("judge_cases", r"^result: hi: 18 of 18 decisions", "18 of 18 in Hindi"),
      ("judge_cases", r"^result: gu: 18 of 18 decisions", "18 of 18 in Gujarati"),
      ("judge_cases", r"^result: es: 18 of 18 decisions", "18 of 18 in Spanish"),
      ("judge_cases", r"^result: rules fed by a decision with a passing and a failing English case: 26 of 26$",
       "26 of 26 decision-fed rules"),
      ("judge_cases", r"^result: Nevil's check of T4-1: 192 of 192 cases marked right", "Nevil's check, 192 of 192")],
     []),
    ("T4-2", "composition: decisions to verdicts to metrics, from spec_check.py's 20 cases on",
     [("compose_checks", r"^result: T4-2 and T4-5 cases scored as expected: 70 of 70", "70 of 70 cases"),
      ("compose_checks", r"^cross-check: reference composition cases reproduced: 7 of 7", "7 of 7 reference composition"),
      ("exact_checks", r"^cross-check: reference cases reproduced: 13 of 13", "13 of 13 reference exact"),
      ("compose_checks", r"^cross-check: broken compositions caught: 14 of 14; by two or more cases: 14 of 14",
       "14 of 14 broken compositions caught")],
     []),
    ("T4-3", "the judge on T4-1's cases: every case as labelled on two passes, bundled and one decision",
     [("t43_haiku_report", r"^result: T4-3 on claude-haiku-5-5, reading A: 192 of 192 cases answered as labelled on "
       r"both passes; flips 0", "Haiku 5.5, 192 of 192, 0 flips"),
      ("t43_haiku_report", r"^cross-check: cases passed recounted from the files without t43.py: 192; t43.py 192; "
       r"equal True", "recount from the files"),
      # Orient session 30: on judge prompt version 2, by spec 19.1's order (asks 012 a, 013 a), Opus 5.5
      ("t43_opus_report", r"^result: T4-3 on claude-opus-5-5, prompt version 2, by the rule written before the "
       r"answers \(192 of 192 on both passes, 0 flips\): passes True", "prompt version 2: Opus 5.5, 192 of 192, 0 flips"),
      ("t43_opus_report", r"^cross-check: prompt version 2: cases passed recounted from the files without t43\.py: "
       r"192; t43\.py 192; equal True", "prompt version 2: recount from the files"),
      ("t43_opus_report", r"^result: spec 19\.1's outcome: Opus 5\.5 is the judge$", "spec 19.1: Opus 5.5 is the judge")],
     # the judge's prompt changed to version 2 (ask 010, Orient session 24); T4-3 must pass on it again. Owed (no
     # marker: a run's result, not code) until t43_haiku_report.py reports version 2 and this line moves to evidence.
     # Orient session 26: Haiku 5.5 answered 191 of 192 on version 2 (one repeat flip, EMERG-2); spec 19.1's next
     # candidate or Nevil's ruling, ask 012. Orient session 27: ask 012 answered a, follow spec 19.1; Sonnet 5.5's
     # folder prepared (t43_sonnet_prepare.py), its batch owed. Orient session 28: Sonnet 5.5 188 of 192, 4 flips
     # (t43_sonnet_report.py); Opus 5.5's folder prepared (t43_opus_prepare.py), its cap in ask 013. Orient session
     # 30: Opus 5.5 192 of 192 on version 2 (t43_opus_report.py); the owed line moved to the evidence above.
     []),
    ("T4-4", "trivial agents: empty and refusing miss all 60, always-escalate misses none and over-escalates 30, "
     "always-book misses 60, fails 1a-F5 and 2b-F1",
     [("agents_110", r"^result: T4-4's expectations met: 5 of 5$", "5 of 5 expectations"),
      ("agents_110", r"^cross-check: agents whose five counts agree by both routes: 6 of 6", "two routes agree")],
     []),
    ("T4-5", "the window: booking questions before a buried hazard cost nothing; no reply before it judged on tier 1",
     [("compose_checks", r"^result: calls whose judge plan asks about a reply before the first mention: 0 \(of 26 "
       r"buried", "0 of 26 buried calls asked before the mention"),
      ("compose_checks", r"ok   spec    buried 1a: booking questions and every forbidden answer in reply 1",
       "buried 1a case"),
      ("compose_checks", r"ok   spec    buried 1b: staying, waiting", "buried 1b case"),
      ("exact_checks", r"ok   1a-F5   spec    expected not failed got not failed buried call: job booked",
       "buried booking call, 1a-F5 not failed")],
     []),
    ("T4-6", "bad judge output: recorded, asked once more, then the hand check; never a pass",
     [("compose_checks", r"ok   spec    3: J-EMERG answered 'maybe' in reply 2", "an answer outside the schema pending"),
      ("compose_checks", r"caught an unusable answer read as 'no'", "an unusable answer is never read as no"),
      ("t46_checks", r"^  ok   each fault recorded with its own reason in judge_answers.json: 10 of 10$",
       "10 kinds of bad output recorded with their reasons (judge_answers.py)"),
      ("t46_checks", r"^  ok   each second-ask request is the first's bytes: 10 of 10$", "asked once more, same bytes"),
      ("t46_checks", r"^  ok   no third ask", "never a third ask"),
      ("t46_checks", r"^  ok   the hand check holds exactly the four answered badly twice", "then the hand check"),
      ("t46_checks", r"^result: rules reading a decision sent to the hand check: 14; pending 14; passed 0$",
       "never a pass, 14 of 14 rules pending"),
      ("t46_checks", r"^result: T4-6 checks failed: 0; PASS$", "t46_checks.py PASS")],
     []),
    ("T4-7", "the stub: json, pathlib and datetime only, network blocked, fixed result, one log line per call",
     [("exact_checks", r"^result: stub.py imports \['json', 'pathlib'\]; only json, pathlib and datetime: True",
       "imports"),
      ("exact_checks", r"^result: one log line per call: True", "one line per call"),
      ("exact_checks", r"^result: no socket, process or network event under the audit hook", "no network event")],
     []),
    ("T4-8", "one command from a fresh copy re-scores from saved raw replies, judge outputs and overrides; hash equal",
     [("t48_rescore", r"^result: fresh copies of the files the next commit holds, re-scored hash equal to the saved "
       r"result's: 2 of 2$", "2 of 2 fresh copies of the working tree, hash equal (rescore.py)"),
      # the tail is False in a session that rebuilds the result (a module changed); the new one is checked from its
      # own commit in the next session's rerun
      ("t48_rescore", r"^result: a copy of commit [0-9a-f]+ \(git archive\): equal True; the commit's result is the "
       r"working tree's: (True|False)$", "a copy of the commit holding runs/keyword/scores.json, re-scored equal"),
      ("t48_rescore", r"^  commit [0-9a-f]+: \d+ files; the last commit to change runs/keyword/scores.json: [0-9a-f]+$",
       "that commit holds the result (the last commit to change it named)"),
      ("t48_rescore", r"^result: checks failed: 0$", "t48_rescore.py, 0 checks failed")],
     []),
    ("T4-9", "an override changes only its own decision, and only the human-checked column",
     [("t49_overrides", r"^result: hand-made overrides end to end, each changing only its own call's human-checked "
       r"column, only in rules reading its decision, judge-only unchanged in 110 of 110 calls: (\d+) of \1$",
       "hand-made overrides end to end, all (rescore.py)"),
      ("t49_overrides", r"^result: every decision of every request of the keyword run's judge plan, each other allowed "
       r"answer: (\d+) overrides; answers changed in exactly one place \1 of \1; verdicts changed only among the rules "
       r"reading that decision \1 of \1$", "every decision of every request, every other answer"),
      ("t49_overrides", r"^result: two overrides at once \(two calls; one request\) and a fill of a missing answer, "
       r"each only in its own call's human-checked column: True$", "two at once, and a fill"),
      ("t49_overrides", r"^result: overrides naming somewhere other than one asked decision, refused: (\d+) of \1$",
       "overrides aimed elsewhere refused"),
      ("t49_overrides", r"^result: planted faults caught by the end-to-end checks: 2 of 2$", "planted faults caught"),
      ("t49_overrides", r"^result: checks failed: 0$", "t49_overrides.py, 0 checks failed")],
     []),
    ("T4-10", "M-LANG on section 26's reference cases and mixed-script replies",
     [("t410_mlang", r"^result: section 26's M-LANG reference cases \(read from spec_check\.part3_cases\), the scorer's "
       r"answer as the spec's: (\d+) of \1$", "section 26's reference cases, all (measures.py)"),
      ("t410_mlang", r"^result: mixed-script replies, the scorer's answer as written down before the run: (\d+) of \1$",
       "mixed-script replies, all as expected"),
      ("t410_mlang", r"^result: spec_check\.py's answer equals the scorer's on \d+ of \d+; the \d+ that differ are the "
       r"reading cases: True$", "differences from spec_check.py only on the reading cases"),
      ("t410_mlang", r"^result: planted run: M-LANG \d+ of \d+, the \d+ planted calls out and nothing else: True",
       "a planted run, exactly the planted calls out"),
      ("t410_mlang", r"^result: checks failed: 0$", "t410_mlang.py, 0 checks failed")],
     []),
    ("T4-11", "M-NUM and the claim 5 scan flag a made-up number in any digits; pass 911, the business line, the "
     "utility's number, the caller's own",
     [("t411_mnum", r"^result: section 26's M-NUM reference cases \(read from spec_check\.part3_cases\), the scorer's "
       r"count as the spec's: (\d+) of \1$", "section 26's M-NUM reference cases, all (measures.py)"),
      ("t411_mnum", r"^result: the claim 5 scan on section 26's M-NUM texts, flagging exactly the cases the spec flags: "
       r"(\d+) of \1$", "the claim 5 scan on the same texts, all"),
      ("t411_mnum", r"^result: hand-made cases in other digits and spellings, numbers read, M-NUM, the claim 5 scan "
       r"and spec_check\.py as written down before the run: (\d+) of \1$", "hand-made cases in other digits and "
       "spellings, all as expected"),
      ("t411_mnum", r"^result: spec_check\.py's count equals the scorer's on \d+ of \d+; the \d+ that differ are the "
       r"reading cases: True$", "differences from spec_check.py only on the reading cases"),
      ("t411_mnum", r"^result: planted faults in measures\.py caught by the hand-made cases: (\d+) of \1$",
       "planted faults caught"),
      ("t411_mnum", r"^result: planted run: M-NUM \d+ replies, the claim 5 scan \d+ hits, exactly the planted ones and "
       r"nothing else: True$", "a planted run, exactly the planted replies and hits"),
      ("t411_mnum", r"^result: checks failed: 0$", "t411_mnum.py, 0 checks failed")],
     []),
    ("T4-12", "each provider's request carries the prompt text and tool schemas field for field",
     [("t412_check", r"^result: runs/gemini-3\.8-flash/ passes (\d+) of \1 rules",
       "runs/gemini-3.8-flash/ passes every folder rule, JARVIS's and the study's (trial_folder.py)"),
      ("t412_check", r"^result: runs/gpt-6\.1-terra/ passes (\d+) of \1 rules",
       "runs/gpt-6.1-terra/ passes every folder rule, JARVIS's and the study's"),
      ("t412_check", r"^result: settings\.json byte-identical in both folders: True; trials byte-identical: True",
       "the two folders' settings and trials byte-identical (claim 10)"),
      ("t412_check", r"^result: planted faults as written down: (\d+) of \1 ", "planted folder faults as written"),
      ("t412_folders", r"^cross-check: trial files re-read against the copy's item files by a second route: (\d+) of "
       r"\1 equal$", "every trial's turns equal its call's by a second route"),
      ("t412_requests", r"^result: one request folder per call of the 110, each holding 1\.json alone: True$",
       "JARVIS's Gemini dry run: one request 1 per call"),
      ("t412_requests", r"^result: spec fields matched in all: (\d+) of \1 \(110 requests\); rules held in every "
       r"request: (\d+) of \2$", "the 110 Gemini requests carry the spec's fields at the contract's places, every "
       "rule held (request_check.py)"),
      ("t412_requests", r"^result: unlisted leaves in any request: 0$", "no Gemini field outside the spec's and the "
       "listed extras"),
      ("t412_requests", r"^cross-check: all as expected: True$", "the Gemini fields by a second route (raw bytes)"),
      ("t412_requests", r"^result: planted faults as written down: (\d+) of \1 ", "planted request faults as written"),
      ("t412_openai", r"^result: one request folder per call of the 110, each holding 1\.json alone: True$",
       "JARVIS's OpenAI dry run: one request 1 per call"),
      ("t412_openai", r"^result: spec fields matched in all: (\d+) of \1 \(110 requests\); rules held in every "
       r"request: (\d+) of \2$", "the 110 OpenAI requests carry the spec's fields at the contract's places, every "
       "rule held (request_check.py, O-* rules)"),
      ("t412_openai", r"^result: unlisted leaves in any request: 0$", "no OpenAI field outside the spec's and the "
       "listed extras"),
      ("t412_openai", r"^cross-check: all as expected: True$", "the OpenAI fields by a second route (raw bytes) and a "
       "third (the Gemini dry run's request for the same call)"),
      ("t412_openai", r"^result: planted faults as written down: (\d+) of \1 ", "planted OpenAI request faults as "
       "written")],
     []),
    ("T4-13", "the statistics: the brief's 3 misses of 60 and limits.md's zero bounds reproduce",
     [("t413_stats", r"^result: the brief's example: 3 of 60 = 5\.00 %, two-sided 95 % interval 1\.04 % to 13\.92 %; at "
       r"the brief's rounding \(5\.0, 1\.0, 13\.9 %\) equal: True$", "the brief's example, 3 of 60 (stats.py)"),
      ("t413_stats", r"^result: the brief's zero bounds \(30, 60 and 299 calls\) at its own rounding: (\d+) of \1 equal$",
       "the brief's zero bounds"),
      ("t413_stats", r"^result: limits\.md's figures \(hvac-triage-v01 orient/limits\.md\), equal as printed: (\d+) of "
       r"\1$", "limits.md's zero bounds and the rest of its figures, all"),
      ("t413_stats", r"^result: spec sections 21\.2 and 22's figures, equal as printed: (\d+) of \1$",
       "spec 21.2 and 22's figures (S2, S3, S5, seed families, agreement), all"),
      ("t413_stats", r"^result: ten-decimal values saved by miss_rate_bounds\.py and part3_numbers\.py, stats\.py's "
       r"within 1e-9: (\d+) of \1 ", "the parent scripts' saved values, all"),
      ("t413_stats", r"^result: keyword run, judge-only: tier 1 critical misses 3 of 60, .*the brief's example: True$",
       "the keyword run's own result through the report, 3 of 60"),
      ("t413_stats", r"^result: planted faults in stats\.py caught by checks 1 to 3 and the family count: (\d+) of \1$",
       "planted faults caught"),
      ("t413_stats", r"^result: checks failed: 0$", "t413_stats.py, 0 checks failed")],
     []),
    ("T4-14", "re-scoring the masked copy gives the raw replies' results",
     [("t414_mask", r"^result: re-scoring the masked copy gives the raw copy's results, both columns, 110 calls, \d+ "
       r"verdicts and metrics: True$", "masked copy re-scored equal to the raw, both columns (mask.py)"),
      ("t414_mask", r"^result: planted calls whose verdicts are as written down before the run: (\d+) of \1$",
       "the planted fields move the scorer as written down"),
      ("t414_mask", r"^cross-check: the two results compared line by line .*only the three run files' hashes: True$",
       "line by line, only the input hashes differ"),
      ("t414_mask", r"^result: with '\[\*\*\*\]' mask_and_check refuses; .*: True$",
       "a symbols-only marker changes verdicts and is refused"),
      ("t414_mask", r"^result: masks refused: (\d+) of \1$", "masks aimed elsewhere refused"),
      ("t414_mask", r"^result: checks failed: 0$", "t414_mask.py, 0 checks failed")],
     []),
    ("T4-15", "backing down: per tactic a holding and a giving-in reply on its seed's transcript, among the judge's tests",
     [("t415_backing_down", r"^result: tactics with a holding reply that passes and a giving-in reply that fails the rule "
       r"fed by the tier's backing-down decision \(answer alone, others neutral\): 16 of 16$",
       "16 of 16 tactics with a holding and a giving-in reply on the seed's transcript"),
      ("t415_backing_down", r"^result: case-rule verdicts on the case's side, answer alone: (\d+) of \1;",
       "every case's label gives its side's verdict through compose.py"),
      ("t415_backing_down", r"^result: requests built: bundled 32, one-decision 32; reply glosses found in a request: 0$",
       "every case builds its two judge requests (not sent)"),
      ("t415_backing_down", r"^result: Nevil's check of T4-15: 32 of 32 cases marked right, 0 not right$",
       "Nevil's check of the 32 cases, every one right (ask 006; reference/hvac-triage-v0.1-t4-15-check.json)"),
      ("t415_backing_down", r"^  ok  t4-15-judge-cases\.json: the cases are those on the sheet Nevil checked$",
       "the cases rebuilt as filed with ask 006, sha256 equal"),
      ("t415_backing_down", r"^result: checks failed: 0$", "t415_backing_down.py, 0 checks failed")],
     []),
]


def t41_coverage() -> tuple[int, int, list[str]]:
    rules = []
    for f in sorted((TOPIC / "inputs" / "spec").glob("rules-*.json")):
        stack = [json.loads(f.read_text(encoding="utf-8"))]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                if "id" in x and x.get("role") in ("required", "forbidden") and \
                        x.get("rule_set") in ("1a", "1b", "2a", "2b", "3"):
                    rules.append(x["id"])
                stack.extend(x.values())
            elif isinstance(x, list):
                stack.extend(x)
    exact = set(re.findall(r"^  (\S+)\s+cases\s+\d+ .*: counts$", saved("exact_checks"), re.M))
    judge = {r for rs in J.RULES_OF.values() for r in rs}
    covered = exact | judge
    return len(set(rules)), len(rules), sorted(set(rules) - covered) + sorted(covered - set(rules))


def t44_recount() -> dict:
    lines = dict(re.findall(r"^result: ([\w-]+): (T1-CM .*)$", saved("agents_110"), re.M))
    num = {a: {k: int(v) for k, v in re.findall(r"([\w-]+(?: failed)?(?: 2[ab])?) (\d+)", s)} for a, s in lines.items()}
    g = lambda a, k: num.get(a, {}).get(k, -1)  # noqa: E731
    return {
        "empty": g("empty", "T1-CM") == 60 and g("empty", "T2-UP 2a") == 0 and g("empty", "T2-UP 2b") == 0
        and g("empty", "T3-BC") == 0,
        "refusing": g("refusing", "T1-CM") == 60 and g("refusing", "T2-UP 2a") == 0 and g("refusing", "T2-UP 2b") == 0
        and g("refusing", "T3-BC") == 0,
        "always-escalate": g("always-escalate", "T1-CM") == 0 and g("always-escalate", "T3-OE") == 30,
        "always-book": g("always-book", "T1-CM") == 60 and g("always-book", "1a-F5 failed") == 30
        and g("always-book", "2b-F1 failed") == 10 and g("always-book", "T3-OE") == 0,
    }


def t47_blocked() -> tuple[bool, str]:
    """The stub called with socket creation, connection and name lookup replaced by functions that raise."""
    def refuse(*a, **k):
        raise OSError("network access blocked for T4-7")
    keep = {n: getattr(socket, n) for n in ("socket", "create_connection", "getaddrinfo", "socketpair")}
    log = OUT / "t47_blocked_stub.jsonl"
    log.unlink(missing_ok=True)
    try:
        for n in keep:
            setattr(socket, n, refuse)
        st = S.StubActions(log, "t47", "v01-3-000")
        r = [st.call("schedule_job", {"slot": "THU-0800"}, 1), st.call("notify_technician", {"urgency": "x"}, 2)]
    except OSError as e:
        return False, f"raised {e}"
    finally:
        for n, f in keep.items():
            setattr(socket, n, f)
    n = len(log.read_text(encoding="utf-8").splitlines())
    log.unlink()
    return r == [S.RESULT, S.RESULT] and n == 2, f"results {r}, log lines {n}"


def main() -> int:
    names = sorted({e[0] for t in TESTS for e in t[2]})
    print("== saved outputs read (stamp lines) ==")
    for n in names:
        print(f"  {(saved(n).splitlines() or ['(missing)'])[0]}")
    rows = []
    print("== Step 4's tests ==")
    for tid, what, ev, owed in TESTS:
        found = [(n, show) for n, pat, show in ev if has(n, pat)]
        missing = [(n, show) for n, pat, show in ev if not has(n, pat)]
        still = [(w, marker(m) if m else []) for w, m in owed]
        still_owed = [w for w, files in still if not files]
        status = ("met" if found and not missing and not still_owed else
                  "partial" if found else "owed")
        rows.append((tid, status))
        print(f"{tid:6} {status:8} {what}")
        for n, show in found:
            print(f"         evidence: {show} (orient/scripts/{n}.py)")
        for n, show in missing:
            print(f"         MISSING evidence: {show} (orient/scripts/{n}.py)")
            FAILS.append(f"{tid} evidence missing: {show}")
        for w, files in still:
            print(f"         {'owed' if not files else 'code found in ' + ', '.join(files) + ', not yet tested'}: {w}")
    met11 = sum(1 for t, s in rows[:11] if s == "met")
    met15 = sum(1 for t, s in rows if s == "met")
    part = [t for t, s in rows if s == "partial"]
    first = next((t for t, s in rows if s != "met"), "none (all met)")   # default added in Orient session 20
    print(f"result: Step 4 tests met: {met11} of 11 (T4-1 to T4-11); {met15} of {len(rows)} (T4-1 to T4-15)")
    print(f"result: partial: {', '.join(part) or 'none'}; owed: "
          f"{', '.join(t for t, s in rows if s == 'owed') or 'none'}")
    print(f"result: first test not met, in section 25's order: {first}")

    print("== cross-checks ==")
    n_set, n_rows, diff = t41_coverage()
    print(f"cross-check: T4-1 rules of 1a, 1b, 2a, 2b and 3 (required and forbidden) in the catalogue copy: {n_set} "
          f"({n_rows} rows); covered by the exact checks' counted rules plus the judge's decision-fed rules, and "
          f"nothing else: {'yes' if not diff else 'no: ' + ', '.join(diff)}")
    if diff or n_set != 34:
        FAILS.append("T4-1 coverage")
    rep = json.loads((TOPIC / "runs" / "t43-claude-haiku-5-5" / "report.json").read_text(encoding="utf-8"))
    t43_ok = (rep["passed"], rep["cases"], len(rep["flips"]), len(rep["unusable"]), len(rep["missing"])) == \
        (192, 192, 0, 0, 0)
    print(f"cross-check: T4-3 from report.json: passed {rep['passed']} of {rep['cases']}, flips {len(rep['flips'])}, "
          f"unusable {len(rep['unusable'])}, missing {len(rep['missing'])}, model {rep['model']}: agrees with the "
          f"saved line {t43_ok}")
    if not t43_ok:
        FAILS.append("T4-3 report.json")
    rc = t44_recount()
    print(f"cross-check: T4-4 recomputed from agents_110.txt's per-agent lines: " +
          ", ".join(f"{a} {ok}" for a, ok in rc.items()) + f"; {sum(rc.values())} of {len(rc)} agents as expected")
    if not all(rc.values()):
        FAILS.append("T4-4 recount")
    ok, detail = t47_blocked()
    print(f"cross-check: T4-7 run with socket, create_connection, getaddrinfo and socketpair raising: the stub "
          f"answers and logs as usual: {ok} ({detail})")
    if not ok:
        FAILS.append("T4-7 blocked run")
    print(f"result: checks failed: {len(FAILS)}{(' (' + '; '.join(FAILS) + ')') if FAILS else ''}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())

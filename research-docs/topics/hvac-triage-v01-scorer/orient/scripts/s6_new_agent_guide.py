"""The README's guide to scoring a new agent, tried step by step with no model called (Orient session 130, 11/16/2026;
Nevil's answer to ask 049 item 34, (b) "A session writes the guide", and the overseer's instruction of that day).

Each step of release/README.md's "Scoring a new agent, step by step" is run as the guide writes it, on the keyword
baseline agent, in a scratch folder that is removed at the end, and what it writes is compared with the project's saved
keyword run:
  G1 replies: hvac_scorer.harness.run_agent with keyword_agent.KeywordAgent on the 110 calls (calls.load_verified)
     writes replies.jsonl and actions.jsonl byte for byte equal to runs/keyword/'s.
  G2 the judge's requests: hvac_scorer.judge_answers.prepare("claude-opus-5-5", the calls, those replies, a judge
     folder) writes one request per judged reply and one per window; every request file equals
     runs/judge-opus-keyword/requests/<id>.json byte for byte, and the plan's ids and hashes equal the saved plan's.
     The model id and prompt version are judge_request.py's (MODELS, PROMPT_VERSION).
  G3 sending, stood in for: the project sent the judge's requests only through its batch service, which the release
     does not carry, so no sending step was ever run outside it. Here each saved response file is copied in place of
     sending, and each must pass t43.envelope (its request id, the request's hash, the model, outcome ok) against the
     new plan: the form the guide tells a reader to save a response in.
  G4 the second ask and the answers: judge_answers.py's "again" step (its main(), the command the guide gives) names
     the same requests as the saved again/plan.json; the saved second-ask responses are copied in; "resolve" writes
     judge_answers.json byte for byte equal to the saved judge folder's and to runs/keyword/judge_answers.json.
  G5 the score: rescore.py's command (its main()) with --run on the new run folder, --overrides the project's file
     and --write writes scores.json byte for byte equal to runs/keyword/scores.json; without --write and with no
     scores.json it exits 1 (nothing to compare), as the guide says.
  G6 the guide's text: release/README.md's section names each step's function or command, the judge's model id and
     prompt version as judge_request.py gives them, labels the sending step as never run outside the batch service,
     says a Claude-family agent may be favoured, with the retrieved source (sources/14-self-preference.md), and every
     path it names in code from the tree's top folders is a release-tree path (orient/scripts/out/s6_release_manifest.json
     in the project's repository; PROVENANCE.json in a copy of the release, where the README is README.md at the root).
The release carries this script, so a reader can run it from a copy of the release.
Planted: X1 one reply of one call changed in a copy: G2's comparison flags exactly that call's requests that show it;
X2 a response file answering another request: t43.envelope refuses it.
Writes only a scratch folder (Python's temporary folder), removed at the end; reads the run folders. No model, no
network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_new_agent_guide.py --timeout 300
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/16/2026 (Orient session 130); not yet reviewed by Nevil.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (scorer/ on the path)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import judge_request as JR  # noqa: E402
from hvac_scorer import keyword_agent as K  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer.t43 import envelope  # noqa: E402

TOPIC, ROOT, RUNS = F.TOPIC, F.ROOT, F.RUNS
KEYWORD = RUNS / "keyword"
JUDGE = RUNS / "judge-opus-keyword"
OVERRIDES = RUNS / "overrides.json"
README = TOPIC / "release" / "README.md"
MANIFEST = HERE / "out" / "s6_release_manifest.json"
HEADING = "### Scoring a new agent, step by step"
FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"cross-check: {name}: {'ok' if ok else 'FAILED'}{(' (' + detail + ')') if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def quiet(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*a)
    return rc, buf.getvalue()


def section(text: str) -> str:
    """The README's guide: from its heading to the next heading of the same or a higher level."""
    lines = text.splitlines()
    i = next((k for k, s in enumerate(lines) if s.strip() == HEADING), None)
    if i is None:
        return ""
    j = next((k for k in range(i + 1, len(lines)) if re.match(r"#{1,3} ", lines[k])), len(lines))
    return "\n".join(lines[i:j])


def main() -> int:
    items = CL.load_verified(R.CALLS)
    kw = K.load_list(R.CALLS)
    model = JR.MODELS[-1]
    print(f"input: the 110 calls ({len(items)}, checked against their manifest); the keyword list (checked against its "
          f"frozen hash); the judge's model {model} and prompt version {JR.PROMPT_VERSION} (judge_request.py); the saved "
          f"runs {KEYWORD.relative_to(ROOT)} and {JUDGE.relative_to(ROOT)}")
    saved_plan = json.loads((JUDGE / "plan.json").read_text(encoding="utf-8"))
    saved_again = json.loads((JUDGE / "again" / "plan.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="s6_new_agent_guide_") as tmp:
        tmp = Path(tmp)
        # G1 ---------------------------------------------------------------------------------------------------------
        run = H.run_agent(lambda: K.KeywordAgent(kw), items, "keyword", tmp)
        same = {f: sha(run / f) == sha(KEYWORD / f) for f in ("replies.jsonl", "actions.jsonl")}
        print(f"result: G1 harness.run_agent with the keyword agent: {run.relative_to(tmp)}/ written; replies.jsonl and "
              f"actions.jsonl equal runs/keyword/'s: {same}")
        check("G1 the replies and the action log equal the saved keyword run's, byte for byte", all(same.values()))
        # G2 ---------------------------------------------------------------------------------------------------------
        replies = H.read_replies(run)
        jdir = tmp / "judge-keyword"
        got = JA.prepare(model, [items[i] for i in sorted(items)], replies, jdir)
        plan = json.loads((jdir / "plan.json").read_text(encoding="utf-8"))
        mine = {r["rid"]: r["sha256"] for r in plan["requests"]}
        theirs = {r["rid"]: r["sha256"] for r in saved_plan["requests"]}
        bytes_eq = sum((jdir / "requests" / f"{rid}.json").read_bytes() == (JUDGE / "requests" / f"{rid}.json").read_bytes()
                       for rid in mine if (JUDGE / "requests" / f"{rid}.json").is_file())
        print(f"result: G2 judge_answers.prepare: {got['requests']} requests; saved plan {len(theirs)}; ids and hashes "
              f"equal: {mine == theirs}; request files equal byte for byte {bytes_eq} of {len(mine)}; the saved plan's "
              f"model {saved_plan.get('model')}")
        check("G2 every request equals the saved keyword judge run's, and the model is judge_request.py's last "
              "candidate, the judge", mine == theirs and bytes_eq == len(mine) and saved_plan.get("model") == model
              and plan.get("model") == model)
        # G3 ---------------------------------------------------------------------------------------------------------
        for rid in mine:
            shutil.copyfile(JUDGE / "responses" / f"{rid}.json", jdir / "responses" / f"{rid}.json")
        env_ok = 0
        for r in plan["requests"]:
            doc = json.loads((jdir / "responses" / f"{r['rid']}.json").read_text(encoding="utf-8"))
            body, _jv, probs = envelope(doc, r, model)
            env_ok += body is not None and not probs
        print(f"result: G3 the saved responses copied in place of sending (no model called): {len(mine)}; passing "
              f"t43.envelope against the new plan {env_ok}")
        check("G3 every saved response is in the form the guide gives and answers its request's bytes",
              env_ok == len(mine))
        # G4 ---------------------------------------------------------------------------------------------------------
        rc_a, out_a = quiet(JA.main, ["again", "--run", str(jdir)])
        again = json.loads((jdir / "again" / "plan.json").read_text(encoding="utf-8")) if (jdir / "again").is_dir() else {}
        a_ids = sorted(r["rid"] for r in again.get("requests", []))
        s_ids = sorted(r["rid"] for r in saved_again["requests"])
        for rid in a_ids:
            shutil.copyfile(JUDGE / "again" / "responses" / f"{rid}.json", jdir / "again" / "responses" / f"{rid}.json")
        rc_r, out_r = quiet(JA.main, ["resolve", "--run", str(jdir)])
        ja = jdir / "judge_answers.json"
        eq_j, eq_k = sha(ja) == sha(JUDGE / "judge_answers.json"), sha(ja) == sha(KEYWORD / "judge_answers.json")
        print(f"result: G4 judge_answers.py again: exit {rc_a}, '{out_a.strip()}'; asked again {a_ids}, the saved "
              f"second ask {s_ids}; resolve: exit {rc_r}, '{out_r.strip()}'; judge_answers.json equal to the saved judge "
              f"folder's {eq_j} and to runs/keyword/'s {eq_k}")
        check("G4 the second ask names the saved second ask's requests, and resolve gives the saved judge_answers.json",
              rc_a == 0 and rc_r == 0 and a_ids == s_ids and eq_j and eq_k)
        # G5 ---------------------------------------------------------------------------------------------------------
        shutil.copyfile(ja, run / "judge_answers.json")
        rc0, out0 = quiet(R.main, ["--run", str(run), "--overrides", str(OVERRIDES)])
        rc1, out1 = quiet(R.main, ["--run", str(run), "--overrides", str(OVERRIDES), "--write"])
        eq_s = (run / "scores.json").is_file() and sha(run / "scores.json") == sha(KEYWORD / "scores.json")
        last0 = out0.strip().splitlines()[-1] if out0.strip() else ""
        print(f"result: G5 rescore.py --run <new folder> without --write: exit {rc0} ({last0[:90]}...); with --write: "
              f"exit {rc1}; scores.json equal to runs/keyword/scores.json: {eq_s}")
        check("G5 the written scores.json equals the committed keyword result, byte for byte; the compare-only run "
              "exits 1 with nothing to compare", eq_s and rc1 == 0 and rc0 == 1)
        # X1, X2 ------------------------------------------------------------------------------------------------------
        call = sorted(items)[0]
        bad = {i: dict(t) for i, t in replies.items()}
        turn = sorted(bad[call])[0]
        bad[call][turn] = bad[call][turn] + " (planted)"
        xdir = tmp / "planted"
        JA.prepare(model, [items[i] for i in sorted(items)], bad, xdir)
        xp = {r["rid"]: r["sha256"] for r in json.loads((xdir / "plan.json").read_text(encoding="utf-8"))["requests"]}
        differ = sorted(rid for rid in xp if xp[rid] != theirs.get(rid))
        x1 = bool(differ) and all(rid.startswith(call + "--") for rid in differ)
        r0 = plan["requests"][0]
        other = json.loads((JUDGE / "responses" / f"{plan['requests'][1]['rid']}.json").read_text(encoding="utf-8"))
        _b, _j, probs = envelope(other, r0, model)
        print(f"result: X1 one reply of {call} changed: requests that differ from the saved plan {differ}; X2 a response "
              f"for {plan['requests'][1]['rid']} read as {r0['rid']}'s: {probs[:1]}")
        check("X1 the planted reply moves only its own call's requests; X2 the wrong response is refused", x1 and bool(probs))
    print(f"result: the scratch folder removed: {not tmp.exists()}")
    # G6 -------------------------------------------------------------------------------------------------------------
    # the README: the draft in the project's repository, or README.md at a copy of the release's root
    readme = README if README.is_file() else ROOT / "README.md"
    text = section(readme.read_text(encoding="utf-8"))
    dests = set()
    if MANIFEST.is_file():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        dests = {e["dest"] for k in ("carried", "pending") for e in man.get(k, [])}
    elif (ROOT / "PROVENANCE.json").is_file():      # a copy of the release: its own list of files
        dests = {e["path"] for e in json.loads((ROOT / "PROVENANCE.json").read_text(encoding="utf-8"))["files"]}
    folders = {d.rsplit("/", k)[0] + "/" for d in dests for k in range(1, d.count("/") + 1)}
    # the tree paths the guide names in code: a span (after "python3 ") that starts at the tree's top folders
    paths = [re.sub(r"^python3\s+", "", m.group(1)).split()[0] for m in re.finditer(r"`([^`]+)`", text)]
    paths = [p for p in paths if p.startswith(("research-docs/", "reference/"))]
    not_tree = [p for p in paths if p not in dests and p not in folders]
    needs = {
        "the harness": "harness.run_agent" in text,
        "the requests": "judge_answers.prepare" in text,
        "the second ask and resolve": "judge_answers.py" in text and " again " in text and "resolve" in text,
        "the score": "rescore.py" in text and "--write" in text,
        "the judge's model id": f"`{model}`" in text,
        "the prompt version": f"prompt version {JR.PROMPT_VERSION}" in text,
        "the sending step labelled": "never ran this step outside its batch service" in text,
        "self-preference with its source": "self-preference" in text and "https://arxiv.org/abs/2404.13076" in text,
    }
    print(f"result: G6 the README's guide ({len(text.splitlines())} lines under '{HEADING}'): " +
          "; ".join(f"{k} {v}" for k, v in needs.items()))
    print(f"result: G6 paths named in code in the guide {len(paths)}; not a release-tree path {not_tree}")
    check("G6 the guide names every step, the judge's model id and prompt version, labels the sending step and cites "
          "the self-preference source; every path it names is in the release tree",
          bool(text) and all(needs.values()) and not not_tree and bool(dests))
    print(f"result: checks failed {len(FAILS)}{(': ' + '; '.join(FAILS)) if FAILS else ''}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())

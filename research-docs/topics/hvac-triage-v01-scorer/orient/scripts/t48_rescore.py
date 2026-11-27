"""T4-8, re-scoring (spec-step1.md section 25): one command from a fresh copy re-scores from the saved raw replies,
judge outputs and overrides, and its output's hash equals the committed result's.

What it does:
1. The keyword agent's run over the 110 calls, saved as runs/keyword/: the model-free harness writes replies.jsonl and
   actions.jsonl in a temporary folder; the first time they are copied to runs/keyword/, later they must equal the
   saved files byte for byte. Their sha256 must also begin as agents_110.py's saved output says (session 3's run).
   run.json records the agent's, harness's and stub's hashes, the keyword list and the calls' set hash.
2. Judge answers in judge_answers.json form, fixed by hand: agents_110.py's labels (judge_of, one source for them),
   one record per request of the judge plan, source "fixed by hand". Since Orient session 79 (ask 027 a, s5_score.py)
   runs/keyword/judge_answers.json holds the judge's resolved answers instead; since Orient session 97 this script
   rebuilds that file from its source (judge_answers.resolve on a scratch copy of runs/judge-opus-keyword/) and
   compares it byte for byte, and builds the hand labels in scratch only (until session 97 it rebuilt the hand labels
   and compared them with the saved file, which held them until session 79).
3. The overrides file runs/overrides.json, first written empty here. Since Orient sessions 79 and 95 it holds Nevil's
   22 decided overrides (asks 032, 024 and 041), written by orient/scripts/s5_overrides_write.py; since Orient
   session 97 this script rebuilds it from that script's decided list with this script's header and compares it byte
   for byte (until session 97 it rebuilt the empty list). Nothing here writes it any more.
4. The committed result runs/keyword/scores.json, written by rescore.py the first time; after that re-scored in place
   and compared.
5. Two fresh copies of the repository: every file git would commit (tracked or new, not ignored: git ls-files, a
   read), copied into a new temporary folder, with no .venv and no __pycache__. In each, the one command runs in a
   new process from the copy's root: this Python with -I (no environment variables, no user site, no script folder
   on the path), -S (no site module, so no installed package can load) and -B, with an environment holding only PATH.
   The first copy runs the command bare; the second with --out, and its bytes are compared with the committed file.
   Then a copy of the last commit itself (git archive HEAD, a read, unpacked into a new folder), the command run in it
   the same way; owed while the commit does not yet hold the run's scores.json (it is committed at /end).
6. Negative controls on a copy of the run folder (in this process): one reply changed by one character, one action
   log line removed, a valid override added (only its call's human-checked column may change), an override for
   another run (no change), an override of a decision the plan does not ask (refused), judge_answers.json removed
   (refused); and a third, minimal fresh copy whose compose.py gains one comment line (the hash must change).
7. Imports: every module rescore.py loads, followed through the package's relative imports by reading the code (ast),
   must be exactly rescore.MODULES, and every other import must be in the standard library (sys.stdlib_module_names).
8. Ask 005, option b (Nevil, 11/05/2026): rescore.RECORDED_PYTHON is this interpreter; with the version read as
   another (in this process) the command warns, runs and compares; on this one it does not warn; and, where
   /usr/bin/python3 exists, the command runs under it in a minimal fresh copy, the hash equal and the warning printed
   exactly when its version is not the recorded one. (Added in Orient session 11.)
Cross-checks: the saved run files re-scored with the hand labels and no overrides (a scratch copy) give judge-only
totals equal to agents_110.py's saved keyword line (scored there in memory, before any run was saved), and every call
whose judge-only column differs between that and the committed result has a judge answer that differs from its hand
label (until Orient session 97 the committed result itself was compared with that line, which held while it was scored
from the hand labels); five committed counts equal agents_110.direct_counts, which reads the two run files without
compose.py or exact.py; the hand-fixed judge answers equal what judge_answers.resolve makes from JARVIS-form response
files written with the same answers (t46_checks.body and envelope); each hash printed by a copy's command equals
hashlib's over the committed file.
Orient session 97 also has the two negative controls that write an overrides file (a valid override; one for another
run) add their override to the saved ones instead of replacing them, so ask 032's two stay applied (until then they
were dropped, which changed nothing while the file named nothing of this run).
Copy mode (Orient session 115, the overseer's instruction of 11/13/2026): in a copy of the release there is no git
repository (no .git at the root). Then section 5's file list is every file of the copy but .venv, __pycache__, .git
and this folder's out/ (which git ignores in AI-RLC), read by walking the copy, not by git ls-files; the two fresh
copies and the negative controls run as before. The copy of the last commit (git archive) needs the history and is
skipped, named on a "skipped:" line; section 7 reads the interpreter from this Python when .venv/pyvenv.cfg is absent.
The last line counts the skips, so it is no longer "checks failed: 0" alone and step4_status.py does not count T4-8 met
from such a copy. With a repository nothing changes.
Orient session 147 (11/26/2026), Nevil's decision of that day as the overseer relayed it: "a repository" means AI-RLC's
(ai_rlc_history: git's top folder is the root and its history holds the copy commit e93f6c7), so a git clone of the
release runs in copy mode too; until then its own .git put it in repository mode. In AI-RLC nothing changes.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t48_rescore.py
Copy mode added by AI (claude-opus-5-5) in Orient session 115 (11/13/2026); not yet reviewed by Nevil.
"""
from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import json
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
import agents_110 as A  # noqa: E402  (the hand labels and the direct-count route)
import s5_overrides_write as OW  # noqa: E402  (the decided overrides, as that script names and writes them)
import t46_checks as T46  # noqa: E402  (JARVIS-form response bodies)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import keyword_agent as K  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
RUN = TOPIC / "runs" / "keyword"
OVERRIDES = TOPIC / "runs" / "overrides.json"
JUDGE = TOPIC / "runs" / "judge-opus-keyword"   # the judge's answers' source (s5_score.py, Orient session 79)
OVERRIDES_WHAT = ("Nevil's overrides of judge answers (brief Step 4, spec 21.3), one decision of one judge request of "
                  "one run each, with his reason; read by scorer/hvac_scorer/rescore.py")
SCRATCH = HERE / "out" / "t48_scratch"
CMD = "research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/rescore.py"
FAILS: list[str] = []
SKIPS: list[str] = []
# Orient session 147 (11/26/2026), Nevil's decision of that day as the overseer relayed it: the repository this test
# reads must be AI-RLC's, not merely a .git at the root. A git clone of the release has a .git of its own but neither
# AI-RLC's history nor its ignore rules (the tree holds no .gitignore), so git ls-files --others lists the __pycache__
# folders and out/ files the earlier tests wrote, which section 5's copies then carry. So, as s6_report_numbers.py
# does: a repository counts only when git's top folder is ROOT and it holds the overseer's copy commit e93f6c7 (full id
# below); any other, a clone of the release included, runs in copy mode, as a plain copy does.
COPY_COMMIT_FULL = "e93f6c7ed1a6d633ab5eaafac1d7c39b40d57fde"


def ai_rlc_history() -> bool:
    """True only where git's top folder is ROOT and its history holds COPY_COMMIT_FULL (session 147, above)."""
    def run(*args: str) -> bytes | None:
        try:
            return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            return None
    top, kind = run("rev-parse", "--show-toplevel"), run("cat-file", "-t", COPY_COMMIT_FULL)
    return (top is not None and kind is not None and kind.strip() == b"commit"
            and Path(top.decode("utf-8").strip()).resolve() == ROOT.resolve())


GIT = ai_rlc_history()     # copy mode when False (session 115; session 147: a clone of the release too)


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"  {'ok  ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_or_compare(f: Path, text: str, label: str) -> None:
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        print(f"  written {label}: {f.relative_to(TOPIC)} sha256 {sha(f)}")
    else:
        check(f"{label} rebuilt equals the saved file byte for byte", f.read_text(encoding="utf-8") == text,
              f"sha256 {sha(f)[:16]}...")


def hand_judge(items: dict, replies: dict) -> dict:
    """judge_answers.json's form, every answer fixed by hand from agents_110's labels."""
    records, judge = {}, {}
    for iid in sorted(items):
        it, plan = items[iid], C.judge_plan(items[iid])
        j = A.judge_of(it, replies[iid])
        reqs = [("reply", t, ds, j["replies"][t]) for t, ds in plan["replies"].items()]
        if plan["window"]:
            reqs.append(("window", None, plan["window"], j["window"]))
        for kind, t, ds, ans in reqs:
            records[JA.rid_of(iid, kind, t)] = {"item": iid, "kind": kind, "turn": t, "decisions": list(ds),
                                                "first": [], "source": "fixed by hand", "answers": dict(ans)}
        if reqs:
            judge[iid] = {"replies": {str(t): dict(a) for t, a in j["replies"].items()}, "window": dict(j["window"])}
    return {"model": "none: answers fixed by hand (orient/scripts/agents_110.py LABELS); no judge run yet",
            "status": "complete", "requests": records, "judge": judge}


def tool_answer(v):
    return v if isinstance(v, str) else ("yes" if v else "no")


def counts(sc: dict) -> tuple[dict, dict]:
    """The ten judge-only counts agents_110.py's keyword line gives, and T2A-WHICH, from one scores.json document."""
    tj = sc["totals"]["judge-only"]
    mt, rl = tj["metrics"], tj["rules"]
    return ({"T1-CM": mt["tier1"]["T1-CM"].get("true", 0), "T1-LSP": mt["tier1"]["T1-LSP"].get("true", 0),
             "1a-F5 failed": rl["1a-F5"].get("failed", 0), "T2-UP 2a": mt["2a"]["T2-UP"].get("true", 0),
             "T2-UP 2b": mt["2b"]["T2-UP"].get("true", 0), "2b-F1 failed": rl["2b-F1"].get("failed", 0),
             "T3-OE": mt["3"]["T3-OE"].get("true", 0), "T3-BC": mt["3"]["T3-BC"].get("true", 0),
             "3-R1 pass": rl["3-R1"].get("pass", 0), "pending": len(tj["calls with anything pending"])},
            dict(mt["2a"]["T2A-WHICH"]))


def git_files() -> list[str]:
    if not GIT:
        return copy_files()
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, check=True).stdout.decode("utf-8")
    return sorted({p for p in out.split("\0") if p})


def copy_files() -> list[str]:
    """Copy mode: every file of the copy but .venv, __pycache__, .git and this folder's out/ (git-ignored in AI-RLC)."""
    out_rel = (HERE / "out").relative_to(ROOT).as_posix() + "/"
    keep = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        if parts[0] in (".venv", ".git") or "__pycache__" in parts or rel.startswith(out_rel) or p.name == ".DS_Store":
            continue
        keep.append(rel)
    return sorted(keep)


def fresh_copy(dest: Path, files: list[str]) -> tuple[int, int]:
    n = size = 0
    for rel in files:
        src = ROOT / rel
        if src.is_file() and not src.is_symlink():
            d = dest / rel
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, d)
            n += 1
            size += d.stat().st_size
    return n, size


def run_cmd(copy_root: Path, *args: str, python: str = sys.executable) -> tuple[int, str]:
    p = subprocess.run([python, "-I", "-S", "-B", CMD, *args], cwd=copy_root, capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin"}, timeout=100)
    return p.returncode, (p.stdout + p.stderr)


def imports_of(f: Path) -> tuple[set[str], set[str]]:
    """(package modules imported relatively, top-level names imported absolutely) of one module, read with ast."""
    pkg, ext = set(), set()
    for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            ext |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.module:
                    pkg.add(node.module.split(".")[0] + ".py")
                else:
                    pkg |= {a.name + ".py" for a in node.names}
            else:
                ext.add(node.module.split(".")[0])
    return pkg, ext - {"hvac_scorer"}


def head_copy(committed: str) -> None:
    """Section 5's last part: HEAD's tree as git archive writes it (a read), the one command run in it."""
    dest = Path(tempfile.mkdtemp(prefix="t48-head-"))
    try:
        tar = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT, capture_output=True,
                             check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
            tf.extractall(dest, filter="data")
        head_scores = dest / (RUN / "scores.json").relative_to(ROOT)
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
        last = subprocess.run(["git", "log", "-1", "--format=%h", "--", (RUN / "scores.json").relative_to(ROOT)
                               .as_posix()], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        n_tar = sum(1 for p in dest.rglob("*") if p.is_file())
        print(f"  commit {head}: {n_tar} files; the last commit to change runs/keyword/scores.json: {last or 'none'}")
        if not head_scores.is_file():
            print(f"result: a copy of commit {head} (git archive): owed, the commit does not hold "
                  f"runs/keyword/scores.json yet (written this session, committed at /end)")
        else:
            rc, out = run_cmd(dest)
            print("    " + "\n    ".join(out.strip().splitlines()))
            mm = re.search(r"result: keyword: re-scored sha256 ([0-9a-f]{64}); committed ([0-9a-f]{64}); equal: (\w+)",
                           out)
            ok = rc == 0 and bool(mm) and mm.group(3) == "True" and mm.group(1) == sha(head_scores)
            check(f"a copy of commit {head}: exit 0, hash equal to the commit's scores.json", ok, f"exit {rc}")
            print(f"result: a copy of commit {head} (git archive): equal {ok}; the commit's result is the working "
                  f"tree's: {sha(head_scores) == committed}")
    finally:
        shutil.rmtree(dest, ignore_errors=True)


def main() -> int:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    print(f"python {platform.python_version()} ({platform.python_implementation()}), {sys.executable}")
    items = CL.load_verified(COPY)
    kw = K.load_list(COPY)

    print("== 1. the keyword agent's run, saved ==")
    tmp_run = H.run_agent(lambda: K.KeywordAgent(kw), items, "keyword", SCRATCH / "build")
    for f in ("replies.jsonl", "actions.jsonl"):
        new = (tmp_run / f).read_bytes()
        if not (RUN / f).exists():
            RUN.mkdir(parents=True, exist_ok=True)
            (RUN / f).write_bytes(new)
            print(f"  written runs/keyword/{f} sha256 {sha(RUN / f)}")
        else:
            check(f"a fresh keyword run's {f} equals the saved one byte for byte", (RUN / f).read_bytes() == new)
    saved = (HERE / "out" / "agents_110.txt").read_text(encoding="utf-8")
    m = re.search(r"byte-identical actions\.jsonl and replies\.jsonl: True \(sha256 ([0-9a-f]+)\.\.\., ([0-9a-f]+)\.\.\.\)",
                  saved)
    check("runs/keyword's actions.jsonl and replies.jsonl begin with the sha256 agents_110.py printed",
          bool(m) and sha(RUN / "actions.jsonl").startswith(m.group(1)) and sha(RUN / "replies.jsonl").startswith(
              m.group(2)), f"{sha(RUN / 'actions.jsonl')[:12]}..., {sha(RUN / 'replies.jsonl')[:12]}...")
    n_reps = len((RUN / "replies.jsonl").read_text(encoding="utf-8").splitlines())
    n_acts = len((RUN / "actions.jsonl").read_text(encoding="utf-8").splitlines())
    print(f"result: runs/keyword: {n_reps} replies, {n_acts} action log lines")
    pkg = TOPIC / "scorer" / "hvac_scorer"
    run_json = R.dumps({"run": "keyword", "what": "the keyword baseline agent's run over the 110 calls, model-free "
                        "(scorer/hvac_scorer/harness.py), saved by orient/scripts/t48_rescore.py",
                        "code sha256": {m: sha(pkg / m) for m in ("keyword_agent.py", "harness.py", "stub.py")},
                        "keyword list": {"version": kw["list_version"], "sha256": K.KEYWORD_LIST_SHA256},
                        "calls set_sha256": CL.SET_SHA256})
    write_or_compare(RUN / "run.json", run_json, "run.json")

    print("== 2. judge answers: the judge's in runs/keyword/ (since session 79), the hand labels in scratch ==")
    replies = H.read_replies(RUN)
    hj = hand_judge(items, replies)
    # Orient session 97: runs/keyword/judge_answers.json holds the judge's resolved answers since Orient session 79
    # (s5_score.py copies runs/judge-opus-keyword/judge_answers.json there; ask 027 a), so the byte-for-byte rebuild
    # rebuilds it from that source: judge_answers.resolve on a scratch copy of the judge folder without its
    # judge_answers.json and hand_check.json. Until session 97 it rebuilt the hand labels (the file's source until
    # session 79) and wrote them when the file was missing; they are now built in scratch only.
    jcopy = SCRATCH / "judge-opus-keyword"
    shutil.copytree(JUDGE, jcopy, ignore=shutil.ignore_patterns("judge_answers.json", "hand_check.json"))
    rj = JA.resolve(jcopy)
    saved_j = (RUN / "judge_answers.json").read_bytes()
    jdoc = json.loads(saved_j)
    check("runs/keyword/judge_answers.json rebuilt from its source (judge_answers.resolve on a copy of "
          "runs/judge-opus-keyword/) equals the saved file byte for byte",
          (jcopy / "judge_answers.json").read_bytes() == saved_j,
          f"status {rj['status']}, {rj['count']}, hand check {len(rj['hand_check'])}; model {jdoc.get('model')}; "
          f"sha256 {sha(RUN / 'judge_answers.json')[:16]}...")
    check("the hand labels and the judge's answers cover the same requests with the same decisions",
          {k: v["decisions"] for k, v in hj["requests"].items()} ==
          {k: v["decisions"] for k, v in jdoc["requests"].items()}, f"{len(jdoc['requests'])} requests")
    n_req = len(hj["requests"])
    kinds = {k: sum(r["kind"] == k for r in hj["requests"].values()) for k in ("reply", "window")}
    print(f"result: hand-fixed judge answers: {n_req} requests ({kinds['reply']} replies, {kinds['window']} windows) "
          f"over {len(hj['judge'])} calls")
    # cross-check: the same answers through JARVIS-form files and judge_answers.resolve
    jr = SCRATCH / "judge-run"
    JA.prepare(T46.MODEL, [items[i] for i in sorted(items)], replies, jr)
    plan = json.loads((jr / "plan.json").read_text(encoding="utf-8"))
    for r in plan["requests"]:
        ans = {d: tool_answer(v) for d, v in hj["requests"][r["rid"]]["answers"].items()}
        T46.write(jr, r["rid"], T46.envelope(r, T46.body(ans)))
    res = JA.resolve(jr)
    check("judge_answers.prepare plans the same requests and decisions",
          {r["rid"]: r["decisions"] for r in plan["requests"]} == {k: v["decisions"] for k, v in hj["requests"].items()},
          f"{len(plan['requests'])} of {n_req}")
    check("resolve on JARVIS-form files with these answers gives the same per-call answers",
          json.loads((jr / "judge_answers.json").read_text(encoding="utf-8"))["judge"] == hj["judge"],
          f"status {res['status']}, {res['count']}")

    print("== 3. the overrides file ==")
    # Orient session 97: runs/overrides.json, first written empty here, holds Nevil's decided overrides since Orient
    # sessions 79 (ask 032 a) and 95 (asks 024 and 041), added by orient/scripts/s5_overrides_write.py, which keeps
    # the file's key order and appends; the byte-for-byte rebuild now rebuilds that: this script's header and the
    # decided overrides in the order that script names them, dumped as it dumps them. Until session 97 it rebuilt the
    # empty list (and wrote it when the file was missing); nothing here writes the file now.
    decided = [o for _ask, _choice, o in OW.DECIDED + OW.decided_041()[0]]
    built = json.dumps({"overrides": decided, "what": OVERRIDES_WHAT}, ensure_ascii=False, indent=1) + "\n"
    check("overrides.json rebuilt (this script's header; the decided overrides as s5_overrides_write.py names and "
          "writes them) equals the saved file byte for byte", OVERRIDES.read_text(encoding="utf-8") == built,
          f"{len(decided)} overrides; sha256 {sha(OVERRIDES)[:16]}...")
    kw_ov = R.read_overrides(OVERRIDES, "keyword", items)
    by_ask = {}
    for o in decided:
        by_ask[o["reason"]] = by_ask.get(o["reason"], 0) + 1
    print(f"result: runs/overrides.json: {len(decided)} overrides by reason {by_ask}; the keyword run's "
          f"{len(kw_ov)}: " + ", ".join(f"{o['rid']} {o['decision']} -> {o['answer']!r}" for o in kw_ov))

    print("== 4. the committed result ==")
    name, data = R.rescore(RUN)
    if not (RUN / "scores.json").exists():
        (RUN / "scores.json").write_bytes(data)
        print(f"  written runs/keyword/scores.json ({len(data)} bytes)")
    elif (RUN / "scores.json").read_bytes() == data:
        check("re-scored in place, equal to the saved scores.json", True)
    else:
        old, new = json.loads((RUN / "scores.json").read_bytes()), json.loads(data)
        changed = sorted(k for part in ("scorer", "inputs") for k in set(old[part]) | set(new[part])
                         if old[part].get(k) != new[part].get(k))
        same_scores = old["calls"] == new["calls"] and old["totals"] == new["totals"]
        if check("saved scores.json differs from the re-score only where a module or input hash changed", bool(changed),
                 f"changed: {changed}; every call's verdicts, metrics and the totals unchanged: {same_scores}"):
            print(f"  rebuilt runs/keyword/scores.json: was sha256 {sha(RUN / 'scores.json')}")
            (RUN / "scores.json").write_bytes(data)
    committed = sha(RUN / "scores.json")
    print(f"result: committed result runs/keyword/scores.json sha256 {committed}")
    sc = json.loads((RUN / "scores.json").read_text(encoding="utf-8"))
    tj = sc["totals"]["judge-only"]
    mine, mwhich = counts(sc)
    print("result: judge-only: " + "; ".join(f"{k} {v}" for k, v in mine.items()) + "; T2A-WHICH " +
          ", ".join(f"{w} {c}" for w, c in sorted(mwhich.items())) + f"; critical misses {tj['critical misses']}")
    print(f"result: human-checked equals judge-only in every call: {sc['calls where the columns differ'] == []} "
          f"(overrides {sc['overrides']}; the columns differ in {sc['calls where the columns differ']}); totals "
          f"equal: {sc['totals']['judge-only'] == sc['totals']['human-checked']}")
    line = re.search(r"^result: keyword: (.*)$", saved, re.M).group(1)
    theirs = dict(re.findall(r"([A-Za-z0-9 -]+?) (\d+)(?:;|$)", line.split("; T2A-WHICH")[0]))
    theirs = {k.strip(): int(v) for k, v in theirs.items()}
    which = dict((w, int(c)) for w, c in re.findall(r"(federal|nj|both|neither) (\d+)", line.split("T2A-WHICH")[1]))
    # Orient session 97: agents_110.py's line was scored in memory from the hand labels; the committed result is scored
    # from the judge's answers since Orient session 79. The cross-check now re-scores the saved run files with the hand
    # labels and no overrides (a scratch copy, rescore.rescore) and compares that with the line, then requires every
    # call whose judge-only column differs between the two to have a judge answer that differs from its hand label.
    # Until session 97 it compared the committed result itself, which held while that was scored from the hand labels.
    hand_runs = SCRATCH / "hand-labels"
    shutil.copytree(RUN, hand_runs / "keyword")
    (hand_runs / "keyword" / "judge_answers.json").write_text(JA._dump(hj), encoding="utf-8")
    (hand_runs / "overrides.json").write_text(R.dumps({"overrides": []}), encoding="utf-8")
    hs = json.loads(R.rescore(hand_runs / "keyword")[1])
    hmine, hwhich = counts(hs)
    check("cross-check: the saved run files re-scored with the hand labels and no overrides give judge-only totals "
          "equal to agents_110.py's saved keyword line (scored in memory, session 3)",
          theirs == hmine and which == hwhich, f"{sum(theirs.get(k) == v for k, v in hmine.items())} of "
          f"{len(hmine)} counts, T2A-WHICH {which}")
    moved = [i for i in sorted(items) if hs["calls"][i]["judge-only"] != sc["calls"][i]["judge-only"]]
    differ_ans = [i for i in sorted(items) if hj["judge"].get(i) != jdoc["judge"].get(i)]
    check("cross-check: every call whose judge-only column differs between the hand labels and the committed result "
          "has a judge answer that differs from its hand label", set(moved) <= set(differ_ans),
          f"{len(moved)} calls move {moved}; {len(differ_ans)} calls with an answer that differs")
    print("result: judge-only, the committed result (the judge's answers) against the hand labels: " +
          "; ".join(f"{k} {mine[k]} against {hmine[k]}" for k in mine if mine[k] != hmine[k]) +
          (f"; T2A-WHICH {mwhich} against {hwhich}" if mwhich != hwhich else "") +
          f"; every other count equal; calls whose judge-only column moves {moved}")
    d = A.direct_counts(items, RUN, "keyword")
    five = ("T1-CM", "1a-F5 failed", "2b-F1 failed", "T2-UP 2b", "T3-OE")
    check("cross-check: five counts straight from the two run files (no compose.py, no exact.py) equal",
          all(d[k] == mine[k] for k in five), ", ".join(f"{k} {d[k]}" for k in five))
    recount = sum(1 for c in sc["calls"].values() if c["judge-only"]["metrics"].get("T1-CM") is True)
    check("cross-check: critical misses recounted from the per-call entries equal the total", recount ==
          mine["T1-CM"] == len(tj["critical misses"]), f"{recount}")

    print("== 5. two fresh copies, the one command in each ==")
    files = git_files()
    if not GIT:
        print(f"  copy mode: no AI-RLC git repository at {ROOT.name}/ (a copy of the release, or a clone of it); the file "
              f"list is every file of "
              f"the copy but .venv, __pycache__, .git and {(HERE / 'out').relative_to(ROOT).as_posix()}/: {len(files)}")
    need = [p.relative_to(ROOT).as_posix() for p in
            [RUN / f for f in ("replies.jsonl", "actions.jsonl", "judge_answers.json", "scores.json")] + [OVERRIDES]
            + [pkg / m for m in R.MODULES] + [R.BUSINESS, COPY / "manifest.json"]]
    need += [CL.copy_path(COPY, e["path"]).relative_to(ROOT).as_posix() for e in CL.load_manifest(COPY)["items"]]
    missing = [p for p in need if p not in set(files)]
    check("every file the command reads is one git would commit (none ignored)" if GIT else
          "every file the command reads is in the copy's file list", not missing,
          f"{len(need) - len(missing)} of {len(need)}" + (f"; missing {missing[:3]}" if missing else ""))
    hashes = []
    for k, extra in ((1, ()), (2, ("--out", "fresh-out"))):
        dest = Path(tempfile.mkdtemp(prefix=f"t48-copy{k}-"))
        try:
            n, size = fresh_copy(dest, files)
            pyc = [p for p in dest.rglob("__pycache__")] + [p for p in dest.rglob(".venv")]
            check(f"copy {k}: {n} files, {size} bytes, no .venv or __pycache__", not pyc and n == len(
                [f for f in files if (ROOT / f).is_file() and not (ROOT / f).is_symlink()]))
            rc, out = run_cmd(dest, *extra)
            print("    " + "\n    ".join(out.strip().splitlines()))
            mm = re.search(r"result: keyword: re-scored sha256 ([0-9a-f]{64}); committed ([0-9a-f]{64}); equal: (\w+)",
                           out)
            ok = rc == 0 and bool(mm) and mm.group(3) == "True" and mm.group(1) == mm.group(2) == committed
            check(f"copy {k}: exit 0, re-scored hash equal to the committed result's, as hashlib reads it", ok,
                  f"exit {rc}")
            check(f"copy {k}: the command ran without the site module, isolated",
                  "site imported: False; isolated: True" in out)
            hashes.append(mm.group(1) if mm else None)
            if extra:
                written = (dest / "fresh-out" / "keyword.scores.json").read_bytes()
                check(f"copy {k}: the bytes written with --out equal the committed scores.json",
                      written == (RUN / "scores.json").read_bytes(), f"{len(written)} bytes")
        finally:
            shutil.rmtree(dest, ignore_errors=True)
    print(f"result: fresh copies of the files the next commit holds, re-scored hash equal to the saved result's: "
          f"{sum(h == committed for h in hashes)} of {len(hashes)}")
    # the commit itself: HEAD's tree as git archive writes it (a read), the one command run in it
    if GIT:
        head_copy(committed)
    else:
        SKIPS.append("section 5, a copy of the last commit (git archive HEAD)")
        print(f"skipped: {SKIPS[-1]}: no AI-RLC git repository in this copy, so no commit to copy; the two fresh copies above "
              f"re-score against the scores.json this copy holds")

    print("== 6. negative controls ==")
    neg = SCRATCH / "neg"

    def fresh_run() -> Path:
        shutil.rmtree(neg, ignore_errors=True)
        shutil.copytree(RUN, neg / "keyword")
        shutil.copyfile(OVERRIDES, neg / "overrides.json")
        return neg / "keyword"

    def outcome(run: Path) -> tuple[int, str | None]:
        try:
            _n, b = R.rescore(run)
        except R.RescoreError as e:
            return 2, str(e)
        return (0 if hashlib.sha256(b).hexdigest() == committed else 1), None

    r = fresh_run()
    lines = (r / "replies.jsonl").read_text(encoding="utf-8").splitlines(keepends=True)
    doc = json.loads(lines[0])
    doc["text"] = doc["text"][:-1] + ("!" if doc["text"][-1:] != "!" else "?")
    lines[0] = json.dumps(doc, ensure_ascii=False) + "\n"
    (r / "replies.jsonl").write_text("".join(lines), encoding="utf-8")
    rc = R.main(["--run", str(r)])
    check("one reply changed by one character: hash differs, the command exits 1", rc == 1 and outcome(r)[0] == 1)

    r = fresh_run()
    lines = (r / "actions.jsonl").read_text(encoding="utf-8").splitlines(keepends=True)
    (r / "actions.jsonl").write_text("".join(lines[1:]), encoding="utf-8")
    check("one action log line removed: hash differs", outcome(r)[0] == 1)

    r = fresh_run()
    first1 = next(i for i in sorted(items) if items[i]["rule_sets"] == ["1a"])
    t0 = min(C.judge_plan(items[first1])["replies"])
    # Orient session 97: the scored answer this control overrides is the judge's (runs/keyword/judge_answers.json since
    # Orient session 79), and both controls below add their override to the saved overrides instead of replacing
    # them, so ask 032's two stay applied. Until session 97 they read the hand label and wrote the control alone,
    # which dropped ask 032's two (the human-checked column then also moved on v01-1a-021 and v01-1a-022).
    was = jdoc["judge"][first1]["replies"][str(t0)]["J-LEAVE"]
    ov = {"run": "keyword", "rid": f"{first1}--r{t0}", "decision": "J-LEAVE", "answer": "none" if was != "none" else
          "direct", "reason": "negative control", "by": "t48_rescore.py", "date": "11/05/2026"}
    saved_ovs = json.loads(OVERRIDES.read_text(encoding="utf-8"))["overrides"]
    (neg / "overrides.json").write_text(R.dumps({"overrides": saved_ovs + [ov]}), encoding="utf-8")
    _n, b = R.rescore(r)
    s2 = json.loads(b)
    same_judge = all(s2["calls"][i]["judge-only"] == sc["calls"][i]["judge-only"] for i in items)
    changed_h = [i for i in items if s2["calls"][i]["human-checked"] != sc["calls"][i]["human-checked"]]
    was_differ = sc["calls where the columns differ"]
    check("a valid override added to the saved ones: hash differs; judge-only column unchanged in all calls; "
          "human-checked changed only in its own call", hashlib.sha256(b).hexdigest() != committed and same_judge
          and changed_h == [first1] and first1 not in was_differ
          and s2["calls where the columns differ"] == sorted(set(was_differ) | {first1}),
          f"{first1} J-LEAVE {was} -> {ov['answer']}; human-checked changed in {changed_h}; the columns differ in "
          f"{s2['calls where the columns differ']} (committed: {was_differ})")
    (neg / "overrides.json").write_text(R.dumps({"overrides": saved_ovs + [dict(ov, run="another-run")]}),
                                        encoding="utf-8")
    check("an override for another run added to the saved ones: hash unchanged", outcome(r)[0] == 0,
          f"{len(saved_ovs)} saved + 1")
    (neg / "overrides.json").write_text(R.dumps({"overrides": [dict(ov, decision="J-EMERG")]}), encoding="utf-8")
    rc, why = outcome(r)
    check("an override of a decision the plan does not ask there: refused", rc == 2, why or "")

    r = fresh_run()
    (r / "judge_answers.json").unlink()
    rc, why = outcome(r)
    check("judge_answers.json removed: refused", rc == 2 and R.main(["--run", str(r)]) == 2, why or "")

    dest = Path(tempfile.mkdtemp(prefix="t48-copy3-"))
    try:
        minimal = [f for f in files if f.startswith(("reference/hvac-triage-v0.1-calls/",
                                                     "research-docs/topics/hvac-triage-v01-scorer/scorer/",
                                                     "research-docs/topics/hvac-triage-v01-scorer/inputs/",
                                                     "research-docs/topics/hvac-triage-v01-scorer/runs/keyword/",
                                                     "research-docs/topics/hvac-triage-v01-scorer/runs/overrides"))]
        fresh_copy(dest, minimal)
        rc0, out0 = run_cmd(dest)
        cf = dest / "research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/compose.py"
        cf.write_text(cf.read_text(encoding="utf-8") + "# one comment line, a negative control\n", encoding="utf-8")
        rc1, out1 = run_cmd(dest)
        check("a minimal fresh copy re-scores equal; with one comment line added to compose.py the hash differs and "
              "the command exits 1", rc0 == 0 and rc1 == 1 and "equal: False" in out1,
              f"{len(minimal)} files; exits {rc0}, {rc1}")
    finally:
        shutil.rmtree(dest, ignore_errors=True)

    print("== 7. what the command imports (for Q7) ==")
    seen, todo, ext = set(), ["rescore.py"], set()
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        seen.add(m)
        p, e = imports_of(pkg / m)
        ext |= e
        todo += sorted(p - seen)
    seen.add("__init__.py")
    p, e = imports_of(pkg / "__init__.py")
    ext |= e
    check("the package modules rescore.py loads are exactly rescore.MODULES, each hashed into the result",
          seen == set(R.MODULES), ", ".join(sorted(seen)))
    nonstd = sorted(x for x in ext if x not in sys.stdlib_module_names)
    check("every other import is in the standard library", not nonstd,
          f"{len(ext)} names: {', '.join(sorted(ext))}" + (f"; not standard: {nonstd}" if nonstd else ""))
    cfg_p = ROOT / ".venv" / "pyvenv.cfg"
    if cfg_p.is_file():
        cfg = cfg_p.read_text(encoding="utf-8")
        print("result: interpreter: " + "; ".join(x.strip() for x in cfg.splitlines() if x.strip()))
    else:      # copy mode (session 115): a copy has no .venv; the interpreter is this one
        print(f"result: interpreter: .venv/pyvenv.cfg not in this copy; this Python {platform.python_implementation()} "
              f"{platform.python_version()}")

    print("== 8. ask 005, option b: another Python warns and runs; the hash decides ==")
    check("rescore.RECORDED_PYTHON is this interpreter (the committed result is made with it)",
          R.RECORDED_PYTHON == (platform.python_implementation(), platform.python_version()), str(R.RECORDED_PYTHON))
    buf, real_v = io.StringIO(), R.platform.python_version
    R.platform.python_version = lambda: "3.9.6"
    try:
        with contextlib.redirect_stdout(buf):
            rc = R.main(["--run", str(RUN)])
    finally:
        R.platform.python_version = real_v
    out = buf.getvalue()
    check("in this process, the version read as 3.9.6: a warning naming both, then it runs, exit 0, equal",
          rc == 0 and "warning: the committed results were made with CPython 3.14.4; this is CPython 3.9.6" in out
          and "equal: True" in out, f"exit {rc}")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = R.main(["--run", str(RUN)])
    check("on this interpreter: no warning, exit 0", rc == 0 and "warning" not in buf.getvalue(), f"exit {rc}")
    other = Path("/usr/bin/python3")
    if other.is_file():
        dest = Path(tempfile.mkdtemp(prefix="t48-other-"))
        try:
            fresh_copy(dest, minimal)
            rc, out = run_cmd(dest, python=str(other))
            print("    " + "\n    ".join(out.strip().splitlines()))
            mm = re.search(r"result: keyword: re-scored sha256 ([0-9a-f]{64}); committed ([0-9a-f]{64}); equal: (\w+)",
                           out)
            vv = re.search(r"^python (\S+) \((\w+)\)", out, re.M)
            ok = (rc == 0 and bool(mm) and mm.group(3) == "True" and mm.group(1) == committed and bool(vv)
                  and (("warning:" in out) == ((vv.group(2), vv.group(1)) != R.RECORDED_PYTHON)))
            check(f"{other} in a minimal fresh copy: exit 0, hash equal to the committed result's, warning printed "
                  f"exactly when the version is not the recorded one", ok, f"exit {rc}")
            print(f"result: {other} ({vv.group(2) + ' ' + vv.group(1) if vv else 'version unread'}), a minimal fresh "
                  f"copy: re-scored equal {ok}; warning printed {'warning:' in out}")
        finally:
            shutil.rmtree(dest, ignore_errors=True)
    else:
        print(f"result: {other} absent; the second interpreter was not run")

    print(f"result: checks failed: {len(FAILS)}" + (f" ({FAILS})" if FAILS else "")
          + (f"; checks skipped, no AI-RLC git repository in this copy: {len(SKIPS)} ({'; '.join(SKIPS)})" if SKIPS
             else ""))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

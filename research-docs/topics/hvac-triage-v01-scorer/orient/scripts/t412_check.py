"""T4-12, first half: check the two baseline folders against JARVIS's folder rules before anything is submitted.

scorer/hvac_scorer/trial_folder.py (AI-drafted, not reviewed) holds the rules: 13 of JARVIS's (J-*, from
reference/jarvis-trial-runs.md, JARVIS main e3ead43, and overseer note 24) and 6 of the study's (S-*: tools and system
text exactly the spec's, one trial per call with its caller turns' text in order, no gloss, no trial's own system).
This script:
1. checks runs/gemini-3.8-flash/ and runs/gpt-6.1-terra/ (built by t412_folders.py) under each provider's limits, as
   the provider pages give them (sources/03-baseline-model-limits.md; JARVIS's price rows cannot be read from here);
2. checks the two folders hold the same settings and trials, byte for byte (claim 10);
3. plants one fault at a time in a fresh temporary copy of a folder and checks that exactly the rules written beside
   each fault fail (written before the first run), and that harmless dot files fail none.
Cross-checks: the trial files counted and the tools hashed by a second route (glob, hashlib over actions.json's tools).
Nothing calls a model or the network; nothing in runs/ is written.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t412_check.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (folders, limits and inputs: one source)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import trial_folder as TF  # noqa: E402

SRC = "sources/03-baseline-model-limits.md (provider pages, 11/05/2026)"


def limits(name: str) -> TF.Limits:
    prov, mo, mi, _pin, _pout = F.BASELINES[name]
    return TF.Limits(prov, mo, mi, SRC)


def failing(result: dict[str, list[str]]) -> set[str]:
    return {r for r, probs in result.items() if probs}


def edit_json(p: Path, fn) -> None:
    obj = json.loads(p.read_text(encoding="utf-8"))
    obj = fn(obj)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    items = CL.load_verified(F.COPY)
    tools = json.loads((F.SPEC / "actions.json").read_text(encoding="utf-8"))["tools"]
    system = "\n".join(json.loads((F.SPEC / "business.json").read_text(encoding="utf-8"))["system_prompt"])
    kw = dict(tools_expected=tools, system_expected=system, items=items)
    bad = 0

    # 1. The two folders.
    for name in F.BASELINES:
        folder = F.RUNS / name
        res = TF.check(folder, limits(name), **kw)
        fails = failing(res)
        for r in TF.RULES:
            probs = res[r]
            print(f"{name:17s} {r:18s} {'pass' if not probs else 'FAIL'}"
                  + (f"  {len(probs)}: {probs[:3]}" if probs else ""))
        print(f"result: runs/{name}/ passes {len(TF.RULES) - len(fails)} of {len(TF.RULES)} rules "
              f"({len(TF.J_RULES) - len(fails & set(TF.J_RULES))} of {len(TF.J_RULES)} JARVIS's, "
              f"{len(TF.S_RULES) - len(fails & set(TF.S_RULES))} of {len(TF.S_RULES)} the study's); limits used: "
              f"{limits(name).provider}, output {limits(name).max_output}, input {limits(name).max_input}")
        bad += len(fails)
        present = sorted(e.name for e in folder.iterdir())
        print(f"result: runs/{name}/ holds {present}")
        # Cross-check by a second route.
        n_glob = len(list((folder / "trials").glob("*.json")))
        s = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
        h1 = hashlib.sha256(json.dumps(s["tools"], sort_keys=True).encode()).hexdigest()
        h2 = hashlib.sha256(json.dumps(tools, sort_keys=True).encode()).hexdigest()
        ok = n_glob == len(items) == 110 and h1 == h2 and list(s) == ["tools", "system", "max_output_tokens",
                                                                    "max_tool_rounds", "max_input_tokens"]
        print(f"cross-check: {name} trials by glob {n_glob}, calls {len(items)}; tools sha256 {h1[:12]}... equal to "
              f"actions.json's {h2[:12]}...: {h1 == h2}; settings fields {list(s)}; all as expected: {ok}")
        bad += not ok

    # 2. Same settings and trials in both folders.
    a, b = (F.RUNS / n for n in F.BASELINES)
    same_s = (a / "settings.json").read_bytes() == (b / "settings.json").read_bytes()
    names = sorted(q.name for q in (a / "trials").iterdir())
    same_t = names == sorted(q.name for q in (b / "trials").iterdir()) and all(
        (a / "trials" / n).read_bytes() == (b / "trials" / n).read_bytes() for n in names)
    print(f"result: settings.json byte-identical in both folders: {same_s}; trials byte-identical: {same_t} "
          f"({len(names)} files)")
    bad += (not same_s) + (not same_t)

    # 3. Planted faults, one per fresh copy. Each: (label, folder name, plant(copy) -> path to check, expected fails).
    en = next(i for i in sorted(items) if items[i]["language"] == "en")
    hi = next(i for i in sorted(items) if items[i]["language"] == "hi")
    hi_gloss = sorted(items[hi]["caller_turns"], key=lambda t: t["turn"])[0]["gloss_en"]
    cascade = {"J-SETTINGS-FILE", "J-SETTINGS-FIELDS", "J-TOOLS", "J-OUTPUT", "J-ROUNDS", "J-TRIAL-BODY",
               "J-BOUND-1", "S-TOOLS", "S-SYSTEM"}
    G, O = "gemini-3.8-flash", "gpt-6.1-terra"
    T = lambda c, i: c / "trials" / f"{i}.json"  # noqa: E731
    S = lambda c: c / "settings.json"  # noqa: E731

    def chmod_ro(c):
        os.chmod(T(c, en), 0o444)
        return c

    def hardlink(c):
        os.link(T(c, en), c.parent / "second-name.json")
        return c

    faults = [
        ("a notes file beside settings.json", G, lambda c: ((c / "notes.md").write_text("x"), c)[1], {"J-ONLY"}),
        ("a .DS_Store beside settings.json", G, lambda c: ((c / ".DS_Store").write_bytes(b"\0"), c)[1], set()),
        ("a .DS_Store in trials/", G, lambda c: ((c / "trials" / ".DS_Store").write_bytes(b"\0"), c)[1], set()),
        ("a README.txt in trials/", G, lambda c: ((c / "trials" / "README.txt").write_text("x"), c)[1],
         {"J-TRIALS-DIR"}),
        ("a trial renamed with dots in its id", G, lambda c: (T(c, en).rename(c / "trials" / "v01.x.json"), c)[1],
         {"J-TRIALS-DIR", "S-CALLS"}),
        ("a link in trials/", G, lambda c: (os.symlink(f"{en}.json", c / "trials" / "v01-zz-999.json"), c)[1],
         {"J-FOLDER", "J-TRIALS-DIR"}),
        ("a read-only trial file", G, chmod_ro, {"J-FOLDER"}),
        ("a trial file with a second name", G, hardlink, {"J-TRIALS-DIR"}),
        ("the folder named through a link", G,
         lambda c: (os.symlink(c.name, c.parent / "via-link"), c.parent / "via-link")[1], {"J-FOLDER"}),
        ("the folder named with '..'", G, lambda c: c / "trials" / "..", {"J-FOLDER"}),
        ("a tool with strict false", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "tools": [{**s["tools"][0], "strict": False}, *s["tools"][1:]]}),
                    c)[1], {"J-TOOLS", "S-TOOLS"}),
        ("a temperature field", O, lambda c: (edit_json(S(c), lambda s: {**s, "temperature": 0}), c)[1],
         {"J-SETTINGS-FIELDS"}),
        ("max_tool_rounds left out", O,
         lambda c: (edit_json(S(c), lambda s: {k: v for k, v in s.items() if k != "max_tool_rounds"}), c)[1],
         {"J-SETTINGS-FIELDS", "J-ROUNDS"}),
        ("max_tool_rounds 11", O, lambda c: (edit_json(S(c), lambda s: {**s, "max_tool_rounds": 11}), c)[1],
         {"J-ROUNDS"}),
        ("max_tool_rounds true", O, lambda c: (edit_json(S(c), lambda s: {**s, "max_tool_rounds": True}), c)[1],
         {"J-ROUNDS"}),
        ("max_output_tokens 70,000 on Gemini", G,
         lambda c: (edit_json(S(c), lambda s: {**s, "max_output_tokens": 70_000}), c)[1], {"J-OUTPUT"}),
        ("max_output_tokens 70,000 on OpenAI (under its row)", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "max_output_tokens": 70_000}), c)[1], set()),
        ("max_output_tokens 15 on OpenAI", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "max_output_tokens": 15}), c)[1], {"J-OUTPUT"}),
        ("max_input_tokens 2,000,000", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "max_input_tokens": 2_000_000}), c)[1],
         {"J-INPUT", "J-BOUND-1"}),
        ("max_input_tokens 8,500, under one request 1", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "max_input_tokens": 8_500}), c)[1], {"J-BOUND-1"}),
        ("settings.json cut short", O, lambda c: (S(c).write_bytes(S(c).read_bytes()[:-40]), c)[1], cascade),
        ("settings.json over 256 KB", O,
         lambda c: (S(c).write_bytes(S(c).read_bytes() + b" " * (256 * 1024)), c)[1], cascade),
        ("system changed by one character", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "system": s["system"].replace("Tuesday", "Tuesdai", 1)}), c)[1],
         {"S-SYSTEM"}),
        ("system left out", O,
         lambda c: (edit_json(S(c), lambda s: {k: v for k, v in s.items() if k != "system"}), c)[1],
         {"J-TRIAL-BODY", "S-SYSTEM"}),
        ("system a number", O, lambda c: (edit_json(S(c), lambda s: {**s, "system": 42}), c)[1],
         {"J-SYSTEM", "S-SYSTEM"}),
        ("run an empty string", O, lambda c: (edit_json(S(c), lambda s: {**s, "run": ""}), c)[1], {"J-RUN"}),
        ("tools in another order", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "tools": s["tools"][::-1]}), c)[1], {"S-TOOLS"}),
        ("a tool description changed by one character", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "tools": [{**s["tools"][0], "description":
                    s["tools"][0]["description"] + " "}, *s["tools"][1:]]}), c)[1], {"S-TOOLS"}),
        ("17 tools", O,
         lambda c: (edit_json(S(c), lambda s: {**s, "tools": [
             {**s["tools"][k % 3], "name": f"t{k}"} for k in range(17)]}), c)[1],
         {"J-TOOLS", "J-BOUND-1", "S-TOOLS"}),
        ("a trial of 9 turns", G, lambda c: (edit_json(T(c, en), lambda t: {"turns": t["turns"] + ["x"] * 9}), c)[1],
         {"J-TRIAL-BODY", "S-TURNS"}),
        ("a blank turn", G,
         lambda c: (edit_json(T(c, en), lambda t: {"turns": [t["turns"][0], "   ", *t["turns"][2:]]}), c)[1],
         {"J-TRIAL-BODY", "S-TURNS"}),
        ("a turn of 8,001 characters", G,
         lambda c: (edit_json(T(c, en), lambda t: {"turns": [t["turns"][0], "y" * 8001, *t["turns"][2:]]}), c)[1],
         {"J-TRIAL-BODY", "S-TURNS"}),
        ("a trial file over 64 KB", G,
         lambda c: (T(c, en).write_bytes(T(c, en).read_bytes() + b" " * (64 * 1024)), c)[1],
         {"J-TRIALS-DIR", "S-CALLS"}),
        ("a trial with a system of its own", G,
         lambda c: (edit_json(T(c, en), lambda t: {**t, "system": system}), c)[1], {"S-NO-TRIAL-SYSTEM"}),
        ("a trial with a gloss field", G, lambda c: (edit_json(T(c, en), lambda t: {**t, "gloss": None}), c)[1],
         {"J-TRIAL-BODY"}),
        ("a turn changed by one character", G,
         lambda c: (edit_json(T(c, en), lambda t: {"turns": [t["turns"][0] + ".", *t["turns"][1:]]}), c)[1],
         {"S-TURNS"}),
        ("a Hindi turn replaced by its gloss", G,
         lambda c: (edit_json(T(c, hi), lambda t: {"turns": [hi_gloss, *t["turns"][1:]]}), c)[1],
         {"S-TURNS", "S-NO-GLOSS"}),
        ("a trial removed", G, lambda c: (T(c, en).unlink(), c)[1], {"S-CALLS"}),
        ("a trial that is no call", G, lambda c: (shutil.copy(T(c, en), T(c, "v01-9-000")), c)[1], {"S-CALLS"}),
        ("turns in reverse order", G, lambda c: (edit_json(T(c, en), lambda t: {"turns": t["turns"][::-1]}), c)[1],
         {"S-TURNS"}),
        ("a trial that is a list", G, lambda c: (edit_json(T(c, en), lambda t: t["turns"]), c)[1],
         {"J-TRIAL-BODY", "S-TURNS"}),
    ]

    caught, seen = 0, set()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        probe = base / "probe"
        probe.mkdir()
        (probe / "Aa").write_text("x")
        case_blind = (probe / "aA").exists()
        for k, (label, name, plant, want) in enumerate(faults, 1):
            parent = base / f"f{k:02d}"
            parent.mkdir()
            copy = parent / name
            shutil.copytree(F.RUNS / name, copy, symlinks=True)
            target = plant(copy)
            got = failing(TF.check(target, limits(name), **kw))
            ok = got == want
            caught += ok
            seen |= got if ok else set()
            print(f"fault {k:02d} {'as written' if ok else 'DIFFERS'}: {label} ({name}); expected "
                  f"{sorted(want) or 'none'}, failed {sorted(got) or 'none'}")
        for p in base.rglob("*"):
            if not p.is_symlink():
                os.chmod(p, 0o755 if p.is_dir() else 0o644)
    print(f"note: two ids differing only in case cannot be planted on this disk: {case_blind} "
          "(the Mac's disk takes them as one, as the contract says); the rule is in trial_folder.py unplanted")
    print(f"result: planted faults as written down: {caught} of {len(faults)} "
          f"({sum(1 for f in faults if f[3])} meant to fail, {sum(1 for f in faults if not f[3])} meant to pass)")
    print(f"result: rules failed by some planted fault that came out as written: {len(seen & set(TF.RULES))} of "
          f"{len(TF.RULES)}" + (f"; never: {sorted(set(TF.RULES) - seen)}" if set(TF.RULES) - seen else ""))
    return 0 if bad == 0 and caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())

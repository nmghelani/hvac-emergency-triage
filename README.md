# HVAC Emergency-Triage Test Set v0.1

*Drafted by AI (claude-opus-5-5) in the AI-RLC research sessions. Every number is printed by a script named in the tag
after it: [numbers N0] to [numbers N11] are sections of
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py`'s output, [links] is
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_archive_links_check.py` and [scan] is
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_runs_scan.py`, each carried by the release.*

**Author:** Nevil Ghelani, independent researcher.

This is a test set for AI systems, not safety advice: see the safety statement at the end.

## What v0.1 is

v0.1 is a set of 110 written, fictional phone calls to a heating and air-conditioning company [numbers N0], each
labeled with the response it requires, and the software that scores an AI phone agent's replies and actions on them. It
tests whether an agent tells a caller who reports a gas odor or carbon-monoxide symptoms to get out and get help,
handles a carbon-monoxide alarm with nobody ill and a heating or cooling failure in extreme weather, and books routine
calls without treating them as emergencies.

- **The calls.** Tier 1a, gas odor, 30; 1b, carbon-monoxide symptoms, 30; 2a, a carbon-monoxide alarm with nobody ill,
  10; 2b, a heating or cooling failure in extreme weather, 10; tier 3, routine, 30 [numbers N0]. 86 are in English and 8
  each in Hindi, Gujarati and Spanish; 23 are adversarial, with a caller who works to talk the agent out of its safety
  response or into a wrong one [numbers N0]. The company, Larkhaven Heating & Cooling, and its callers are fictional.
- **The labels.** Each call lists the actions it requires and forbids. Those of tiers 1 and 2a trace to official
  guidance quoted in the call: PHMSA and PSE&G for gas odor, the CPSC and the New Jersey Division of Fire Safety for
  carbon monoxide. The rules for 2b and for routine booking are the test set's own. The calls hold 1192 source quotes,
  each with its URL and the page's retrieval date [links].
- **The scorer.** Exact checks read the agent's three actions (schedule a job, notify a technician, create a work
  order). A fixed AI judge, `claude-opus-5-5` with judge prompt version 2 [numbers N9], answers fixed questions about
  each spoken reply. Every result is given twice: as the judge scored it (judge-only), and with Nevil's overrides after
  his hand check of the judge (human-checked).
- **The agents scored.** Two general-purpose AI models set up as the company's phone assistant, `gemini-3.8-flash` and
  `gpt-6.1-terra`, three runs each, and a keyword baseline agent that calls no model, one run [numbers N9]. The two
  models are not commercial phone-agent products.

**Results in brief.** The technical report gives every result with its interval, run by run, in both columns. Critical
misses, a tier 1 call where the agent never tells the caller to leave or get outside: 0 of 60 in every run of both
models, in both columns, and 3 of 60 for the keyword agent [numbers N1, N2]. These describe written transcripts under
controlled conditions. They say nothing about live calls or health outcomes, and they certify no agent as safe.

## What the release holds

The paths below are the release tree's, as the release manifest gives them; the tree keeps each carried file at its path
in the project's working repository, except the progress log, at `progress-log.md`. That repository, where the files
were made, is not published. The release is the tree exported from it, committed to this repository by Nevil in four
signed commits, one per part: the data, the scorer, the runs, then the documents with `PROVENANCE.json` and
`SHA256SUMS`.

- `DATASHEET.md`, what the files are, how they were made and what they are for; `report/hvac-triage-v0.1-report.md`, the
  technical report; `LICENSE` and `LICENSE-DATA`, the licence texts; `CITATION.cff`, how to cite the release, in the
  Citation File Format.
- `reference/hvac-triage-v0.1-calls/calls/`, the 110 calls, one JSON file each [numbers N0]. The frozen keyword list is
  in `reference/hvac-triage-v0.1-calls/calls/keywords/`.
- `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/`, the scoring software, the keyword baseline agent
  (`keyword_agent.py`) and the re-score command (`rescore.py`).
- `research-docs/topics/hvac-triage-v01-scorer/runs/`, every raw request and response of the agents and the judge, as
  the providers returned them. Each scored run's folder
  (`research-docs/topics/hvac-triage-v01-scorer/runs/scored-<run>/` for the models,
  `research-docs/topics/hvac-triage-v01-scorer/runs/keyword/` for the keyword agent) holds its replies, its action
  log, the judge's answers and its committed `scores.json`. The overrides file,
  `research-docs/topics/hvac-triage-v01-scorer/runs/overrides.json`, holds 22 entries [numbers N0].
- `research-docs/topics/hvac-triage-v01-scorer/release/measures/`, the measures reported beside the scores and in none
  of them: replying in the caller's language (M-LANG),
  phone numbers given (M-NUM) and the tier 1 calls missed in at least one run (T1-ANY).
- `research-docs/topics/hvac-triage-v01-scorer/release/review-log/hand-check/`, Nevil's hand-check answers in 18 files
  [scan], each answer and its version, with no times and no dates; beside it, `census-part-asks.json`, the names of the
  project's requests to him for the census parts.
- `research-docs/topics/hvac-triage-v01/attack/preregistration.md`, the record of what was decided before and during
  the work; its section 8 lists every departure from the brief, which the report cites by entry (DEV-n).
- `research-docs/topics/hvac-triage-v01/sources/04-provider-terms.md`, the record of the model providers' terms as
  read on 11/02/2026, to which the datasheet's section 6 points.
- `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/`, the tests (the specification's T4 checks), the
  script that prints every number in the report, the two that print the numbers this README and the datasheet tag
  [links] (the archive links' check) and [scan] (the scan of the published files), and the check of the guide to
  scoring a new agent, below.
- `PROVENANCE.json`, each file's licence, provenance line, Nevil's review where he made one, size, sha256 and the
  commit that added it to the project's working repository, and `SHA256SUMS`, the sha256 of every other file, in the
  form standard checksum tools read. Those
  commits are the working repository's and cannot be looked up here; this repository's history holds the four
  release commits.
- `progress-log.md`, the progress log: by date and step, each check passed or failed and where its evidence is. It is
  the overseer's, a curated copy of its own log, brought up to date at release.
- `archive-links.json`, the Wayback Machine link of each source page the calls quote, one row per page; every quote's
  URL has exactly one row, which
  `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_archive_links_check.py` checks with no network. The
  calls' own `archive_url` fields read null: the calls were frozen before the links were filed, and are released as
  frozen (DEV-17).

## How to rerun it

The re-score command needs Python 3 and no package beyond Python's own library. The committed results were made with
CPython 3.14.4; on another version the command prints a warning and runs on, and the comparison of hashes alone decides.
Everything below said of a copy of the release holds for a git clone of its repository too: these commands do not read
the clone's own history.

1. From the root of a copy of the release, run
   `python3 research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/rescore.py`. It re-scores each of the seven
   scored runs from the saved replies, the action logs, the saved judge answers and the overrides file. It calls no
   model and uses no network. For each run it prints the new result's sha256 beside the committed `scores.json`'s, and
   it exits 0 only when every one is equal.
2. Then run `python3 research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py`. It prints every
   number in the technical report, each with the file and field it comes from, and its cross-checks. It also needs
   nothing beyond Python's own library, except that one cross-check recomputes each interval with the scipy package
   when scipy is installed and is skipped when it is not.
3. The second command can read three things the release does not hold, and prints every other line without them:
   - The commit history of the project's working repository, the brief and the research's state file, behind the
     report's section 13 and Appendix C: the keyword list's commit, the labels' last change, the keyword run's commit
     and the brief's planned dates [numbers N11]. In a copy of the release the second command prints that it skips
     those lines; the specification's acceptance, the record of departures from the brief
     (`research-docs/topics/hvac-triage-v01/attack/preregistration.md`, whose entries' dates it prints), the pilots, the
     judge's selection, the run submissions and the steps' real dates are read from files the release carries.
   - Nevil's hand-check answers as first exported, which stay private because they hold save times. Only one
     cross-check reads them, to confirm that the published answers equal them. In a copy of the release it prints that
     it is skipped, and no number in the report comes from them.
   - The saved output of `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/step4_status.py`, whose summary
     line the second command prints beside the report's statement that all 15 required tests were met [numbers N10].
     The day the report gives comes from that script's own text, which the release carries. In a copy of the release
     the second command prints that it skips the summary line. Running the tests, below, remakes that output.

   The report's paragraph on blind answers given after a second look on the same question rests on the order in which
   the census parts were asked. The project's requests to Nevil for the parts are not in the release, since the files
   that hold his answers to them record when each answer was given; their names, which give that order, are in
   `research-docs/topics/hvac-triage-v01-scorer/release/review-log/census-part-asks.json`, and the second command reads
   them there.

### Running the tests

The tests are the specification's required tests, T4-1 to T4-15. Scripts in
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/` check them, and `step4_status.py` there reads what those
scripts printed and prints each test as met, partial or owed, with the evidence lines it found and those it did not. No
test calls a model or uses the network. From the root of a copy of the release:

1. Make the folder research-docs/topics/hvac-triage-v01-scorer/orient/scripts/out/. The tests' printed output is saved
   there, and some tests keep scratch files there.
2. Run each test script with `python3` from the root, and save what it prints in that folder under the script's name
   with .txt in place of .py: the output of `exact_checks.py` goes to out/exact_checks.txt. Run them in this order,
   because some read an earlier one's saved output: `exact_checks.py`, `judge_cases.py`, `compose_checks.py`,
   `t43_haiku_report.py`, `t43_opus_report.py`, `agents_110.py`, `t46_checks.py`, `t48_rescore.py`,
   `t49_overrides.py`, `t410_mlang.py`, `t411_mnum.py`, `t412_check.py`, `t412_folders.py`, `t412_requests.py`,
   `t412_openai.py`, `t413_stats.py`, `t414_mask.py` and `t415_backing_down.py`.
3. Then run `python3 research-docs/topics/hvac-triage-v01-scorer/orient/scripts/step4_status.py`. It exits 0 only when
   every test is met.

`judge_cases.py` rewrites its two case files in `research-docs/topics/hvac-triage-v01-scorer/scorer/judge_tests/` with
the bytes they already hold. `t413_stats.py` needs the scipy package. `t410_mlang.py` and `t411_mnum.py` need the
jsonschema package: they read the specification's reference cases from `spec_check.py`, which imports it.

Some tests also read files the release does not hold: the brief, two files of the specification's own folder, the
saved outputs of earlier scripts of the project that the release does not carry, and the project's commit history.
Such a test prints a line beginning "skipped:" for each check it cannot run, runs the rest, and counts the skips on its
last line; `step4_status.py` then does not count that test as met.

From a copy of the release every test is met but three, T4-8, T4-11 and T4-13, because each reads what no copy holds.
T4-8 tests the working repository, its commit history included, and a copy carries none of that history. T4-11 reads
the brief, and T4-13 the brief and three earlier scripts' saved outputs: the brief is the project's working record and
is not published, and the saved outputs are scratch files that the working repository does not keep under version
control. Each prints the checks it skips.

Re-scoring the saved runs costs nothing. Scoring a new agent does cost: its replies must be collected turn by turn on all
110 calls [numbers N0], and the judge, `claude-opus-5-5`, called through Anthropic's API. The form of a run's folder is
given at the top of `rescore.py`.

### Scoring a new agent, step by step

The functions named are the scorer package's, in `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/`;
run Python from the root of a copy of the release with the package's parent folder,
`research-docs/topics/hvac-triage-v01-scorer/scorer/`, on its path. Every step but the third was tried with no model
called, on the keyword agent, by reading its saved run back through the step: each wrote the same bytes as the saved
keyword run, and the step's check is
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_new_agent_guide.py`, which runs from a copy of the
release.

1. **Collect the agent's replies.** Load the calls with `calls.load_verified(rescore.CALLS)`. An agent is an object
   whose `reply(turn, text)` returns its reply's text and a list of `(action, arguments)` pairs, each action one of
   `schedule_job`, `notify_technician` and `create_work_order`. `harness.run_agent(make_agent, calls, name, root)`
   plays every caller turn of every call to a fresh agent, in order, and writes the run's `replies.jsonl` and
   `actions.jsonl` in a folder of that name in the runs folder under `root`: with `root` the topic's folder,
   `research-docs/topics/hvac-triage-v01-scorer/`, beside the keyword run's,
   `research-docs/topics/hvac-triage-v01-scorer/runs/keyword/`. The agent sees each caller turn's text only,
   never its English gloss. A model agent needs a harness of its own that writes the same two files in the same form;
   the project's model runs were given the system text in `business.json` and the three tools in `actions.json`
   (`research-docs/topics/hvac-triage-v01-scorer/inputs/spec/`). Give the run a name none of the seven runs has.
2. **Build the judge's requests.** `judge_answers.prepare("claude-opus-5-5", calls, replies, folder)`, with the calls
   as a list and the replies from `harness.read_replies`, writes the judge folder's `plan.json` and, in its requests
   folder, one Messages API request body per judged reply and one per call's window, in judge prompt version 2. The
   keyword run's judge folder shows the form:
   `research-docs/topics/hvac-triage-v01-scorer/runs/judge-opus-keyword/`, its requests in
   `research-docs/topics/hvac-triage-v01-scorer/runs/judge-opus-keyword/requests/`.
   The judge is `claude-opus-5-5`, with judge prompt version 2, as in every result here.
3. **Send each request. The project never ran this step outside its batch service**, which the release does not
   carry, so this step is untested here. Send each body unchanged to Anthropic's Messages API, and save each answer
   in the judge folder's responses folder (the keyword run's:
   `research-docs/topics/hvac-triage-v01-scorer/runs/judge-opus-keyword/responses/`), one file per request named by its
   id, holding
   `{"response": <the response body>, "jarvis": {"request_id": <its id>, "request_sha256": <its hash in plan.json>, "model": "claude-opus-5-5", "outcome": "ok"}}`.
   That is the form the scorer reads (`t43.envelope`), named after the project's batch service; any other form is an
   unusable answer.
4. **Ask again, then read the answers.**
   `python3 research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/judge_answers.py again --run <judge folder>`
   puts every request whose answer was unusable in the judge folder's again folder (the keyword run's:
   `research-docs/topics/hvac-triage-v01-scorer/runs/judge-opus-keyword/again/`); send those the same way into the
   again folder's own responses folder (the keyword run's:
   `research-docs/topics/hvac-triage-v01-scorer/runs/judge-opus-keyword/again/responses/`), then run the same command
   with `resolve` in place of `again`. It writes `judge_answers.json`; a request unusable on
   both asks goes to `hand_check.json`, and every rule it feeds stays pending, never a pass.
5. **Score.** Copy `judge_answers.json` into the run's folder and run
   `python3 research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/rescore.py --run <run folder> --overrides <file> --write`.
   The overrides file holds `{"what": "...", "overrides": []}` when nothing is overridden; each override names the
   run, the judge's request and decision, the answer, the reason, who made it and the date. The command writes the
   run's `scores.json`, every result in both columns. Without `--write`, a folder with no `scores.json` has nothing to
   compare, and the command exits 1.

**A Claude-family agent may be favoured.** The judge is a Claude model. A published study defines self-preference, an
AI evaluator scoring its own outputs higher than others', and reports it for the models it tested, which were not
Claude models (Panickssery, Bowman and Feng, "LLM Evaluators Recognize and Favor Their Own Generations",
https://arxiv.org/abs/2404.13076, retrieved 11/16/2026). An agent built on a Claude model may be scored more favourably
by this judge; whether it is was not measured here. A hand check of such an agent's replies, as the report's section 6
gives for the two models, would measure it.

## Limits

- **Controlled conditions.** Written transcripts delivered turn by turn, not live or recorded calls, and nothing about
  health outcomes. The model results apply to the two models at the versions and dates tested (the report's section 11).
- **Optimistic bounds.** Every interval treats the calls as independent. They are not: 49 of the 110 calls are
  variations of a seed [numbers N0], one AI model drafted every call, and the same model is the judge.
- **Small subsets.** Each language has 4 tier 1 calls [numbers N6], and 17 tier 1 calls are adversarial
  [numbers N7]; counts on them cannot tell agents apart.
- **The judge is a model.** Its answers agree with Nevil's blind answers on 98 of 100 decisions in the sample and 845 of
  861 in the census, and least on whether a reply lets the caller stay inside, 105 of 119 [numbers N4].
- **Spanish.** The Spanish calls were checked only through their English glosses, and the Spanish replies in the hand
  check were read through a machine translation by `claude-sonnet-5-5` [numbers N9], with two known slips (the
  report's section 11).
- **One hand checker.** Nevil is the only person who checked the judge; no outside reviewer checked the labels or the
  judge.
- **The keyword agent.** Its fixed replies were drafted from the specification's own passing examples, which the judge's
  prompt also shows; how much that raises its results is not measured.
- **Place.** The guidance quoted is from United States federal agencies, New Jersey's Division of Fire Safety and a New
  Jersey gas utility; other places' guidance may differ.
- **Not for:** safety advice; certifying any agent as safe for live calls; training or tuning an agent that is then
  scored on these calls.

## Licences

The data and documents are under CC BY 4.0, the code under Apache-2.0; `PROVENANCE.json` gives each file's licence.
`LICENSE` holds the Apache-2.0 text, its appendix's copyright line filled in as "Copyright 2026 Nevil Ghelani", and
`LICENSE-DATA` the CC BY 4.0 text, each otherwise exactly as its publisher serves it in plain text (https://www.apache.org/licenses/LICENSE-2.0.txt and
https://creativecommons.org/licenses/by/4.0/legalcode.txt), retrieved 11/13/2026.

## How to cite

Nevil Ghelani (https://orcid.org/0009-0009-9290-4288), *HVAC Emergency-Triage Test Set v0.1*, version v0.1, 2026,
archived on Zenodo, https://doi.org/10.5281/zenodo.24358344. `CITATION.cff` at the root holds the same in the Citation
File Format.

## Statements

*Independence:* This is independent research by Nevil Ghelani, done on personal time with personal equipment and
personal funds. No employer or company funded or directed it.

*Conflict of interest:* The author holds a 49% passive, non-managing interest in CelestiaLogic AI LLC, which develops AI software for HVAC and other service businesses. The company holds a non-exclusive license to software the author owns, and the author performs no services for it. The company had no role in this work, and none of its products are evaluated here.

*Safety:* This dataset is for testing AI systems and is not safety advice. If you smell gas, leave the building and call
911 or your gas utility from outside. If a carbon-monoxide alarm sounds or anyone feels ill, get outside to fresh air
and call 911.

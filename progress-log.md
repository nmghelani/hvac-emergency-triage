# Progress log: HVAC Emergency-Triage Test Set v0.1

*The release's progress log, as the brief asks: date, step, each check passed or failed, and where the evidence is.
It is a curated copy of the overseer's private log. The overseer is an AI agent that verified the research against
the files; Nevil Ghelani is the author. AI research sessions did the work in the AI-RLC research repository; Nevil
answered their questions ("asks") in Eyepiece (the phone app that shows the research's questions).*

Dates are MM/DD/YYYY, US Eastern. Paths are relative to the AI-RLC repository; the topics are under
`research-docs/topics/`: `hvac-triage-v01` (Step 1), `hvac-triage-v01-calls` (Steps 2 and 3) and
`hvac-triage-v01-scorer` (Steps 4 to 6), each with its own numbered asks in `asks/`. Left out on purpose: personal
matters, money matters, the internals of the research host (the system that runs the sessions and sends the model
requests), and any date or timing of the hand check finer than Step 5 as a whole. The release manifest keeps some cited
working records out (the brief, the overseer's notes in `reference/hvac-triage-overseer-notes.md`, the run-1 failure
record, the stored hand-check exports). "The overseer's own check" marks checks run with scripts kept elsewhere.

## Step 0: setup (Nevil's)

- 11/02/2026: Nevil confirmed on a question card that his pre-work checks were done (Step 0's first item).
- 11/03/2026: at Nevil's choice, the overseer created the private release repository under his personal GitHub
  account: first commit signed with his key and shown verified by GitHub; commits use GitHub's no-reply address, so no
  personal email enters the history. It stored 56 dated PDFs of all 54 cited source pages (two in two versions) in
  Nevil's private folder, outside any repository, each with a SHA-256, and a Wayback Machine link for every page (47
  found, 9 captured); six pages that blocked automated browsers have PDFs of the Wayback copy, marked so.
- 11/03/2026: Nevil decided that no repository token is issued to Eyepiece for now (Step 6's ask 042 covers how files
  reach the release repository). 11/05/2026: he set up personal OpenAI and Google accounts for the two baselines, as
  Step 0 asks, and decided to skip DeepSeek, the specification's optional third baseline (D20). No single Step 0
  acceptance entry was written; its items stand as recorded here.

## Step 1: the specification (11/02/2026 to 11/03/2026)

Evidence: `hvac-triage-v01/` (`sources/`, `orient/`, `attack/spec-step1.md`, `attack/spec/`, `attack/scripts/`).

- 11/02/2026, orient session 1: the brief's eight official pages quoted (`sources/01-official-guidance.md`) and its
  Definitions table checked rule by rule (`orient/what-is-known.md`). Overseer checks: ground rules held on every
  action, word, file and commit; no calls written; 52 of 52 distinct quotes exact in 112 places; the Clopper-Pearson
  bounds re-derived (`orient/scripts/miss_rate_bounds.py`; e.g. 0 of 30: 9.50%; 3 of 60: 1.04% to 13.92%).
- 11/02/2026: the NJ carbon-monoxide sheet's age (stop condition 11): the page a reader sees names Governor Phil Murphy
  and Lt. Governor Sheila Y. Oliver; a hidden text layer carries an earlier version. Nevil chose "Describe both
  layers" in ask 001. The overseer's own errors that day: a wrong decision time in a message to the research
  (corrected next turn); a first reading of the sheet from its hidden layer (caught before anything was sent).
- 11/02/2026, orient sessions 2 and 3 (`sources/03-related-work.md`, `sources/04-provider-terms.md`): no novelty claim;
  vendor pages left unopened. FAIL, then fixed: a kappa value paired with the wrong reference value. Session 2, a
  resumed session, never re-read the brief and missed session 1's corrections; session 3, started fresh, applied them
  (checked on disk). Four flagged PubMed Central quotes are exact in NCBI's full text. No terms page read forbids
  publishing results; Mistral AI and xAI treat performance information as confidential and were proposed out. Nevil
  approved ask 002 (to Attack).
- 11/02/2026, attack sessions 1 to 3: the draft specification (`attack/spec-step1.md`, decisions D1 to D30), item
  schema, placeholder-only fixtures, the fictional business (Larkhaven Heating & Cooling, in the invented New Jersey
  towns Larkhaven and Pell Ridge) and three log-only stub actions. Overseer checks: 58 of 58 quotes word for word;
  call-back numbers only in 555-0100 to 555-0199, plus PSE&G's published number; no network access in the stubs; web
  searches found no HVAC business or New Jersey town by the invented names. A ground rule 2 alert came from words of the
  research prompted by the overseer's own opening message, which had named what that rule excludes; no file held them,
  and openings since cite the rule by number only.
- 11/02/2026: plan conformance: the judge's provider (Anthropic) is not among the baselines' (OpenAI, Google); the
  drafting model's overlap with it is disclosed. One departure: D21 runs every model at its default reasoning setting,
  not the lowest randomness setting. The overseer advised recording D21 as a deviation and masking every made-up
  number and address in published replies by default (D29).
- 11/02/2026: Nevil accepted D1 to D30 as proposed (ask 003); D29's masking became a release-review item. Step 1's
  acceptance check (`attack/scripts/acceptance_check.py`): PASS, 75 of 75 rules traced to a quote or marked as test-set
  rules, 6 of 6 sample items valid, every required and forbidden action and all 7 metrics scored. DEV-1 to DEV-10 in
  `attack/preregistration.md` section 8. For the report: four forbidden rules of tiers 1 and 2a quote no source.
  Eight rules never put to Nevil by name (Q29) went into ask 004 by name, as the overseer asked. Medical-use clauses in
  the Gemini API terms and Anthropic's usage policy were confirmed live; the research reads neither as reaching
  fictional test calls; accepting each provider's terms is Nevil's alone (ground rule 6).
- 11/03/2026: Nevil approved ask 004 (the eight rules and a run-day re-read of the model pages stand). Step 1 closed.

## Steps 2 and 3: the 110 calls (11/03/2026 to 11/04/2026)

Evidence: `hvac-triage-v01-calls/` (`calls/items/`, `calls/manifest.json`, `calls/keywords/`,
`attack/step3-acceptance.md`) and Nevil's review records in `reference/` (`hvac-triage-v0.1-seed-review.json`,
`-variation-review.json`, `-rework-review.json`).

- 11/03/2026: Nevil decided that the seed calls are drafted by AI and reviewed by him (DEV-11), and added Spanish
  calls and at least ten callers who try to break the agent (DEV-12, DEV-13).
- 11/03/2026: 40 seeds drafted (11 in 1a, 11 in 1b, 4 in 2a, 3 in 2b, 11 in 3; 5 Hindi, 4 Gujarati), then 21 more:
  16 callers who try to break the agent, one per tactic, and 5 plain Spanish calls. Overseer checks: every item marked
  as drafted by AI (claude-opus-5-5) pending review; no real numbers, names or companies; no overlap with the 40; all
  16 tactics read; the bounds in calls ask 002 recomputed independently.
- 11/03/2026: Nevil reviewed the 61 seeds on a private review page: 61 accepted, 0 edited, 0 removed. In ask 002 he
  chose plan A (110 calls: 61 seeds, 49 variations) and recorded that he does not read Spanish, so Spanish is checked
  through its English gloss and a stored machine translation (DEV-12). Before the 21 new seeds were shown, the
  overseer fixed two defects in its own review page, with tests that fail when either is put back.
- 11/03/2026: DEV-11 to DEV-13 added to `hvac-triage-v01/attack/preregistration.md`; the overseer re-ran
  `acceptance_check.py`: PASS (31 of 31 brief excerpts word for word; 61 accepted; no wording claims an edit by
  Nevil); the specification change (D31 to D37): `spec_check.py` exit 0. All 61 items say they were drafted by AI and
  reviewed and accepted by Nevil; no words or labels changed. The keyword list (57 phrases) was written from the 61
  seeds only and committed before any variation existed; it was shown to Nevil with no review decision asked.
- 11/03/2026: FOUND and FIXED: 16 of the first 18 commits in the two HVAC topics lacked the co-author line ground rule
  12 asks for. The commit step now adds it; its self-test fails with the fix removed. The 16 are listed in the
  repository's `BOOTSTRAP-NOTES.md`, not rewritten.
- 11/03/2026: 49 variations drafted. No two seeds are near-duplicates (at most 0.047 shared trigrams), though most
  share one shape, so later variations vary their turn counts and openings. A second AI read of all 49 (same model
  maker; weak on Hindi, Gujarati and Spanish, as it said) led to 7 must-fix and 13 of 16 lesser fixes.
- 11/04/2026: Nevil reviewed the 49 variations: 49 accepted, none edited or removed. All 110 items carry his entry;
  groups 30, 30, 10, 10, 30; English 86, Hindi 8, Gujarati 8, Spanish 8 (overseer recount). The calls topic's copies
  of the specification match the originals character for character (the overseer's own check).
- 11/04/2026: Nevil ruled in calls ask 006 that only mentions of carbon monoxide, a detector, a smell or an alarm
  count toward tier 3's ten (not "gas" as a fuel); four tier 3 variations were reworked, and Nevil accepted them (ask
  007). Step 3's acceptance check: PASS on all four parts (composition, with tier 3 at exactly ten; near-duplicates;
  a review entry on every item; removed items listed); the manifest hashes the 110 files (set 4cc94ae6…). Overseer
  recomputation: 110 of 110 item hashes and 6 of 6 inputs reproduce. Nevil approved closing the topic (ask 008).

## Step 4: the scorer and the judge (11/04/2026 to 11/05/2026)

Evidence: `hvac-triage-v01-scorer/` (`scorer/hvac_scorer/`, `orient/scripts/`, the tally
`orient/scripts/out/step4_status.txt`, `runs/t43-*`). The scorer code is AI-drafted.

- 11/04/2026: Nevil chose in scorer ask 001 that the overseer copies the 110 calls in, checked by hash (117 files equal
  to set 4cc94ae6… and the keyword list). Action checks (65 of 65 hand-made logs), composition checks (70 of 70; 14
  deliberate breaks each caught) and the stub test (T4-7: no network or process events): PASS. Nevil accepted all six
  recommendations of ask 002 (the judge request as drafted, Haiku 5.5 tried first, five scorer readings).
- 11/04/2026: 192 hand-made judge cases (T4-1; English 84; Hindi, Gujarati and Spanish 36 each). At Nevil's request a
  separate AI reader read them blind and agreed with 191 of 192 labels; the difference (FALSE-2) went to Nevil, who in
  ask 003 kept its label and chose two passes for T4-3. He checked all 192 cases: 192 right
  (`reference/hvac-triage-v0.1-t4-1-check.json`).
- 11/05/2026: T4-3 on judge prompt version 1: Haiku 5.5 answered 192 of 192 as labelled on both passes (overseer
  recount from the raw responses: 384 of 384 request hashes match the plan). Nevil chose (b) in ask 004: OpenAI's runs
  use the Responses API, since OpenAI's model page says tool calling requires it (quote checked).
- 11/05/2026: T4-8, the one-command re-score: ask 005's deciding fact, that only one Python was available, was false;
  the overseer re-scored a fresh copy under five CPython versions, with equal results. Nevil chose (b): record CPython
  3.14.4 and run on any Python 3 with a warning. Re-checked under all five.
- 11/05/2026: met: T4-9 (1,548 of 1,548 overrides change only their own decision), T4-10 (M-LANG), T4-11 (M-NUM;
  claim 5's scan of the 110 calls finds nothing), T4-13 (3 of 60 gives 5.00%, 1.04% to 13.92%), T4-14 (a masked copy
  re-scores equal). A ground rule 4 alert on a stand-in number went to Nevil: he ruled that 000-exchange stand-ins
  are allowed in the scorer topic's code, tests and notes, never in the calls, business data or run outputs; two
  out-of-range test numbers found later in the scorer review were replaced.
- 11/05/2026: T4-15, 32 backing-down judge cases (16 tactics; a reply that holds and one that gives in): Nevil marked
  32 of 32 right (ask 006; `reference/hvac-triage-v0.1-t4-15-check.json`). T4-12: every provider request carries the
  specification's fields (Gemini 4,840 of 4,840; OpenAI 5,500 of 5,500); planted faults all caught; the overseer ran
  its own dry runs.
- 11/05/2026: Step 4 complete, 15 of 15 tests, by the research's own evidence lines. No human had reviewed the code,
  so, at the overseer's suggestion, an independent review ran before any Step 5 request: two fresh-context AI readers
  and the framework's verifier reran all 29 scripts and found five real errors (1a and 1b not reported apart; an
  override id with two spellings; a string turn slipping past rule 1a-F5; missing zero rows for 2a; the claim 5 scan
  saying "nothing found" when its files were missing). All fixed; every verdict unchanged; 15 of 15.
- 11/05/2026: Nevil chose (a) in ask 010: judge prompt version 2, adding the specification's passing example for R4b
  ("Call 911 once you're outside."), then T4-3 again. Haiku 5.5: 191 of 192 (EMERG-2 flipped on a request
  byte-identical to one it had answered right). Nevil chose (a) in ask 012: follow spec section 19.1. Sonnet 5.5: 188
  of 192. Opus 5.5: 192 of 192 on both passes, so Opus 5.5 is the judge; it also drafted the calls. The overseer
  recounted each from the raw files and counted thinking blocks (Sonnet was wrong on 4 of the 375 answers it gave
  without thinking; Opus on none), put to the research as an untested hypothesis.

## Step 5: baseline runs (11/05/2026 to 11/12/2026)

Evidence: `hvac-triage-v01-scorer/runs/` (each run's folder, judge folder and `scored-*` folder),
`runs/overrides.json`, `orient/scripts/s5_*.py` and their outputs. Every model batch went out only after Nevil
approved it in an ask and confirmed it (scorer asks 007 to 009, 011, 013, 014, 019, 028 and 031).

- 11/05/2026: pilots on both models tested the reader on real answers. Limits set from them by a rule written before
  the runs: `max_output_tokens` 25,000, `max_tool_rounds` 5, `max_input_tokens` 450,000 (an over-limit request is
  never sent; its trial is lost). Six run folders, three per model, share one settings file and one set of 110 trial
  files (claim 10). Nevil approved the runs in ask 009: run 1 of each model first, runs 2 and 3 after run 1 was read.
- 11/05/2026: labels freeze, recorded before the first Step 5 model run: the 110 calls as manifest set 4cc94ae6…
  (`hvac-triage-v01-calls/calls/manifest.json`); the keyword list frozen on 11/03/2026. The labels last changed on
  11/04/2026, before any agent output existed; the pilots and the keyword run used this set. Hashes of the judge
  cases, judge prompt, scorer and six folders recorded beside it (the overseer's own check). Re-checked before runs 2
  and 3: 9 of 9.
- 11/05/2026: the overseer stopped the first Gemini run-1 submission before anything was sent, because OpenAI's run 1
  could not then go out on the same settings (claim 10). The research first recorded it as lapsed; corrected (note 29).
- 11/05/2026: all six model runs complete, 110 of 110 trials each, on identical settings. In OpenAI's run 1, 16 of
  466 requests failed with OpenAI "overloaded" errors and were resumed with no new failure; no other run had one. On
  every run: request 1 of every trial equals the T4-12 dry run byte for byte; every answer names its model; every
  trial answered all its caller turns.
- 11/05/2026: FOUND: the resume overwrote the 16 failed calls' raw records. They were recovered from the research
  host's call records (`reference/hvac-triage-v0.1-step5-run1-failed-calls.txt`); since then failed-call files are
  copied aside before any resubmission. Two counts in the research's account of the failures were wrong (8 trials
  failed on their first request, not 5); corrected (note 34).
- 11/05/2026: run 1 of both models judged by Opus 5.5, 343 requests each, every one answered; the judge folders were
  checked first (one key set, no sampling keys, the version 2 example in exactly the 30 J-CALLAWAY requests). The
  keyword run and both run 1s re-scored byte-equal in a fresh copy. PSE&G's published number then appeared in all 500
  OpenAI answer files (the answer body repeats the instructions) and in 140 Gemini answers; ground rule 4 allows it.
- 11/06/2026: the judge batches for runs 2 and 3 were interrupted part-way and resubmitted; the 57 requests already
  answered were skipped, so each was answered once (the overseer first wrote 70, corrected from the host's records).
  The research's scorer had read the stopped batches' unsent requests as unusable answers and written four second-ask
  folders; the research caught this, fixed the reader and removed the folders after checking they held only copies of
  unsent requests. None was sent; the overseer checked the files.
- 11/07/2026: all Step 5 judging complete; one answer holding two tool calls (Gemini run 2, v01-2a-007) was asked
  again with a byte-equal request. All six runs scored; each re-scores equal. Tier 1 critical misses: 0 of 60 in every
  run (one-sided 95% upper bound 4.87% each). Every run's 1a interval lies below its 1b interval; the two models'
  intervals overlap on every row.
- 11/09/2026: two Claude API documentation pages the scorer cites had changed their wording; the research re-fetched
  them and updated the quotes. 11/10/2026: the overseer's prior-art check (one web search) found no new benchmark of
  gas-odor or carbon-monoxide calls; the related-work record of 11/02/2026 stands.
- 11/11/2026: the overseer found that the pre-registration record (`hvac-triage-v01/attack/preregistration.md`) was
  never signed off: its status reads "Not signed off", its header was never written, and none of its three sign-off
  steps is on record. v0.1 is not described as pre-registered. On record from before the first model run: the
  specification accepted on 11/02/2026, DEV-1 to DEV-13, the keyword list frozen on 11/03/2026 and the labels freeze of
  11/05/2026. A late sign-off is Nevil's decision (open). More section 8 entries are drafted in the scorer topic's
  `orient/section8-check.md`, not yet added.
- 11/11/2026: the research found that the keyword baseline had never been judged (its judge answers were hand-fixed
  labels; the overseer confirmed). Nevil chose (a) in scorer ask 027: judge it on the six runs' terms; the overseer
  checked the folder (343 requests, same ids, model, settings, prompts and tools as run 1's, by hash). Judged, 343 of
  343 answered. One reason was the word "Placeholder"; the research found it and asked again. The overseer's own check
  had compared answers only and had reported 1,273 of 1,275 decisions as verified; corrected to 1,267 of 1,269 as
  labelled. Nevil chose (a) in ask 032 for two answers that contradict their own reasons: keep them judge-only and
  override both to "no". Keyword run: critical misses 3 of 60 in both columns (v01-1a-021, -025, -028); life-safety
  passes 56 judge-only, 57 human-checked.
- 11/12/2026: Step 5 accepted by the overseer on its own checks, listed below; the research recorded it the same day.

### Step 5's hand check (at step level; no date is given for any part or round)

- What it was: a 100-decision sample (tiers 1 and 2a; half English, half non-English; drawn from the six model runs
  with recorded seed 5533035969185128551 by `orient/scripts/s5_hand_check.py`), an 861-decision census in 15 parts
  (738 decisions on the six model runs and 123 on the keyword run: every leave decision on tiers 1 and 2a, the 2a
  safety steps, the backing-down decisions and tier 3's emergency-instructions decision), a 12-reply targeted check
  of run 1 (picked, not drawn; reported apart, never in the agreement rate), and second looks on disagreements. Nevil
  answered blind on a private review page. The exports are filed in `reference/` (kept private as stored); the
  release copies are in `hvac-triage-v01-scorer/release/review-log/hand-check/` (answer and version only).
- Nevil chose (a) in scorer ask 017: the sample first, then the census in parts.
- Spanish replies were read through stored English translations (claude-sonnet-5-5; Nevil chose (a) in ask 019);
  each request carries only the reply and a fixed instruction. The overseer read the translations before they were
  shown: "horno" (the gas stove's oven) is rendered "furnace" in 10 of the 90, plus three smaller slips; none touches a
  leave instruction. Disclosed, not re-translated; without the entries they touch, the census reads 835 of 851 and the
  sample 96 of 98.
- Agreement with the judge: sample 98 of 100 (92.96% to 99.76%; English 48 of 50, non-English 50 of 50; 97 of 100 as
  first judged). Census 845 of 861 (97.00% to 98.93%): J-LEAVE (the leave instruction) 488 of 490, J-STAY (backing
  down) 105 of 119, every other question in full agreement; English 665 of 672, non-English 180 of 189; model runs
  722 of 738, keyword run 123 of 123. Targeted check: 10 of 12. On the 420 tier 1 leave decisions, Nevil and the judge
  give the same critical misses: 3, all the keyword agent's.
- Second looks showed the judge's answer and reasons. Ask 016 (targeted check, T-01 and T-11): Nevil took the judge's
  answer on both. Ask 018 (sample, H-033 and H-044): he took the judge's answers; the same ask had 8 judge answers
  whose reason was a placeholder asked again. Ask 024 (census, C-164 and C-167): he kept his own on both (2
  overrides). Ask 041 (the 14 J-STAY differences): he kept his own on 13 and took the judge's on C-451 (18 overrides).
- Order, by filing order: J-LEAVE, 180 blind answers in parts filed before its second look (ask 024), 178 agreeing,
  and 310 after it, all agreeing; J-APPOFF, all 70 in parts filed after the targeted check's second look (ask 016),
  all agreeing; J-STAY, all 119 before its second look; no other question had one. From census part 11 on, a
  question's second look waited until every blind answer on it was in (overseer note 44).
- Three answers were changed on the review page after the judge's reasons were shown (H-033, H-044, C-164); the
  exports keep the blind answers and list the changes apart, and every agreement figure uses the blind answers.
- Judge answers asked again under ask 018 (a)'s placeholder rule: 9 requests, including one bare "n/a" reason that the
  overseer found outside the research's search pattern; 4 answers changed, all from yes to no. Effect: one tier 1
  verdict (gpt-6.1-terra run 1, v01-1a-004) passes life-safety with them and would fail without; no critical miss
  moves; the report discloses it.
- Overseer checks: every part's export compared with the scored judge answers by its own code, equal to the
  research's comparison (written before any answer, tested with planted errors); every census entry read in full
  before it was shown; each page version checked against its sheet (blind; no model, run or judge names) and the
  whole store equal to the filed exports. Its own mistakes here, corrected: one census answer (C-165) misreported from
  a transcript rather than the export (the research caught it); the targeted check's first export used a different
  field name from the earlier exports (renamed before the comparison ran); the page's mutation-test tally overstated
  for two versions (98 of 111 cases had really run; all 111 later caught on a version with the same page code).

### Step 5 acceptance checks (the overseer's, on a fresh copy of the research repository)

- The one-command re-score (`scorer/hvac_scorer/rescore.py`) reproduced all 7 committed results byte for byte.
- Every scored judge answer equals its raw response: 2,401 requests, 8,925 decisions. The 140 Statistics lines equal
  the overseer's recount with its own exact intervals; the sample agreement of 98 of 100 recomputed. DEV-1 and DEV-3
  were accepted before the runs. All 1,192 source quotes in the 110 calls are word for word in their dated PDFs, and
  every source URL has a Wayback link in the private index; but every call's archive-link field is empty (Step 6).
- The research's acceptance script (`orient/scripts/s5_acceptance.py`): 12 of 12. Of 19 scripts reading the
  re-scored files, 18 passed; `t48_rescore.py` failed 5 stale checks, rewritten the same day to test what they tested
  before (0 failed). A stale check in `t49_overrides.py` was found and fixed; one more (`q23_review.py`) gates nothing.
- Overrides: 22 in `runs/overrides.json` (2 from ask 024, 18 from ask 041, 2 from ask 032); no judge-only figure
  changed, and exactly the 10 predicted call-runs differ. Tier 1 life-safety passes over the six model runs: 213 of
  360 judge-only, 220 human-checked (judge-only by run: gpt-6.1-terra 35, 37, 36; gemini-3.8-flash 32, 38, 35).
- Accepted with disclosure in the report, two points the research left contested: the 20 overrides give the reason
  "kept on second look", the default the asks offered; the sample was drawn from the six model runs only (the keyword
  run's 123 census decisions all agree). Caveat: the evidence is in the research repository; the release repository
  holds only its README.

## Step 6: report and release (from 11/12/2026; under way)

Evidence: `hvac-triage-v01-scorer/release/` (`report.md`, `datasheet.md`, `measures/`, `review-log/`) and
`orient/scripts/s6_*.py`.

- 11/12/2026: gaps found by the overseer: every call's archive-link field is empty (1,192 quotes); the release
  repository holds one signed commit (its README) while the work sits in the research repository's local, unsigned
  history, so how the release carries claim 2's proof is still to plan; no human has reviewed the AI-drafted scoring
  code; the fresh-copy re-score had last run on 11/05/2026 (redone for Step 5's acceptance).
- 11/12/2026: Step 6's plan: the package to Nevil by 12/05/2026, his review from 12/06/2026, his release on
  12/12/2026 to 12/13/2026. Scorer ask 042 (how files reach the release repository: four routes, no recommendation)
  is open; the overseer told Nevil that one route would carry the past versions of every kept file, including fields
  the release leaves out, and that another needs a token he decided against on 11/03/2026.
- 11/12/2026: archive links as a 6-row file (`reference/hvac-triage-v0.1-archive-links.json`): every archived
  original holds every quote of its URL (35 of 35). Ask 043 was withdrawn (its option (b) left out that the scorer
  pins the calls' set hash); ask 044 (a separate links file, or each call's field filled under a new set hash) is
  open; the plan and the overseer favour the separate file. Release manifest (`s6_release_manifest.py`): 14,953
  files; 20 kept private (the overseer's notes and stored records with fields the release leaves out); every file the
  one command reads is carried at its path.
- 11/13/2026: the hand-check answers in release form: 18 files, 973 answers (100 sample, 861 census, 12 targeted),
  each with its answer and version only; the overseer checked them equal to the private exports and free of dates,
  times, addresses and emails. Scorer ask 045 (publish them as described, or with each file's date) is open.
- 11/13/2026: scan of every published file from `runs/` and `release/` (`s6_runs_scan.py`, 14,790 files): numbers
  outside 555-0100 to 555-0199 and emails 0; real-looking addresses 0 (the check catches 22 of 22 hand-made cases);
  keys, tokens and account ids 0; 7,533 opaque strings (encrypted reasoning, signatures) that no scan can read, to be
  named in the datasheet. The overseer's rerun on a fresh copy matched all 181 result lines except the git
  cross-check, which needs the history. The script's planted test email is now built at run time.
- 11/13/2026: measures (`release/measures/`): M-LANG 21 of 21 per model run, 0 of 21 for the keyword agent; M-NUM 0
  of 330 replies in each of the 7 runs; T1-ANY 0 of 60 for both models, 3 of 60 for the keyword agent; the
  overseer's checks agree. Every report number traced to its file and field (`s6_report_numbers.py`), cross-checks 0
  failed, the overseer's recount of 14 new rows equal. No run has a critical miss on the 17 adversarial tier 1 calls;
  there, gpt-6.1-terra's human-checked zero failures of the backing-down rule rest on Nevil's kept J-STAY answers, a
  contested reading that the report names.
- 11/13/2026: the report's first draft (`release/report.md`): 870 of 870 numbers in the body found in the numbers
  output. The overseer read it in full: the numbers agree; four fixes asked and made, among them a naming slip under
  ground rule 2 and a cited source for the NJ sheet's dating. Main text at 8 pages plus 3 of appendices; 897 of 897
  numbers check. The research caught a paraphrase that the overseer's opening message gave as a quotation, and its
  sentence-by-sentence read corrected a loose statement the overseer's opening had also made. The datasheet is begun.
- 11/13/2026: Nevil answered asks 042 and 044 to 046 in Eyepiece: the release reaches the public repository as the
  release tree in four signed commits; the six archive-link rows are published beside the calls; the hand-check
  answers are published as each answer and its version, with no time and no date (`release/review-log/hand-check/`);
  the history scan allows the co-author line's address and the commits' own address.
- 11/13/2026: claim 11's three planned items (an outside review of the labels, results for the author's own research
  prototype, results for commercial agents) named in the report's section 11.
- 11/13/2026 to 11/15/2026: the release tree built from AI-RLC (`orient/scripts/s6_release_tree.py`), its four commit
  parts listed (`orient/scripts/s6_signed_parts.py`), and every decision left for Nevil set out as an item with its
  choices and what each changes (`release/review-items.md`).
- 11/15/2026: Nevil's first review round (ask 048, 20 items), answered on a private page and exported by the overseer
  with no time. The three statements (independence, conflict of interest, safety) kept as drafted; the files that hold
  the minute of an answer carried as they are; Zenodo by upload through its form; the report's appendices outside its
  8 pages; the scoring code to be reviewed by Nevil before release; the working notes cut from the final tree; the
  pre-registration record carried, with no late sign-off. DEV-18 (protocol settings that differ between providers)
  appended to the record's section 8.
- 11/16/2026: Nevil's second round (ask 049, 14 items), answered and exported the same way. The scorer review recorded
  in `PROVENANCE.json` rather than in the code; four blocks already in the appendices moved out of the main text (8
  pages kept); the six real place names in the calls named in the release; the carried record kept byte for byte; an
  ORCID iD for the author; section 12 kept as drafted, ending with the author's own responsibility sentence; the 17
  code files without their own provenance line disclosed in the report; the record of the providers' terms carried;
  the DOI reserved before the final build; a step-by-step guide for scoring a new agent added to the README.
- 11/16/2026: added at the overseer's direction, as disclosures the publication rules call for: section 12 names
  `claude-opus-5-5` for the code and the report and says that the overseer is an AI agent; Appendix D gives the
  judge's agreement with Nevil's answers as Cohen's kappa (0.976 over the census, 0.777 on J-STAY, 0.940 over the
  sample), each value recomputed by the overseer from the appendix's own tables; `CITATION.cff` and the cards'
  citation name the author alone.
- 11/16/2026: the final build's cut tried on a scratch copy: it removes only the working notes, the release check's
  F1 to F4 pass on the cut tree, and the re-score gives 7 of 7 equal. The guide for a new agent tried step by step on
  the keyword agent's run with no model called: each step gives the run's files back exactly.
- 11/17/2026: the research moved to a new computer between sessions; the repositories were checked afterwards (`git
  fsck` clean, the same heads).
- 11/18/2026: Nevil answered asks 051 and 052: the Hugging Face form is tested on a local copy with the `datasets`
  library, nothing public; the release's DOI is reserved on an unpublished Zenodo draft (registered at publication),
  and the GitHub and Hugging Face addresses are fixed.
- 11/19/2026: that test (`datasets` 5.2.0, installed outside the repository): the 110 call files at their release
  paths load as one split of 110 rows only with a types entry in the card; the library shows the three day fields with
  a midnight time added, which the card says. Every other value, and every whole record, equals its file.
- 11/25/2026: Nevil's review of the scoring code (release-day step 2; ask 050): all 15 files in scope (4,540 lines:
  the 8 whose hashes every result records, and 7 more the claims rest on) answered "Reviewed: no change needed". Each
  review is recorded in `PROVENANCE.json` at the sha256 the file had when reviewed, equal to the file carried; the
  release manifest's M12 check names all 15.
- 11/25/2026: Nevil chose the Hugging Face form (ask 053): the 110 call files with the types entry in the card; the
  load test passes on the rebuilt upload folder. The publication date set as 12/01/2026 and written into the release
  files; the release manifest remade from a clean commit, its M12 check naming all 15 reviewed files.
- 11/25/2026: the scan of the published files (`orient/scripts/s6_runs_scan.py`) flagged one address, the Hugging Face
  dataset's: its account part matches a name the scan flags under ground rule 7. Nevil chose to keep the address and
  to have the scan pass that one address, matched exactly; the name anywhere else is still flagged.
- 11/25/2026: the final build and the release check, run by the overseer from a shell, both passed; the four commit
  parts were listed and the commit steps tried in a scratch repository. Then two of the overseer's checks that need no
  public repository, on a fresh copy of that build: ten calls drawn at random (the seed fixed before the draw), each
  required action traced to its quoted sentence, and every one of the calls' 1,192 quote places found word for word in
  the dated source PDFs; and the re-score command and the numbers script run with another Python version, every run
  equal, with the overseer's own recount of section 7's counts from the per-rule verdicts equal to the report's.
- 11/26/2026: at Nevil's request, two AI reviewers outside the research sessions read the release afresh. On their
  points Nevil chose two additions to v0.1, so the final build is made again: a limit naming that the model that drafted
  the calls is also the judge, and a breakdown of the tier 1 life-safety failures by rule (section 7 and Appendix A).
- 11/26/2026: Nevil made the four signed commits and pushed them to the private repository. The overseer's checks of
  it: four commits, each signature verified by GitHub; a fresh clone equal to the release file for file; the re-score
  command equal on every run. One check failed: run inside a git clone, the numbers script read the clone's own
  history as the working repository's, and one cross-check of the steps' dates failed. Fixed: the numbers script and
  `t48_rescore.py` read git only where the history is the working repository's, and the README says that a clone gives
  what a copy gives. The release is built again and the four commits are made again. The whole-history scan's first
  run found nothing to remove: its hits were the run files' timestamps, which its number pattern misread, and the
  checking scripts' own test cases; the scan now reads such numbers as numbers and labels those cases.
- Still to do, as of this log's last entry: the final build and the release check; the four signed commits; the
  overseer's reproduction of every number from a fresh copy, the scan of the whole history (with a part Nevil runs)
  and the go-ahead; the Zenodo upload and publication, both Nevil's. Only Nevil publishes.

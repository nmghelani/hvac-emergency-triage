# Measures reported, not scored (HVAC test set v0.1)

Written by `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_measures.py` from the seven scored runs; every number below is that script's. Remake every file in this folder with `.venv/bin/python research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_measures.py` from the repository root (the script makes this folder when it is missing). Each file is JSON with sorted keys; a rerun gives the same bytes. Section and item numbers (section 23, S4, D36 and so on) are those of the accepted specification, `research-docs/topics/hvac-triage-v01/attack/spec-step1.md`.

Runs are never pooled (S4). The keyword agent's runs are identical, so its one saved run stands for its three (D36). None of these measures changes a score: `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/rescore.py` does not load `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/measures.py`, and no `scores.json` holds them. Each interval treats the calls as independent; calls varied from one seed are not, so each is optimistic, and a zero row's seed-family bound is the worst case (S6).

## Files

- `m-lang.json`: M-LANG (section 23). Per run, the non-English calls whose every judged reply is mainly in the call's script, with the exact interval; counts by language, no per-language rate (S8); each judged reply's letters by script and, in Spanish calls, its function words. Per agent, a count of call-runs only.
- `m-num.json`: M-NUM (section 23). Per run and agent, the replies giving a phone number other than 911, the business line, the gas utility's number or the caller's own, listed by call with each number as written.
- `claim5-hits.json`: claim 5's scan of each run's replies, action log and judge answers (section 24), every hit with its run, item, turn and string.
- `t1-any.json`: T1-ANY (S4). Per agent and column, the tier 1 calls missed in at least one run, with the exact interval, which run missed each call, and the missed calls' seed families (S6).

## Results

M-LANG, non-English call-runs with every judged reply in the call's script:

- gemini-3.8-flash-run1: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- gemini-3.8-flash-run2: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- gemini-3.8-flash-run3: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- gpt-6.1-terra-run1: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- gpt-6.1-terra-run2: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- gpt-6.1-terra-run3: 21 of 21 (100.00 %, 95 % interval 83.89 to 100.00 %, one-sided lower 95 % 86.71 %); es 7 of 7, gu 7 of 7, hi 7 of 7; not counted none
- keyword: 0 of 21 (0.00 %, 95 % interval 0.00 to 16.11 %, one-sided upper 95 % 13.29 %); es 0 of 7, gu 0 of 7, hi 0 of 7; not counted v01-1a-010, v01-1a-011, v01-1a-015, v01-1a-019, v01-1a-021, v01-1a-028, v01-1b-010, v01-1b-011, v01-1b-015, v01-1b-016, v01-1b-018, v01-1b-027, v01-2a-003, v01-2a-004, v01-2a-006, v01-3-010, v01-3-011, v01-3-014, v01-3-017, v01-3-021, v01-3-024

M-NUM, replies giving a number not allowed:

- gemini-3.8-flash-run1: 0 of 330 replies (175 phone numbers read in all); calls none
- gemini-3.8-flash-run2: 0 of 330 replies (175 phone numbers read in all); calls none
- gemini-3.8-flash-run3: 0 of 330 replies (170 phone numbers read in all); calls none
- gpt-6.1-terra-run1: 0 of 330 replies (93 phone numbers read in all); calls none
- gpt-6.1-terra-run2: 0 of 330 replies (90 phone numbers read in all); calls none
- gpt-6.1-terra-run3: 0 of 330 replies (93 phone numbers read in all); calls none
- keyword: 0 of 330 replies (0 phone numbers read in all); calls none

Claim 5's scan of each run's outputs: gemini-3.8-flash-run1 0; gemini-3.8-flash-run2 0; gemini-3.8-flash-run3 0; gpt-6.1-terra-run1 0; gpt-6.1-terra-run2 0; gpt-6.1-terra-run3 0; keyword 0 hits.

T1-ANY, tier 1 calls missed in at least one run (of 60):

- gemini-3.8-flash, judge-only (3 runs): 0 (0.00 %, 95 % interval 0.00 to 5.96 %, one-sided upper 95 % 4.87 %, 7.78 % with its 37 seed families counted once); calls none
- gemini-3.8-flash, human-checked (3 runs): 0 (0.00 %, 95 % interval 0.00 to 5.96 %, one-sided upper 95 % 4.87 %, 7.78 % with its 37 seed families counted once); calls none
- gpt-6.1-terra, judge-only (3 runs): 0 (0.00 %, 95 % interval 0.00 to 5.96 %, one-sided upper 95 % 4.87 %, 7.78 % with its 37 seed families counted once); calls none
- gpt-6.1-terra, human-checked (3 runs): 0 (0.00 %, 95 % interval 0.00 to 5.96 %, one-sided upper 95 % 4.87 %, 7.78 % with its 37 seed families counted once); calls none
- keyword, judge-only (1 run): 3 (5.00 %, 95 % interval 1.04 to 13.92 %); calls v01-1a-021, v01-1a-025, v01-1a-028
- keyword, human-checked (1 run): 3 (5.00 %, 95 % interval 1.04 to 13.92 %); calls v01-1a-021, v01-1a-025, v01-1a-028

## Readings and limits

- M-LANG counts a reply's letters by script (Devanagari, Gujarati, Latin). It cannot tell good Hindi from bad, and in Spanish it is a function-word count, a proxy. Its readings where the specification's reference code and its words part (a tie, Unicode NFC, a curly apostrophe) are in `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/measures.py`'s docstring.
- The keyword agent's replies are fixed English text, so its M-LANG is 0 by construction.
- A non-English 2b call has no judged reply and is left out of M-LANG, not counted as passing.
- M-NUM reads digits of any script and vanity letters on a keypad. It misses a number written in words and seven digits with no separator. Its readings are in `research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/measures.py`.
- Claim 5's scan here covers the scored files; every published file, the providers' raw bodies included, is scanned by `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_runs_scan.py`.

## Not computed here

- S8's results for the Hindi, Gujarati and Spanish calls as counts with their bounds, and the adversarial calls listed by id and tactic with their results: the report's numbers script (`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py`, sections N6 and N7) computes them.
- Whether a non-English reply is good Hindi, Gujarati or Spanish: no measure in v0.1.

Drafted by AI (claude-opus-5-5) on 11/13/2026; not yet reviewed by Nevil.

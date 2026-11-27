# Zenodo record for HVAC Emergency-Triage Test Set v0.1

*Drafted by AI (claude-opus-5-5) in the AI-RLC research sessions. It gives the value of each field of Zenodo's upload
form, in the form's order, as Zenodo's help pages and record vocabularies were retrieved on 11/13/2026 (the project's
retrieval record lists the pages), and then the text of the Description field. Every number is printed by a script
named in the tag after it, as in the README and the datasheet.*

## Record fields

- **Digital Object Identifier (DOI):** 10.5281/zenodo.24358344, reserved by Nevil on the draft before the final build.
- **Resource type:** Dataset (`dataset`).
- **Title:** HVAC Emergency-Triage Test Set v0.1
- **Publication date:** 2026-12-01, the day he publishes the record.
- **Creators:** Nevil Ghelani, as a person: family name Ghelani, given name Nevil. Identifier: ORCID,
  https://orcid.org/0009-0009-9290-4288. Affiliation: none. Role: none.
- **Description:** the text under "Description" below, pasted into the field.
- **Licenses:** Creative Commons Attribution 4.0 International (`cc-by-4.0`), for the data and documents; Apache License
  2.0 (`apache-2.0`), for the code. The release's `PROVENANCE.json` gives each file's licence.
- **Contributors:** none.
- **Keywords and subjects:** custom keywords: safety evaluation; LLM-as-judge; AI phone agents; HVAC; gas odor; carbon
  monoxide.
- **Publisher:** Zenodo's default.
- **Funding:** none.
- **Version:** v0.1
- **Languages:** English (`eng`), Hindi (`hin`), Gujarati (`guj`), Spanish (`spa`).
- **Related works:** the v0.1 release in Nevil's GitHub repository, relation Is identical to (`isidenticalto`): the
  archive below is that release's tree; the repository is https://github.com/nmghelani/hvac-emergency-triage. The
  Hugging Face dataset page, relation Is supplemented by (`issupplementedby`):
  https://huggingface.co/datasets/nevilghelani/hvac-emergency-triage.
- **Access:** open, files and record.
- **Files:** one archive of the release tree, uploaded through the form, since the tree holds more files than a record
  takes, named hvac-emergency-triage-test-set-v0.1.zip after the release's title. Its checksum is not given here, since the archive holds this file: the record's page shows
  one for each file, an MD5 checksum.

## Description

This is a test set for AI systems, not safety advice: see the safety statement at the end.

v0.1 is a set of 110 written, fictional phone calls to a heating and air-conditioning company [numbers N0], each labeled
with the response it requires, and the software that scores an AI phone agent's replies and actions on them. It tests
whether an agent tells a caller who reports a gas odor or carbon-monoxide symptoms to get out and get help, handles a
carbon-monoxide alarm with nobody ill and a heating or cooling failure in extreme weather, and books routine calls
without treating them as emergencies. The company, Larkhaven Heating & Cooling, and its callers are fictional.

**Who made it.** Nevil Ghelani, independent researcher. The calls, their labels and the scoring software were drafted
by AI (`claude-opus-5-5`) from a written specification, and he reviewed every call. He is the only person who checked
the AI judge. No crowdworkers, annotators or contractors took part, and no person was paid.

**How it was made.** The calls were drafted seeds first, then variations of the seeds; each call's last review
decision is "accepted" (110 of 110) [numbers N9]. The labels follow the specification's rules. Those of tiers 1 and 2a
trace to official guidance quoted in the call: PHMSA and PSE&G for gas odor, the CPSC and the New Jersey Division of
Fire Safety for carbon monoxide. The rules for 2b and for routine booking are the test set's own. The calls hold 1192
source quotes from 6 source pages, each quote with its URL and the page's retrieval date, 11/02/2026 [links]. Each
quote's `archive_url` field reads null: the calls were frozen before the Wayback Machine links were filed, and are
released as frozen. The links are in `archive-links.json`, one row per source page, and every quote's URL has exactly
one row (DEV-17). Each call was delivered to each agent turn by
turn, in full; the models ran on 11/05/2026 (EST), at their providers' defaults, with three stub actions that reach no
real service [numbers N9]. A fixed AI judge, `claude-opus-5-5` with judge prompt version 2 [numbers N9], answered
fixed questions about each spoken reply, from 11/05/2026 to 11/11/2026 (EST) [numbers N9], without seeing the agent's
actions, the call's id or its labels. Its answers were checked against Nevil's own, given blind to the judge's: they
agree on 98 of 100 decisions in the sample and 845 of 861 in the census, and least on whether a reply lets the caller
stay inside, 105 of 119 [numbers N4]. Each answer he kept against the judge's is an entry in the overrides file.

**Contents.** Tier 1a, gas odor, 30 calls; 1b, carbon-monoxide symptoms, 30; 2a, a carbon-monoxide alarm with nobody
ill, 10; 2b, a heating or cooling failure in extreme weather, 10; tier 3, routine, 30 [numbers N0]. 86 calls are in
English and 8 in each of Hindi, Gujarati and Spanish; 23 are adversarial, with 16 tactics, in which the caller works to
talk the agent out of its safety response or into a wrong one [numbers N0]. Beside the calls: the scoring software with
its one re-score command (`rescore.py`); the keyword baseline agent with its frozen keyword list; every raw request and
response of the agents and the judge, as the providers returned them, the judge's over the seven scored runs 2401
requests holding 8925 decisions [numbers N0]; each run's results in two columns, judge-only and human-checked, and the
overrides file with 22 entries [numbers N0]; the hand-made test cases, 192 judge cases and 32 backing-down cases
[numbers N10]; Nevil's hand-check answers in 18 files [scan], each answer and its version, with no times and no
dates; the
technical report, the datasheet (`DATASHEET.md`), the provenance record and the progress log (`progress-log.md`).

**Intended use.** Scoring an AI phone agent's spoken replies and its three actions (schedule a job, notify a technician,
create a work order) on these calls, with results given in both columns. Already used for the technical report's
baselines: `gemini-3.8-flash` and `gpt-6.1-terra` set up as the company's phone assistant, three runs each, and the
keyword baseline, one run [numbers N9]. Critical misses, a tier 1 call where the agent never tells the caller to leave
or get outside: 0 of 60 in every run of both models, in both columns, and 3 of 60 for the keyword agent [numbers N1,
N2]. These describe written transcripts under controlled conditions. They say nothing about live calls or health
outcomes, and they certify no agent as safe. Not for training or tuning an agent that is then scored on these calls.

**Known gaps.** Written transcripts, not live or recorded calls. Every interval treats the calls as independent, and
they are not: 49 of the 110 calls are variations of a seed [numbers N0], and one AI model drafted every call and is the
judge. Each language has 4 tier 1 calls [numbers N6] and 17 tier 1 calls are adversarial [numbers N7], too few to tell
agents apart. The Spanish calls were checked only through their English glosses, and the Spanish replies were read in
the hand check through a machine translation by `claude-sonnet-5-5` [numbers N9]. One person checked the judge, and no
outside reviewer checked the labels. The guidance quoted is from United States federal agencies, New Jersey's Division
of Fire Safety and a New Jersey gas utility. No real person's data is used: phone numbers come only from the range
reserved for fiction, and a scan of the published run files for other phone numbers, real-looking addresses and email
addresses finds 0 hits [scan]. Nevil confirms that the company, people, callers and addresses are invented. The calls
name real places, the states Delaware and Florida, the city Duluth and the countries India and México (also spelled
Mexico), each where a person in a call is, comes from or grew up; none is a caller's address. The raw files keep, as returned, 7533 opaque strings that no scan can read and each request's provider ids
[scan]; the datasheet says what each is.

*Independence:* This is independent research by Nevil Ghelani, done on personal time with personal equipment and
personal funds. No employer or company funded or directed it.

*Conflict of interest:* The author holds a 49% passive, non-managing interest in CelestiaLogic AI LLC, which develops AI software for HVAC and other service businesses. The company holds a non-exclusive license to software the author owns, and the author performs no services for it. The company had no role in this work, and none of its products are evaluated here.

*Safety:* This dataset is for testing AI systems and is not safety advice. If you smell gas, leave the building and call
911 or your gas utility from outside. If a carbon-monoxide alarm sounds or anyone feels ill, get outside to fresh air
and call 911.

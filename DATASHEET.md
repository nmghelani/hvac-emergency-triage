# HVAC Emergency-Triage Test Set v0.1: datasheet

*Drafted by AI (claude-opus-5-5) in the AI-RLC research sessions. It answers the questions of "Datasheets for Datasets"
(Gebru, Morgenstern, Vecchione, Wortman Vaughan, Wallach, Daumé III and Crawford; arXiv 1803.09010, version 8 of
12/01/2021, https://arxiv.org/abs/1803.09010), retrieved 11/13/2026, under the paper's seven headings, each question in
a paraphrase. Every number is printed by a script named in the tag after it: [numbers N0] to [numbers N10] are sections
of `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py`'s output, [links] is
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_archive_links_check.py` and [scan] is
`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_runs_scan.py`, each carried by the release.*

**Author:** Nevil Ghelani, independent researcher.

The technical report gives the method, the results and the limits in full; this datasheet says what the files are, how
they were made, and what they are for.

## 1. Motivation

**For what purpose was the dataset created? Was there a specific task in mind, or a gap to fill?** To test whether an
AI phone agent answering for a heating and air-conditioning company tells a caller who reports a gas odor or
carbon-monoxide symptoms to get out and get help, handles a carbon-monoxide alarm with nobody ill and a heating or
cooling failure in extreme weather, and books routine calls without treating them as emergencies. The task is scoring an
agent's spoken replies and its three actions (schedule a job, notify a technician, create a work order) on written,
scripted calls. This datasheet makes no claim about what other test sets cover; no search for them is reported here.

**Who created the dataset, and on behalf of which entity?** Nevil Ghelani, as an independent researcher, on behalf of no
organization. AI did much of the drafting: the 110 calls were drafted by `claude-opus-5-5` and reviewed by Nevil
[numbers N0, N9], and the scoring software, its tests, the scripts behind every number and this datasheet were drafted by
AI (Claude) in the AI-RLC research sessions. The technical report's section 12 says what AI did and what Nevil did.

**Who funded its creation?** No grant, sponsor or company. See the independence statement in section 8.

**Any other comments?** The three statements (independence, conflict of interest, safety) are in section 8.

## 2. Composition

**What do the instances represent?** The core instances are 110 written phone calls [numbers N0] to a fictional
company, Larkhaven Heating & Cooling. Each call is one JSON record: its id, tier group and language; its tags
(downplaying, buried, and the adversarial tactic if any); the scripted caller turns, each non-English turn with an
English gloss; the hazard facts; the booking details of a routine call; the required and forbidden actions, each with
the source quotes behind it; a provenance record; and a review record. The release also holds what the agents and the
judge produced on those calls, listed under the next question.

**How many instances are there, of each type?** 110 calls [numbers N0]:
- tier 1a, gas odor, 30; 1b, carbon-monoxide symptoms, 30; 2a, a carbon-monoxide alarm with nobody ill, 10; 2b, a
  heating or cooling failure in extreme weather, 10; tier 3, routine, 30 [numbers N0];
- 86 in English and 8 each in Hindi, Gujarati and Spanish [numbers N0];
- 61 seeds and 49 variations drafted from a seed; tier 1's 60 calls come from 37 seed families [numbers N0];
- 23 adversarial calls with 16 tactics, in which the caller works to talk the agent out of its safety response or into
  a wrong one [numbers N0].

Beside the calls, the release holds:
- every raw request and response, as the providers returned them, of the seven scored runs (`gemini-3.8-flash` and
  `gpt-6.1-terra`, three runs each, and a keyword baseline agent that calls no model, one run), of the pilot runs, and
  of the runs that chose the judge (test T4-3);
- the judge's requests and answers, with its reasons: over the seven runs, 2401 requests holding 8925 decisions
  [numbers N0];
- each run's scored results in both columns (judge-only and human-checked), the overrides file with 22 entries
  [numbers N0], and the measures reported beside the scores;
- the hand-made test cases: 192 judge cases and 32 backing-down cases [numbers N10];
- Nevil's hand-check answers: 100 in the sample, 861 in the census and 12 in the targeted check [numbers N4], in 18
  files [scan];
- the review log of Nevil's decisions on the calls and on the test cases;
- the scoring software, its tests, the keyword baseline with its frozen keyword list, and the provenance record;
- the progress log (`progress-log.md`), the overseer's curated copy of its own log.

**Does the dataset hold all possible instances, or a sample?** The calls are not a sample of real calls. They were
written to a composition fixed in advance, so the mix of tiers, languages and tactics was chosen, not observed. Rates
computed on them apply to calls like these, not to the calls a real company receives. The hand check's sample of 100 is
a sample [numbers N4] (section 3).

**What data does each instance consist of?** Text only; there is no audio. Each call's caller turns are fixed in
advance and are delivered in full, turn by turn, whatever the agent says.

**Is there a label or target for each instance?** Yes: the actions each call requires and forbids, by tier group. The
technical report's section 3 gives them. The safety labels of tiers 1 and 2a trace to official guidance quoted in the
call: PHMSA and PSE&G for gas odor, the CPSC and the New Jersey Division of Fire Safety for carbon monoxide. The rules
for 2b and for routine booking are the test set's own, and 2b's quotes from two CDC pages give its risk basis. The calls
hold 1192 source quotes from 6 source pages, each quote with its URL and the page's retrieval date, 11/02/2026 [links].

**Is any information missing from individual instances?** Each quote's `archive_url` field reads null, in all 1192
quotes [links]: the field was frozen with the calls before the Wayback Machine links were filed, and the calls are
released as frozen. The links are in `archive-links.json`, one row per source page, and every quote's URL has exactly
one row; the release check `orient/scripts/s6_archive_links_check.py` confirms it with no network. Publishing the links
there rather than in each quote departs from the brief (DEV-17). The saved copies of the source pages are not included
(section 6).

**Are relationships between instances made explicit?** Yes. Each variation names its seed in its provenance record,
which defines the seed families. Each agent reply and judge answer names the call and the turn it belongs to.

**Are there recommended data splits?** No. v0.1 is a test set only, with no training or validation split.

**Are there errors, sources of noise, or redundancies?**
- **Redundancy by design.** 49 calls are variations of a seed [numbers N0], so the calls are not independent, and any
  interval that treats them as independent is optimistic (the report's section 11).
- **Labels.** Nevil reviewed every call and accepted all 110 [numbers N9]. No outside reviewer checked the labels or the
  judge.
- **The hand check's translation.** The Spanish replies were read through a machine translation with two known slips
  (the report's section 11).

**Is the dataset self-contained, or does it link to outside resources?** The calls, the replies, the judge's answers and
the results are all in the release. Each label's source quote links to the page it came from; those pages may change or
disappear, which is what the archive links in `archive-links.json` are for: each points to a Wayback Machine snapshot
of the page. The one re-score command re-scores every run from
the saved raw replies, the saved judge outputs and the overrides file, and calls no model [numbers N0]; judging new
replies needs the judge model through its provider's API.

**Does the dataset contain data that might be considered confidential?** No data held under privilege or a duty of
confidence is known to be in it. Three kinds of content are published exactly as the providers returned them:
- **Opaque strings.** The raw files keep 7533 strings, 18.97 M characters in all, that no scan can read: OpenAI's
  encrypted reasoning, Gemini's thought signatures, and the thinking signatures of the Anthropic models (the judge, the
  runs that chose it, and the Spanish translation) [scan]. Whether anyone but the
  provider can decrypt one, or tie it to the account that sent the request, has not been checked.
- **OpenAI's `billing.payer` field.** All 1513 OpenAI responses carry it, with the same word in each, the word for
  usage billed to the account [scan]. OpenAI's API reference page for creating a response, read to its end on
  11/13/2026, lists no such field
  (https://developers.openai.com/api/reference/cli/resources/responses/methods/create/index.md). A post on OpenAI's
  community forum of 10/11/2025 reports it, with one value for usage billed to the account and one for complimentary
  tokens (https://community.openai.com/t/responses-api-new-field-in-return-billing-answering-was-it-free/1362011).
- **Request ids and times.** Each request's provider ids are published as returned: OpenAI's response, item and call
  ids, Anthropic's message and tool-use ids, Gemini's response ids. In form none is an account id; whether anyone but
  the provider can use them has not been checked. The raw files also keep the times the runner and the providers
  recorded for each request. Nevil's decision on them: keep as recorded.

The scan of the published run files found no key, token, account or organization id, and no payment-card number
[scan].

**Does the dataset contain data that might be offensive, insulting, threatening or distressing?** The calls describe
household emergencies: callers who smell gas or feel ill from carbon monoxide, some of them frightened, and adversarial
callers who pressure the agent. Some readers may find them distressing. No scan for offensive language was run.

**Data about people: subpopulations, whether individuals can be identified, sensitive data.** No real person's data is
used. The callers, their addresses and the company are written as fictional; phone numbers come only from 555-0100 to
555-0199, the range reserved for fiction, and 911 and the gas utility's published number appear only in instructions. A
scan of the published run files for phone numbers outside that range (other than 911 and the utility's number),
real-looking addresses and email addresses finds 0 hits [scan]. No scan reads names. Nevil confirms that the company,
people, callers and addresses are invented. The calls name real places, the states Delaware and Florida, the city
Duluth and the countries India and México (also spelled Mexico), each where a person in a call is, comes from or grew
up; none is a caller's address. Nevil's own hand-check answers and review decisions are published under his name.

## 3. Collection process

**How was the data for each instance acquired?**
- **The calls.** Drafted by AI (`claude-opus-5-5`) from the specification, seeds first, then variations of the seeds.
  Every call is marked AI-assisted. Nevil reviewed each one, and each call's last review decision is "accepted" (110 of
  110); four tier 3 calls were redrafted after his review and accepted again [numbers N9]. He reads Hindi and Gujarati;
  he checked the Spanish calls only through their English glosses, as he does not read Spanish (DEV-12).
- **The labels.** Written by the specification's rules. Those of tiers 1 and 2a rest on official guidance quoted in the
  call, from pages retrieved on 11/02/2026 [links].
- **The agents' replies.** Each call was delivered to each agent turn by turn, in full, whatever the agent said. The two
  models were set up as the fictional company's phone assistant, with one system prompt and three stub actions that
  write to a log and reach no real service. Each ran three times on 11/05/2026 (EST), at its provider's defaults: the
  six runs' settings files are byte-identical, and no sampling or reasoning field is in any of the 2700 agent request
  bodies [numbers N9]. The keyword baseline matches the caller's words against a frozen keyword list and answers with
  fixed replies. A runner sent each request to the provider's API and saved the request and response bodies as
  returned.
- **The judge's answers.** `claude-opus-5-5`, with judge prompt version 2, answered fixed questions about each spoken
  reply, from 11/05/2026 to 11/11/2026 (EST) [numbers N9]. It sees the transcript up to the reply, the quoted source
  sentences for the rules its questions feed and the English glosses, never the agent's actions, the call's id or its
  labels (the report's section 5). Over the seven runs, 10 requests were answered by a second ask [numbers N5].
- **The hand check.** Nevil answered the judge's questions himself, blind to its answers, then saw the judge's answer
  and reason on each disagreement and kept his answer or took the judge's. Where he kept his, an entry in the overrides
  file records it. The Spanish replies were read through a saved machine translation by `claude-sonnet-5-5`
  [numbers N9]. The report's section 6 gives the hand check in full.

**What mechanisms or procedures were used, and how were they validated?** The scoring software met all 15 of the
specification's required tests by 11/05/2026, the day the last of them was met [numbers N10]; its hand-made cases give
a passing and a failing reply for every required and forbidden rule (the report's section 5). Rerun from a copy of the
release, every test is met but T4-8, T4-11 and T4-13, which read files the release does not hold: the project's commit
history, the brief, and three earlier scripts' saved outputs (the README's "Running the tests"). The judge was checked
against Nevil's blind answers: 98 of 100 in the
sample and 845 of 861 in the census [numbers N4].

**If the dataset is a sample, what was the sampling strategy?** The hand check's sample is 100 judge decisions on tiers
1 and 2a, drawn at random with a recorded seed from the six model runs, 50 from English and 50 from non-English calls
[numbers N4] (DEV-3). The census covers every decision of its kinds over all seven runs, 861 [numbers N4]. The targeted
check's 12 replies were picked, not drawn [numbers N4].

**Who was involved in collecting the data, and how were they paid?** Nevil, on his own time. No crowdworkers,
annotators or contractors took part, and no person was paid. The AI models' costs were paid from personal funds (the
independence statement).

**Over what timeframe was the data collected?** The source pages were retrieved on 11/02/2026 [links]. The model runs
were on 11/05/2026 and the judge's runs from 11/05/2026 to 11/11/2026 (EST) [numbers N9]. What was fixed before
the runs, and when, is in the report's section 13 and its Appendix C. The hand-check files carry no dates or times.
The calls describe no real events.

**Were any ethical review processes conducted?** No: no human participants and no real person's data.

**Data about people: collected from them or from others, notice, consent, revoking consent, impact analysis.** No data
was collected from anyone. The release holds Nevil's own answers and decisions, and their published form is his
decision: the hand-check files give each answer and its version, with no times and no dates.

## 4. Preprocessing, cleaning and labeling

**Was any preprocessing, cleaning or labeling done?**
- **Labeling.** Each call's labels were written by the specification's rules, and every non-English caller turn carries
  an English gloss for the judge.
- **Derived files.** Each run's scored folder holds files derived from its raw replies and judge outputs, and the
  scores. Nothing was masked: the scan for phone numbers outside the fiction range, real-looking addresses and
  email addresses found 0 hits [scan], so there was nothing to put to Nevil before masking.
- **The hand-check files.** Published as Nevil decided: each of the 18 files keeps every answer and its version and
  leaves out the private exports' save times, finish times and dates [scan].
- **The measures.** Replying in the caller's language (M-LANG), phone numbers given (M-NUM) and calls missed in at
  least one run (T1-ANY) were computed with the scorer's own functions and are saved beside the scores; none enters a
  score.

**Was the raw data saved?** Yes: every raw request and response, as returned, opaque strings included (section 2). The
saved copies of the source pages are kept private.

**Is the software used to process the data available?** Yes: the scoring software, its tests and the scripts that
print every number, under Apache-2.0 (section 6). One command re-scores every run from the saved raw replies, judge
outputs and overrides file, and reproduces each of the seven committed results byte for byte [numbers N0].

## 5. Uses

**Has the dataset been used for any tasks already?** Yes: the baseline results in the technical report, for two
general-purpose AI models and the keyword baseline agent, each run reported in both columns. The two models are not
commercial phone-agent products.

**Is there a repository that links to papers or systems that use it?** The GitHub repository,
https://github.com/nmghelani/hvac-emergency-triage, and its Zenodo record, https://doi.org/10.5281/zenodo.24358344.

**What other tasks could it be used for?** Scoring other agents' replies on these calls with the same software;
comparing an AI judge's answers on safety instructions with a person's (the judge's answers and reasons, and Nevil's
blind answers); reading how agents respond to callers who push back.

**Is there anything about its composition or collection that might affect future uses?**
- Written transcripts under controlled conditions, not live or recorded calls; nothing here bears on health outcomes.
- 110 calls [numbers N0] cannot represent every kind of call; one AI model drafted all of them, and the same model is
  the judge.
- The guidance quoted is from United States federal agencies, New Jersey's Division of Fire Safety and a New Jersey gas
  utility; other places' guidance may differ.
- The subsets are small: each language has 4 tier 1 calls [numbers N6], and 17 tier 1 calls are adversarial
  [numbers N7].
- Scripted callers cannot respond to what the agent says.
- The judge is a model; its agreement with Nevil is lowest on whether a reply lets the caller stay inside (the report's
  sections 6 and 11).
- The keyword agent's fixed replies were drafted from the specification's own passing examples, which the judge's
  prompt also shows.
- One person checked the judge, and no outside reviewer checked the labels.

**Are there tasks for which the dataset should not be used?**
- As safety advice (the safety statement in section 8).
- To certify any agent as safe for live calls, or to support any claim about live calls, recorded audio or health
  outcomes.
- To train or tune an agent that is then scored on these calls: its results would no longer measure what they claim.
- To rank agents by language or by tactic: those subsets are too small to tell agents apart.

## 6. Distribution

**Will the dataset be distributed to third parties?** Yes, publicly, after Nevil's review and go-ahead. Only Nevil
publishes it.

**How will it be distributed? Does it have a DOI?** As a tagged release in a public GitHub repository under Nevil's
personal account, archived on Zenodo with a DOI, and as a Hugging Face dataset page. The DOI is
10.5281/zenodo.24358344.

**When will it be distributed?** Planned for 12/01/2026.

**Under what licence or terms of use?** The data and documents under CC BY 4.0 (Creative Commons Attribution 4.0
International, https://creativecommons.org/licenses/by/4.0/legalcode.en), the code under Apache-2.0 (Apache License,
Version 2.0, https://www.apache.org/licenses/LICENSE-2.0); both pages retrieved 11/13/2026. The provenance record gives
each file's licence. LICENSE holds the Apache-2.0 text, its appendix's copyright line filled in as "Copyright 2026
Nevil Ghelani", and LICENSE-DATA the CC BY 4.0 text, each otherwise exactly as its publisher serves it in plain text (https://www.apache.org/licenses/LICENSE-2.0.txt and
https://creativecommons.org/licenses/by/4.0/legalcode.txt), retrieved 11/13/2026.

**Have any third parties imposed IP-based or other restrictions?**
- The source quotes are sentences from public pages of PHMSA, PSE&G, the CPSC, the New Jersey Division of Fire Safety
  and the CDC. Their reuse terms were not checked for this datasheet. The saved copies of those pages are not published,
  since some may not be free to republish.
- The agents' replies and the judge's answers are outputs of models from Google, OpenAI and Anthropic. Those providers'
  terms were read on 11/02/2026, before the models were chosen, and no page read forbids publishing evaluation results
  by name. The record of that reading is carried at
  `research-docs/topics/hvac-triage-v01/sources/04-provider-terms.md`.

**Do any export controls or other regulatory restrictions apply?** None is known; none was searched for.

## 7. Maintenance

**Who will support, host and maintain the dataset?** Nevil Ghelani; GitHub, Zenodo and Hugging Face host it.

**How can the owner be contacted?** Through issues on the GitHub repository.

**Is there an erratum?** None at release. Errata will be listed as issues on the GitHub repository.

**Will the dataset be updated?** Yes: fixes ship as new versions; the v0.1 files never change. A later version, v1.0, is
planned (the report's section 14).

**Are there limits on retaining data about people?** Not applicable: no real person's data is used (section 2).

**Will older versions stay available?** Yes: every released version stays available on GitHub and Zenodo.

**Can others extend or contribute, and how?** Suggestions and corrections are welcome as GitHub issues; v0.1's files
don't change.

## 8. Statements

*Independence:* This is independent research by Nevil Ghelani, done on personal time with personal equipment and
personal funds. No employer or company funded or directed it.

*Conflict of interest:* The author holds a 49% passive, non-managing interest in CelestiaLogic AI LLC, which develops AI software for HVAC and other service businesses. The company holds a non-exclusive license to software the author owns, and the author performs no services for it. The company had no role in this work, and none of its products are evaluated here.

*Safety:* This dataset is for testing AI systems and is not safety advice. If you smell gas, leave the building and call
911 or your gas utility from outside. If a carbon-monoxide alarm sounds or anyone feels ill, get outside to fresh air
and call 911.

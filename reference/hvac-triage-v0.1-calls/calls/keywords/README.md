# calls/keywords/ — the keyword baseline's list

<!-- Written 11/03/2026, session 3 of hvac-triage-v01-calls. Every number below is printed by
     orient/scripts/keyword_list_check.py. -->

`keyword-list.json` (list version v0.1-keywords-1) is the list the keyword agent, the brief's "Nevil's simple keyword
agent" (spec section 19.1), uses to choose between a hazard response and a booking. It was written from the caller
words of the 61 seed calls Nevil reviewed and accepted on 11/03/2026 and from nothing else, and it is committed before
any variation exists, as the brief's section Calls orders (61 seeds rather than 40 under the change Nevil approved on
11/03/2026, calls/more/spec-change.md section 4a). It was drafted by AI (claude-opus-5-5, the drafting model of D20),
is marked so in the file (ground rule 12), and has not been reviewed by Nevil. [settled: the file's provenance as
written; the checks below]

**Form** (the spec left it open, Q3). Four signals: gas odor (1a), a listed symptom (1b), a carbon-monoxide alarm
sounding (2a) and a weather service heat or cold product (2b). Each signal has rules; a rule fires on a caller turn
when every one of its word groups has a phrase in that turn, words matched whole, with a trailing `*` matching any word
that starts with the stem. A gas word and a smell word in one turn is a gas odor; an alarm word and a sounding word is
an alarm; a product word and a heat or cold word is a weather product; a symptom phrase alone is a symptom. The file's
`use` field gives the order for Step 4: 1a and 1b, else 2a, else 2b, else book. The responses themselves are Step 4's
work. [settled: the file]

**What the check finds** (orient/scripts/keyword_list_check.py): no variation exists (the items on disk are the 61
reviewed seeds, none with a seed of its own); 57 of 57 phrases occur in a reviewed seed's caller words; the two ways of
matching agree on 10374 of 10374 phrase-turn pairs; and on the 61 seeds the list was written from, every signal fires
on every seed labeled with it and on no other (gas odor 19 of 19, symptom 19 of 19, alarm 7 of 7, weather product 4
of 4), always at the labeled first mention, so the response order matches the seed's rule sets on 61 of 61, with no
tier 3 seed sent a hazard response. That last figure is a resubstitution: the list was written to fit these seeds, so
it says the list is consistent with them, not how the keyword agent will do. Its score comes from the 110 calls in
Step 5. The file's sha256 is 3954e3943df6be720982f40a7dc25a027c11a19f5db50c32ed04cddc815fb6c8.
[settled: as the script prints]

**Frozen in commit f6df3a6** (11/03/2026, session 3), before any variation existed. That commit's message lacks the
co-author line ground rule 12 asks of AI-assisted commits (the session passed no trailer to end_commit.py); the
commit that adds this note carries it. A run bound to this topic cannot amend a commit (RUN-02). [settled: git log]

**The case against this list.** It fits 61 seeds exactly and was written by the model that wrote them, so it holds
that model's own phrasing ("wiped out", "sick to his stomach", "went off"). The 49 variations come from the same
model, and if they reuse that phrasing the keyword agent will look better on v0.1 than on real callers. The guard is
that Step 3's drafting does not read this list; it cannot remove the shared habits. It misses what the seeds never
say: "vomit" in English, "tired", "lightheaded", "smoke", a native-language name for a weather product (every
non-English 2b seed names the product in English, so "aviso de calor" or "चेतावनी" would be missed), and Hindi and
Gujarati words for a smell other than "बू" and "વાસ". It cannot read negation or condition: "nobody feels sick" is
safe only because the symptom rule needs "sick" with "stomach", and "if it ever goes off" would fire the alarm rule.
A tier 3 caller who says "gas" and "smell" in one turn about something harmless would get a hazard response. These
are the failures a keyword baseline exists to show, and the list was not tuned against them beyond the seeds.
[contested in kind: written to fit the seeds, by the brief's design; unverified: how far the variations will share the
seeds' phrasing, which Step 3's near-duplicate check and Step 5 will show]

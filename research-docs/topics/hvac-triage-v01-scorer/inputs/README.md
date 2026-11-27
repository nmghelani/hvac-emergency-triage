# inputs/ — the scorer's inputs from other topics

<!-- Written 11/04/2026, Orient session 1 of hvac-triage-v01-scorer. -->

`spec/` holds hand copies of nine files from hvac-triage-v01's accepted specification,
`research-docs/topics/hvac-triage-v01/attack/spec/`: rules-1a-1b.json, rules-2a-2b-3.json, actions.json,
business.json, item.schema.json and fixture-v01-{1a,2a,2b,3}-000.json. They were made with the Read and Write tools,
because a run bound to this topic may not read another topic's folder from a command (rule RUN-01). Nothing in them was
changed. rules-part3.json is not copied yet (T1-ANY, M-LANG, M-NUM and IW-13 to IW-17; a later session needs it).

`orient/scripts/spec_inputs.py` prints each copy's SHA-256. The item schema's hash equals the schema_sha256 in
hvac-triage-v01-calls' calls/manifest.json, and the overseer compared all nine copies with the originals and found them
byte-identical (reference/hvac-triage-overseer-notes.md, note 18; questions.md Q10). [settled]

The 110 calls are not copied here. They are read from the overseer's copy, reference/hvac-triage-v0.1-calls/ (commit
ae0ef12, Nevil's answer to ask 001), through `scorer/hvac_scorer/calls.py`, which checks every item file against the
copy's manifest.json and the set hash 4cc94ae6... before use and never writes there (orient/scripts/calls_inputs.py).
[settled: as that script prints]

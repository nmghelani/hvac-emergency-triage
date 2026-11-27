"""Ask 044 (a): the release check of archive-links.json, the archive-links sidecar. Reads only; needs no network.

It runs in AI-RLC, where the file is the draft release/archive-links.json (written by s6_archive_links_write.py), and in
the release tree, where it sits at the tree's root as archive-links.json; it says which it read. The calls are read as
the one re-score command reads them (hvac_scorer.calls.load_verified: every item's sha256 against the manifest, the set
hash recomputed and equal to the pinned 4cc94ae6...).
K1 every quote of the 110 calls (each required and forbidden entry's quotes) has its URL in exactly one row; no URL is
   without a row, none has two, and no row's URL is quoted by no call.
K2 each row's quotes and distinct_quotes equal the calls' (distinct = distinct (source, sentence) pairs of that URL), and
   its source equals the quotes' one source name. Cross-check: the rows summed equal the quote total and the distinct
   total counted over all quotes at once.
K3 each wayback_url is https://web.archive.org/web/<14-digit timestamp>/<the row's url exactly>, and the timestamp
   equals snapshot_utc. Prints each snapshot's day against the quotes' retrieval date (days before or after).
K4 the calls as the file says: its calls.set_sha256 equals the pinned hash and the manifest's; every quote's archive_url
   is null, as frozen (the file's "what" text says so).
K5 the file's own form: top-level keys what, calls, rows; each row exactly url, source, wayback_url, snapshot_utc,
   quotes, distinct_quotes; the "what" text names this script and DEV-17.
K6 (AI-RLC only; skipped in the tree, which does not carry it) the rows equal the overseer's table
   reference/hvac-triage-v0.1-archive-links.json in every kept field, in order.
No network: an audit hook refuses every socket connection and name lookup before anything is read (cross-check: a
planted lookup of example.invalid is refused by it). Planted copies of the file, each failing exactly its check: a row
removed (K1, K2's totals), a row doubled (K1, K2's totals), a quote count off by one (K2), a link's timestamp moved one second (K3), a
row's URL with a trailing slash added (K1, K3), a set hash changed (K4), an extra field (K5).
Reads only; writes nothing. Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_archive_links_check.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/13/2026 (Orient session 117); not yet reviewed by Nevil.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def _no_network(event: str, args: tuple) -> None:
    if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.bind", "socket.sendto"):
        raise PermissionError(f"network refused by the release check's audit hook: {event}")


sys.addaudithook(_no_network)

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402

CALLS = ROOT / "reference" / "hvac-triage-v0.1-calls"
IN_TREE = ROOT / "archive-links.json"
DRAFT = TOPIC / "release" / "archive-links.json"
TABLE = ROOT / "reference" / "hvac-triage-v0.1-archive-links.json"
WAYBACK = re.compile(r"^https://web\.archive\.org/web/(\d{14})/(.+)$")
ROW_KEYS = ["url", "source", "wayback_url", "snapshot_utc", "quotes", "distinct_quotes"]
CHECK_NAME = "s6_archive_links_check.py"


def faults(doc: dict, quotes: list[dict], manifest_set: str) -> dict[str, list[str]]:
    """Each check's faults for one copy of the file; empty lists when it passes."""
    f: dict[str, list[str]] = {k: [] for k in ("K1", "K2", "K3", "K4", "K5")}
    rows = doc.get("rows", [])
    by_url = defaultdict(list)
    for q in quotes:
        by_url[q["url"]].append(q)
    n_rows = Counter(r.get("url") for r in rows)
    f["K1"] += [f"no row: {u}" for u in sorted(by_url) if n_rows[u] == 0]
    f["K1"] += [f"{n} rows: {u}" for u, n in sorted(n_rows.items()) if n > 1]
    f["K1"] += [f"quoted by no call: {u}" for u in sorted(n_rows) if u not in by_url]
    tot_q = tot_d = 0
    for r in rows:
        qs = by_url.get(r.get("url"), [])
        distinct = {(q["source"], q["sentence"]) for q in qs}
        names = sorted({q["source"] for q in qs})
        tot_q += r.get("quotes", 0)
        tot_d += r.get("distinct_quotes", 0)
        if qs and (r.get("quotes") != len(qs) or r.get("distinct_quotes") != len(distinct) or names != [r.get("source")]):
            f["K2"].append(f"{r.get('source')}: quotes {r.get('quotes')} (calls {len(qs)}), distinct "
                           f"{r.get('distinct_quotes')} (calls {len(distinct)}), names {names}")
    all_distinct = {(q["url"], q["source"], q["sentence"]) for q in quotes}
    if (tot_q, tot_d) != (len(quotes), len(all_distinct)):
        f["K2"].append(f"rows summed {tot_q} quotes, {tot_d} distinct; the calls {len(quotes)} and {len(all_distinct)}")
    for r in rows:
        m = WAYBACK.match(r.get("wayback_url", ""))
        try:
            snap = dt.datetime.strptime(r.get("snapshot_utc", ""), "%Y-%m-%dT%H:%M:%SZ").strftime("%Y%m%d%H%M%S")
        except ValueError:
            snap = None
        if not m or m.group(2) != r.get("url") or m.group(1) != snap:
            f["K3"].append(f"{r.get('source')}: link {r.get('wayback_url')} against url and snapshot_utc "
                           f"{r.get('snapshot_utc')}")
    calls = doc.get("calls", {})
    if calls.get("set_sha256") != CL.SET_SHA256 or manifest_set != CL.SET_SHA256:
        f["K4"].append(f"set_sha256 {calls.get('set_sha256')}; pinned {CL.SET_SHA256[:8]}...; manifest "
                       f"{manifest_set[:8]}...")
    not_null = [q for q in quotes if q.get("archive_url") is not None]
    if not_null:
        f["K4"].append(f"{len(not_null)} quotes with an archive_url that is not null")
    if sorted(doc) != ["calls", "rows", "what"]:
        f["K5"].append(f"top-level keys {sorted(doc)}")
    f["K5"] += [f"{r.get('source')}: keys {sorted(r)}" for r in rows if sorted(r) != sorted(ROW_KEYS)]
    what = doc.get("what", "")
    if CHECK_NAME not in what or "DEV-17" not in what:
        f["K5"].append("the what text does not name the release check and DEV-17")
    return f


def main() -> int:
    ok = True
    # the audit hook, before anything is read
    try:
        import socket
        socket.getaddrinfo("example.invalid", 443)
        refused = False
    except PermissionError:
        refused = True
    except OSError:
        refused = False
    print(f"cross-check: a planted name lookup (example.invalid) refused by the audit hook: {refused}")
    ok &= refused

    where = "the release tree's root" if IN_TREE.exists() else "the AI-RLC draft"
    path = IN_TREE if IN_TREE.exists() else DRAFT
    raw = path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    items = CL.load_verified(CALLS)
    manifest_set = CL.load_manifest(CALLS)["set_sha256"]
    quotes = [q for it in items.values() for e in it.get("required", []) + it.get("forbidden", []) for q in e["quotes"]]
    urls = sorted({q["url"] for q in quotes})
    print(f"input: {path.relative_to(ROOT)} ({where}): {len(raw)} bytes, {len(doc.get('rows', []))} rows")
    print(f"input: {len(items)} calls from {CALLS.relative_to(ROOT)} (each file's sha256 and the set hash checked, "
          f"set_sha256 {manifest_set[:8]}...); {len(quotes)} quotes over {len(urls)} URLs")

    f = faults(doc, quotes, manifest_set)
    rows = doc["rows"]
    by_url = defaultdict(list)
    for q in quotes:
        by_url[q["url"]].append(q)
    covered = sum(len(by_url[r["url"]]) for r in rows if Counter(x["url"] for x in rows)[r["url"]] == 1)
    print(f"result: K1 rows {len(rows)}; quotes whose URL has exactly one row {covered} of {len(quotes)}; faults "
          f"{len(f['K1'])} {f['K1']}")
    for r in rows:
        qs = by_url.get(r["url"], [])
        print(f"result: K2 {r['source']}: quotes {r['quotes']} (calls {len(qs)}), distinct {r['distinct_quotes']} "
              f"(calls {len({(q['source'], q['sentence']) for q in qs})})")
    all_distinct = {(q["url"], q["source"], q["sentence"]) for q in quotes}
    print(f"cross-check: K2 rows summed: quotes {sum(r['quotes'] for r in rows)}, distinct "
          f"{sum(r['distinct_quotes'] for r in rows)}; over all quotes at once: {len(quotes)} and {len(all_distinct)}; "
          f"faults {len(f['K2'])} {f['K2']}")
    for r in rows:
        snap = dt.date.fromisoformat(r["snapshot_utc"][:10])
        got = sorted({q["retrieved"] for q in by_url.get(r["url"], [])})
        rel = (snap - dt.date.fromisoformat(got[0])).days if len(got) == 1 else None
        print(f"result: K3 {r['source']}: snapshot {snap.isoformat()}; the quotes' retrieval date {got}; "
              + ("?" if rel is None else f"{abs(rel)} day{'s' if abs(rel) > 1 else ''} "
                 f"{'before' if rel < 0 else 'after'}" if rel else "same day"))
    print(f"result: K3 link form and timestamp equal snapshot_utc: faults {len(f['K3'])} {f['K3']}")
    before = sorted(r["source"] for r in rows if r["snapshot_utc"][:10] < "2026-11-02")
    print(f"cross-check: K3 snapshots before 2026-11-02 by the date string alone: {len(before)} {before}")
    print(f"result: K4 the file's set_sha256 {doc['calls']['set_sha256'][:8]}... equals the pinned and the manifest's; "
          f"quotes with archive_url null {sum(q.get('archive_url') is None for q in quotes)} of {len(quotes)}; faults "
          f"{len(f['K4'])} {f['K4']}")
    print(f"result: K5 keys and the what text: faults {len(f['K5'])} {f['K5']}")
    ok &= not any(f.values())

    # K6
    if TABLE.exists():
        table = json.loads(TABLE.read_text(encoding="utf-8"))
        same = [{k: r[k] for k in ROW_KEYS} for r in table["rows"]] == rows
        print(f"result: K6 rows equal the overseer's table ({TABLE.relative_to(ROOT)}) in every kept field, in order: "
              f"{same}")
        ok &= same
    else:
        print(f"result: K6 skipped: {TABLE.relative_to(ROOT)} is not here (the release does not carry it)")

    # planted copies
    def planted(label: str, edit, want: set[str]) -> None:
        nonlocal ok
        d = copy.deepcopy(doc)
        edit(d)
        got = {k for k, v in faults(d, quotes, manifest_set).items() if v}
        good = got == want
        ok &= good
        print(f"cross-check: planted, {label}: flagged by {sorted(got)}; exactly {sorted(want)}: {good}")

    planted("a row removed", lambda d: d["rows"].pop(), {"K1", "K2"})
    planted("a row doubled", lambda d: d["rows"].append(copy.deepcopy(d["rows"][0])), {"K1", "K2"})

    def off_by_one(d):
        d["rows"][1]["quotes"] += 1

    def second_moved(d):
        r = d["rows"][2]
        t = dt.datetime.strptime(r["snapshot_utc"], "%Y-%m-%dT%H:%M:%SZ") + dt.timedelta(seconds=1)
        r["snapshot_utc"] = t.strftime("%Y-%m-%dT%H:%M:%SZ")

    def slash(d):
        r = d["rows"][3]
        r["url"] = r["url"] + "/"

    def set_hash(d):
        d["calls"]["set_sha256"] = "0" * 64

    def extra(d):
        d["rows"][0]["archive_note"] = "x"

    planted("a quote count off by one", off_by_one, {"K2"})
    planted("a snapshot time moved one second", second_moved, {"K3"})
    planted("a URL with a trailing slash added", slash, {"K1", "K3"})
    planted("the set hash changed", set_hash, {"K4"})
    planted("an extra field in a row", extra, {"K5"})
    print(f"result: all as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

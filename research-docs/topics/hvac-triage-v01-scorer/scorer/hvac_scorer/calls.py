"""Reading the 110 calls of the HVAC test set v0.1, each file checked against the manifest before use.

The calls are the overseer's copy in reference/hvac-triage-v0.1-calls/ (Nevil's answer to this topic's ask 001,
overseer note 18): manifest.json and every file it names, at the manifest's own path with the topic prefix
research-docs/topics/hvac-triage-v01-calls/ removed. Nothing here writes to that folder.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

PREFIX = "research-docs/topics/hvac-triage-v01-calls/"
SET_SHA256 = "4cc94ae610bd20671fd07b4e772191e9062b36219e49cb52657eb1da89b7ad44"  # hvac-triage-v01-calls' claim.md


class ManifestMismatch(Exception):
    pass


def copy_path(root: Path, manifest_path: str) -> Path:
    """Where a manifest path sits in the copy: the topic prefix removed, any other path kept as it is."""
    rel = manifest_path[len(PREFIX):] if manifest_path.startswith(PREFIX) else manifest_path
    return root / rel


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def set_sha256(entries: list[tuple[str, str]]) -> str:
    """The manifest's set hash: one line '<sha256>  <path>' per item, in id order, UTF-8 (manifest 'about')."""
    text = "".join(f"{h}  {p}\n" for h, p in entries)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_manifest(root: Path) -> dict:
    return json.loads((root / "manifest.json").read_text(encoding="utf-8"))


def load_verified(root: Path) -> dict[str, dict]:
    """Every item, keyed by id, after its file's SHA-256 equals the manifest's and the set hash, recomputed from the
    files, equals both the manifest's and the one hvac-triage-v01-calls pinned. Raises ManifestMismatch otherwise."""
    m = load_manifest(root)
    if m["set_sha256"] != SET_SHA256:
        raise ManifestMismatch(f"manifest set_sha256 {m['set_sha256']} is not the pinned {SET_SHA256}")
    entries, items = [], {}
    for e in sorted(m["items"], key=lambda e: e["id"]):
        p = copy_path(root, e["path"])
        got = sha256_file(p)
        if got != e["sha256"]:
            raise ManifestMismatch(f"{e['id']}: file sha256 {got} differs from the manifest's {e['sha256']}")
        item = json.loads(p.read_text(encoding="utf-8"))
        if item["id"] != e["id"]:
            raise ManifestMismatch(f"{p}: id {item['id']} differs from the manifest's {e['id']}")
        entries.append((got, e["path"]))
        items[e["id"]] = item
    if len(items) != m["count"] or set_sha256(entries) != m["set_sha256"]:
        raise ManifestMismatch("the recomputed set hash or the count differs from the manifest")
    return items

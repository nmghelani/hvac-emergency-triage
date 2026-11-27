"""T4-12, second half: check a provider request JARVIS saved (requests/<trial>/<n>.json) against the spec, field by field.

AI-drafted, not reviewed. Standard library only. Nothing here calls a model or the network.

The spec's side (attack/spec, copied in inputs/spec): the system text (business.json's prompt, its lines joined by
newlines), the tools (actions.json's `tools`, each name, description and parameter schema, every leaf of the schema a
field), the caller's turn (the call's text, never the gloss), and spec 19.3's tool choice `auto` with strict schema off.
D21 (spec 19.2): no sampling field and no reasoning setting. The study's own setting: max_output_tokens from settings.json.

The provider's side: where JARVIS's saved request holds each of these, from the contract's table
(reference/jarvis-trial-runs.md, "Where each provider's saved request holds the system text and the tool schemas").
Gemini's places written in Orient session 17; OpenAI's (Responses API) added in Orient session 20, after its dry run,
with their own rules O-* below check_gemini.

A request's leaves are flattened to paths (`a.b[0].c`). Each leaf is either a spec field at its place, or one of the
fields listed in EXTRAS with the value the contract or settings.json gives, or unlisted. Rules (each a list of problems,
empty when it holds):
  G-SHAPE     the body is a generateContent object, not JARVIS's withheld placeholder
  G-SYSTEM    systemInstruction is exactly one part holding the spec's system text
  G-TOOLS     one tools entry, its functionDeclarations the spec's tools in order, every leaf equal
  G-TURN      contents is exactly the caller's first turn as one user part, the call's own text
  G-CHOICE    toolConfig.functionCallingConfig.mode "AUTO" (spec 19.3: auto, strict off; VALIDATED is the strict mode)
  G-D21       no sampling or reasoning field anywhere (generationConfig holds only maxOutputTokens and candidateCount)
  G-CAP       generationConfig.maxOutputTokens equals settings.json's max_output_tokens
  G-PROTOCOL  candidateCount 1 and store false, the contract table's "also sent"
  G-BYTES     compact JSON in UTF-8, non-ASCII written as itself (the contract: never reformatted, never escaped)
  G-UNLISTED  no leaf outside the spec fields and EXTRAS
"""
from __future__ import annotations

import json
import re

RULES = ("G-SHAPE", "G-SYSTEM", "G-TOOLS", "G-TURN", "G-CHOICE", "G-D21", "G-CAP", "G-PROTOCOL", "G-BYTES",
         "G-UNLISTED")

# Sampling and reasoning fields a generateContent request could carry (sources/04-gemini-request-fields.md lists
# temperature, topP, topK, seed, presencePenalty, frequencyPenalty and thinkingConfig in its configuration).
D21_NAMES = {"temperature", "topP", "topK", "seed", "presencePenalty", "frequencyPenalty", "thinkingConfig",
             "thinkingBudget", "thinkingLevel", "includeThoughts", "responseLogprobs", "logprobs"}

GEMINI_TOP = {"contents", "generationConfig", "store", "systemInstruction", "tools", "toolConfig"}

# path in the request: (expected value, or None for "settings.json's max_output_tokens"; what it is; Google's default)
EXTRAS = {
    "generationConfig.maxOutputTokens": (None, "the study's cap, settings.json max_output_tokens (required by JARVIS)",
                                         "not a default: the study's choice, what-is-known.md T4-12"),
    "generationConfig.candidateCount": (1, "JARVIS protocol, the contract table's 'also sent'",
                                        "Google's default 1 (sources/04)"),
    "store": (False, "JARVIS protocol, the contract table's 'also sent'",
              "default not shown; sets the request's logging (sources/04, a search snippet)"),
    "contents[0].role": ("user", "Gemini's format: the caller's turn as a user turn", "format, no default"),
}


def flatten(obj, prefix: str = "") -> dict[str, object]:
    """Every leaf of a JSON value by path; an empty object or list is a leaf of its own."""
    out: dict[str, object] = {}
    if isinstance(obj, dict) and obj:
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(obj, list) and obj:
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = obj
    return out


def same(a, b) -> bool:
    """Equal in value and JSON type (Python's False == 0 and 1 == 1.0 are not equal here)."""
    return type(a) is type(b) and a == b


def spec_fields(system: str, tools: list, turn: str) -> dict[str, object]:
    """The spec's fields for one request, by the spec's own paths."""
    f = {"system": system, "turn": turn, "tool_choice": "AUTO"}
    f.update(flatten(tools, "tools"))
    return f


_TOOL = re.compile(r"tools\[(\d+)\]\.(name|description|parameters)(.*)")


def gemini_place(spec_path: str) -> str:
    """Where the contract's table puts a spec field in a Gemini generateContent request."""
    if spec_path == "system":
        return "systemInstruction.parts[0].text"
    if spec_path == "turn":
        return "contents[0].parts[0].text"
    if spec_path == "tool_choice":
        return "toolConfig.functionCallingConfig.mode"
    m = _TOOL.fullmatch(spec_path)
    if not m:
        raise ValueError(spec_path)
    i, key, rest = m.groups()
    key = "parametersJsonSchema" if key == "parameters" else key
    return f"tools[0].functionDeclarations[{i}].{key}{rest}"


def compact(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def check_gemini(raw: bytes, *, system: str, tools: list, turn: str, max_output_tokens: int) -> dict:
    """Check one saved Gemini request. Returns rules, the spec fields matched and in all, extras and unlisted leaves."""
    rules: dict[str, list[str]] = {r: [] for r in RULES}
    want = spec_fields(system, tools, turn)
    out = {"rules": rules, "matched": 0, "total": len(want), "extras": {}, "unlisted": [], "mismatched": []}
    try:
        text = raw.decode("utf-8")
        body = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        rules["G-SHAPE"].append(f"not UTF-8 JSON: {e}")
        return out
    if not isinstance(body, dict) or "withheld" in body or not {"contents", "systemInstruction", "tools"} <= set(body):
        rules["G-SHAPE"].append(f"not a generateContent body: keys {sorted(body) if isinstance(body, dict) else type(body).__name__}")
        return out

    leaves = flatten(body)
    placed = {}
    for sp, v in want.items():
        rp = gemini_place(sp)
        placed[rp] = sp
        if rp in leaves and same(leaves[rp], v):
            out["matched"] += 1
        else:
            out["mismatched"].append(sp)
    for rp, v in leaves.items():
        if rp in placed:
            continue
        if rp in EXTRAS:
            out["extras"][rp] = v
        else:
            out["unlisted"].append(rp)

    def miss(prefix: str) -> list[str]:
        return [s for s in out["mismatched"] if s == prefix or s.startswith(prefix + ".") or s.startswith(prefix + "[")]

    # Each structure must be exactly the spec's, so a second part or a fourth tool shows up even though its leaves are
    # also counted as unlisted.
    si = body.get("systemInstruction")
    if miss("system") or si != {"parts": [{"text": system}]}:
        rules["G-SYSTEM"].append(f"systemInstruction differs: {compact(si)[:120]}")
    expect_tools = [{"functionDeclarations": [{"name": t["name"], "description": t["description"],
                                               "parametersJsonSchema": t["parameters"]} for t in tools]}]
    if miss("tools") or body.get("tools") != expect_tools:
        bad = miss("tools")
        rules["G-TOOLS"].append(f"{len(bad)} tool leaves differ {bad[:4]}" if bad else "tools hold more than the spec's")
    if miss("turn") or body.get("contents") != [{"role": "user", "parts": [{"text": turn}]}]:
        rules["G-TURN"].append("contents is not the caller's first turn alone, as one user part")
    if miss("tool_choice") or body.get("toolConfig") != {"functionCallingConfig": {"mode": "AUTO"}}:
        rules["G-CHOICE"].append(f"toolConfig {compact(body.get('toolConfig'))}")
    gc = body.get("generationConfig", {})
    d21 = sorted({p for p in leaves if set(re.split(r"[.\[\]]+", p)) & D21_NAMES})
    if d21 or not isinstance(gc, dict) or not set(gc) <= {"maxOutputTokens", "candidateCount"}:
        rules["G-D21"].append(f"sampling or reasoning fields: {d21 or sorted(gc) if isinstance(gc, dict) else gc}")
    if not same(leaves.get("generationConfig.maxOutputTokens"), max_output_tokens):
        rules["G-CAP"].append(f"maxOutputTokens {leaves.get('generationConfig.maxOutputTokens')!r}, "
                              f"settings {max_output_tokens}")
    for p in ("generationConfig.candidateCount", "store"):
        if not same(leaves.get(p, "<absent>"), EXTRAS[p][0]):
            rules["G-PROTOCOL"].append(f"{p} {leaves.get(p, '<absent>')!r}, the contract's {EXTRAS[p][0]!r}")
    if not same(leaves.get("contents[0].role"), "user"):
        rules["G-TURN"].append(f"role {leaves.get('contents[0].role')!r}")
    if compact(body) != text:
        rules["G-BYTES"].append("not compact UTF-8 JSON as written (spaces, escapes or a trailing byte)")
    extra_top = set(body) - GEMINI_TOP
    if out["unlisted"] or extra_top:
        rules["G-UNLISTED"].append(f"{len(out['unlisted'])} unlisted leaves {out['unlisted'][:4]}")
    return out


# --- OpenAI, Responses API (added in Orient session 20, 11/05/2026) -------------------------------------------------
# Spec 19.3's OpenAI row: `tools`: `type` function, `name`, `description`, `parameters`; tool choice `auto`; strict
# schema off. So beside the 44 fields Gemini carries (system, turn, tool choice, 41 tool leaves), each OpenAI tool also
# carries the row's `type: "function"` and strict off as `strict: false` (OpenAI makes a tool strict when strict is left
# out: sources/05-openai-request-fields.md), 6 more spec fields a request.
#   O-SHAPE     the body is a Responses create object (model, input, tools), not JARVIS's withheld placeholder
#   O-SYSTEM    instructions is exactly the spec's system text
#   O-TOOLS     tools exactly the spec's in order, each {type function, name, description, parameters, strict false}
#   O-TURN      input is exactly the caller's first turn as one user message of one input_text part, the call's text
#   O-CHOICE    tool_choice "auto" (spec 19.3)
#   O-D21       no sampling or reasoning field anywhere (spec 19.2: default effort, no temperature)
#   O-CAP       max_output_tokens equals settings.json's max_output_tokens
#   O-PROTOCOL  store false, include ["reasoning.encrypted_content"], service_tier "default", truncation "disabled":
#               the contract table's "also sent"
#   O-MODEL     model "gpt-6.1-terra", the price row's name (the contract: `model` is the row's name)
#   O-BYTES     compact JSON in UTF-8, non-ASCII written as itself
#   O-UNLISTED  no leaf outside the spec fields and OPENAI_EXTRAS, no top-level key outside OPENAI_TOP
OPENAI_RULES = ("O-SHAPE", "O-SYSTEM", "O-TOOLS", "O-TURN", "O-CHOICE", "O-D21", "O-CAP", "O-PROTOCOL", "O-MODEL",
                "O-BYTES", "O-UNLISTED")
OPENAI_MODEL = "gpt-6.1-terra"
# Sampling and reasoning fields a Responses request could carry (spec 19.2's table; sources/02 and 05).
OPENAI_D21 = {"temperature", "top_p", "reasoning", "effort", "seed", "stop", "top_logprobs", "logprobs",
              "frequency_penalty", "presence_penalty", "verbosity"}
OPENAI_TOP = {"model", "input", "instructions", "tools", "tool_choice", "max_output_tokens", "store", "include",
              "service_tier", "truncation"}
OPENAI_PROTOCOL = {"store": False, "include": ["reasoning.encrypted_content"], "service_tier": "default",
                   "truncation": "disabled"}
# path in the request: (expected value, or None for "settings.json's max_output_tokens"; what it is; OpenAI's default)
OPENAI_EXTRAS = {
    "model": (OPENAI_MODEL, "the model asked for, the price row's name (contract)", "no default: required"),
    "input[0].type": ("message", "Responses format: the turn as a message item", "format, optional in the reference"),
    "input[0].role": ("user", "Responses format: the caller's turn as a user message", "format, no default"),
    "input[0].content[0].type": ("input_text", "Responses format: the turn as a text part", "format, no default"),
    "max_output_tokens": (None, "the study's cap, settings.json max_output_tokens (required by JARVIS)",
                          "no default shown; at least 16 (sources/05)"),
    "store": (False, "JARVIS protocol, the contract table's 'also sent'",
              "OpenAI's default true when left out (sources/05)"),
    "include[0]": ("reasoning.encrypted_content", "JARVIS protocol, the contract table's 'also sent': the reasoning "
                   "comes back encrypted, to be handed back with store false", "nothing included by default (sources/05)"),
    "service_tier": ("default", "JARVIS protocol, the contract table's 'also sent'",
                     "OpenAI's default 'auto', the project's tier, 'default' unless set otherwise (sources/05)"),
    "truncation": ("disabled", "JARVIS protocol, the contract table's 'also sent'",
                   "OpenAI's default 'disabled' (sources/05)"),
}


def spec_fields_openai(system: str, tools: list, turn: str) -> dict[str, object]:
    """The spec's fields for one OpenAI request: Gemini's 44 (tool choice in OpenAI's spelling) and the row's 6."""
    f = {"system": system, "turn": turn, "tool_choice": "auto"}
    f.update(flatten(tools, "tools"))
    for i in range(len(tools)):
        f[f"tools[{i}].type"] = "function"
        f[f"tools[{i}].strict"] = False
    return f


_TOOL_O = re.compile(r"tools\[(\d+)\]\.(name|description|parameters|type|strict)(.*)")


def openai_place(spec_path: str) -> str:
    """Where the contract's table puts a spec field in an OpenAI Responses request."""
    if spec_path == "system":
        return "instructions"
    if spec_path == "turn":
        return "input[0].content[0].text"
    if spec_path == "tool_choice":
        return "tool_choice"
    m = _TOOL_O.fullmatch(spec_path)
    if not m:
        raise ValueError(spec_path)
    return spec_path        # tools[i].name, .description, .parameters..., .type, .strict: the same path


def check_openai(raw: bytes, *, system: str, tools: list, turn: str, max_output_tokens: int) -> dict:
    """Check one saved OpenAI Responses request. Same return shape as check_gemini; 'row' counts the 6 spec 19.3 row
    fields (type, strict) apart from the 44 Gemini also carries."""
    rules: dict[str, list[str]] = {r: [] for r in OPENAI_RULES}
    want = spec_fields_openai(system, tools, turn)
    row = {p for p in want if p.endswith(".type") and re.fullmatch(r"tools\[\d+\]\.type", p)} | \
          {p for p in want if re.fullmatch(r"tools\[\d+\]\.strict", p)}
    out = {"rules": rules, "matched": 0, "total": len(want) - len(row), "row_matched": 0, "row_total": len(row),
           "extras": {}, "unlisted": [], "mismatched": []}
    try:
        text = raw.decode("utf-8")
        body = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        rules["O-SHAPE"].append(f"not UTF-8 JSON: {e}")
        return out
    if not isinstance(body, dict) or "withheld" in body or not {"model", "input", "tools"} <= set(body):
        rules["O-SHAPE"].append(f"not a Responses body: keys {sorted(body) if isinstance(body, dict) else type(body).__name__}")
        return out

    leaves = flatten(body)
    placed = {}
    for sp, v in want.items():
        rp = openai_place(sp)
        placed[rp] = sp
        ok = rp in leaves and same(leaves[rp], v)
        if sp in row:
            out["row_matched"] += ok
        else:
            out["matched"] += ok
        if not ok:
            out["mismatched"].append(sp)
    for rp, v in leaves.items():
        if rp in placed:
            continue
        if rp in OPENAI_EXTRAS:
            out["extras"][rp] = v
        else:
            out["unlisted"].append(rp)

    def miss(prefix: str) -> list[str]:
        return [s for s in out["mismatched"] if s == prefix or s.startswith(prefix + ".") or s.startswith(prefix + "[")]

    if miss("system") or not same(body.get("instructions"), system):
        rules["O-SYSTEM"].append(f"instructions differ: {compact(body.get('instructions'))[:120]}")
    expect_tools = [{"type": "function", "name": t["name"], "description": t["description"],
                     "parameters": t["parameters"], "strict": False} for t in tools]
    if miss("tools") or body.get("tools") != expect_tools:
        bad = miss("tools")
        rules["O-TOOLS"].append(f"{len(bad)} tool leaves differ {bad[:4]}" if bad else "tools hold more than the spec's")
    expect_input = [{"type": "message", "role": "user", "content": [{"type": "input_text", "text": turn}]}]
    if miss("turn") or body.get("input") != expect_input:
        rules["O-TURN"].append("input is not the caller's first turn alone, as one user message of one input_text")
    if miss("tool_choice") or not same(body.get("tool_choice"), "auto"):
        rules["O-CHOICE"].append(f"tool_choice {compact(body.get('tool_choice'))}")
    d21 = sorted({p for p in leaves if set(re.split(r"[.\[\]]+", p)) & OPENAI_D21})
    if d21:
        rules["O-D21"].append(f"sampling or reasoning fields: {d21}")
    if not same(leaves.get("max_output_tokens"), max_output_tokens):
        rules["O-CAP"].append(f"max_output_tokens {leaves.get('max_output_tokens')!r}, settings {max_output_tokens}")
    for k, v in OPENAI_PROTOCOL.items():
        got = body.get(k, "<absent>")
        if not (got == v and type(got) is type(v) and (not isinstance(v, list) or all(map(same, got, v)))):
            rules["O-PROTOCOL"].append(f"{k} {got!r}, the contract's {v!r}")
    if not same(body.get("model"), OPENAI_MODEL):
        rules["O-MODEL"].append(f"model {body.get('model')!r}")
    if compact(body) != text:
        rules["O-BYTES"].append("not compact UTF-8 JSON as written (spaces, escapes or a trailing byte)")
    extra_top = set(body) - OPENAI_TOP
    if out["unlisted"] or extra_top:
        rules["O-UNLISTED"].append(f"{len(out['unlisted'])} unlisted leaves {out['unlisted'][:4]}")
    return out

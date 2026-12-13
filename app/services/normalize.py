"""Coerce model JSON into the shape the verifier, UI and export expect.

Models sometimes return a list item as plain text ("BNS 318(4)"), a section object as a string, a single object
where a list belongs, or nulls. Each is mapped to the contract shape instead of crashing later.
"""
from typing import Any

# list-of-object fields: path -> key that receives a plain-text item
OBJECT_LISTS = {
    ("applicable_law",): "section",
    ("ingredient_matrix",): "ingredient",
    ("precedents",): "name",
    ("case_snapshot", "parties"): "name",
    ("case_snapshot", "key_dates"): "event",
    ("opponent_view", "arguments"): "point",
    ("client_view", "arguments"): "point",
    ("strategy", "immediate_actions"): "action",
    ("strategy", "options_compared"): "option",
}
# object fields: key -> key that receives plain text
OBJECTS = {
    "case_snapshot": "summary", "law_era": "reason", "opponent_view": "theory", "client_view": "theory",
    "strategy": "summary", "confidence": "level",
}
STRING_LISTS = [
    ("case_snapshot", "fir", "sections_invoked"), ("opponent_view", "likely_added_sections"),
    ("opponent_view", "bail_or_relief_opposition"), ("opponent_view", "likely_next_steps"),
    ("client_view", "procedural_lapses"), ("client_view", "defences_available"),
    ("strategy", "evidence_to_preserve"), ("strategy", "documents_to_obtain"),
    ("clarifying_questions",), ("confidence", "gaps"), ("confidence", "must_verify"),
]
ITEM_STRING_LISTS = ("ingredients", "supporting_facts", "weakening_facts", "evidence", "evidence_relied_on",
                     "sources", "pros", "cons")


def _text(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "; ".join(_text(x) for x in v if x is not None)
    if isinstance(v, dict):
        return "; ".join(f"{k}: {_text(x)}" for k, x in v.items())
    return str(v)


def _str_list(v: Any) -> list[str]:
    if v is None or v == "":
        return []
    if not isinstance(v, (list, tuple)):
        v = [v]
    return [x if isinstance(x, str) else _text(x) for x in v if x is not None and x != ""]


def _obj_list(v: Any, text_key: str) -> list[dict]:
    if v is None or v == "":
        return []
    if not isinstance(v, (list, tuple)):
        v = [v]
    out = []
    for item in v:
        if isinstance(item, dict):
            for k in ITEM_STRING_LISTS:
                if k in item:
                    item[k] = _str_list(item[k])
            out.append(item)
        elif item is not None and item != "":
            out.append({text_key: _text(item)})
    return out


def _parent(d: dict, path: tuple) -> dict | None:
    for key in path[:-1]:
        nxt = d.get(key)
        if not isinstance(nxt, dict):
            return None
        d = nxt
    return d


def normalize_output(output: Any) -> dict:
    if isinstance(output, list):
        output = next((x for x in output if isinstance(x, dict)), {})
    if not isinstance(output, dict):
        return {"case_snapshot": {"summary": _text(output)}}
    for key, text_key in OBJECTS.items():
        v = output.get(key)
        if v is None:
            continue
        if isinstance(v, list) and len(v) == 1 and isinstance(v[0], dict):
            v = v[0]
        output[key] = v if isinstance(v, dict) else {text_key: _text(v)}
    if isinstance(output.get("case_snapshot"), dict) and "fir" in output["case_snapshot"]:
        fir = output["case_snapshot"]["fir"]
        output["case_snapshot"]["fir"] = fir if isinstance(fir, dict) else {"number": _text(fir)}
    for path, text_key in OBJECT_LISTS.items():
        parent = _parent(output, path)
        if parent is not None and path[-1] in parent:
            parent[path[-1]] = _obj_list(parent[path[-1]], text_key)
    for path in STRING_LISTS:
        parent = _parent(output, path)
        if parent is not None and path[-1] in parent:
            parent[path[-1]] = _str_list(parent[path[-1]])
    if "client_explainer" in output and not isinstance(output["client_explainer"], str):
        output["client_explainer"] = _text(output["client_explainer"])
    return output

"""Render an analysis as a Markdown case brief for download."""
from ..models import Analysis, Matter


def _lst(items) -> str:
    items = [i for i in (items or []) if i]
    return "\n".join(f"- {i}" for i in items) if items else "- (none)"


def _src(item: dict) -> str:
    check = (item.get("_check") or {}).get("status", "")
    mark = {"verified": "verified", "site_match": "SITE SEEN, PAGE NOT CONFIRMED", "unverified": "NOT VERIFIED",
            "no_source": "NO SOURCE"}.get(check, "")
    links = ", ".join(item.get("sources") or [])
    return f" _[{mark}{': ' + links if links else ''}]_" if mark else ""


def analysis_to_markdown(matter: Matter, analysis: Analysis) -> str:
    o = analysis.output or {}
    snap = o.get("case_snapshot") or {}
    era = o.get("law_era") or {}
    opp = o.get("opponent_view") or {}
    cli = o.get("client_view") or {}
    strat = o.get("strategy") or {}
    conf = o.get("confidence") or {}
    ver = analysis.verification or {}
    us, them = ("Defence", "Prosecution / complainant") if matter.side == "defence" else ("Complainant", "Defence")

    out = [
        f"# Case brief: {matter.title}",
        "",
        f"State: {matter.state or '-'} | Acting for: {us} | Offence date: {matter.offence_date or '-'}",
        f"Generated: {analysis.created_at:%Y-%m-%d %H:%M} UTC | Version {analysis.version} | Model: {analysis.model} | Prompt {analysis.prompt_version}",
        "",
        "> AI-generated analysis for an enrolled advocate. Verify every section, punishment and precedent "
        "against the official source before relying on it or filing it.",
        "",
    ]
    if analysis.is_demo:
        out += ["> **DEMO SAMPLE** - not an analysis of this matter.", ""]
    if ver.get("warnings"):
        out += ["## Verification warnings", _lst(ver["warnings"]), ""]

    out += ["## 1. Case snapshot", snap.get("summary", ""), ""]
    fir = snap.get("fir") or {}
    if any(fir.values()):
        out.append(f"FIR: {fir.get('number', '')} | PS: {fir.get('police_station', '')} | Date: {fir.get('date', '')} | Sections: {', '.join(fir.get('sections_invoked') or [])}")
        out.append("")
    out += [f"**Law in force:** {era.get('substantive', '')} / {era.get('procedure', '')} / {era.get('evidence', '')}. {era.get('reason', '')}", ""]

    out.append("## 2. Applicable law")
    for law in o.get("applicable_law") or []:
        out += [
            f"### {law.get('act', '')} s.{law.get('section', '')}: {law.get('title', '')}{_src(law)}",
            f"Old equivalent: {law.get('old_equivalent') or '-'} | Cognizable: {law.get('cognizable', '-')} | "
            f"Bailable: {law.get('bailable', '-')} | Compoundable: {law.get('compoundable', '-')} | Triable by: {law.get('triable_by', '-')}",
            f"Punishment: {law.get('punishment', '-')}",
            f"Applies because: {law.get('applies_because', '')}",
            "Ingredients:", _lst(law.get("ingredients")), "",
        ]

    out.append("## 3. Ingredient-to-fact matrix")
    out += ["| Section | Ingredient | Supporting facts | Weakening facts | Evidence |", "|---|---|---|---|---|"]
    for r in o.get("ingredient_matrix") or []:
        cells = [r.get("section", ""), r.get("ingredient", ""), "; ".join(r.get("supporting_facts") or []),
                 "; ".join(r.get("weakening_facts") or []), "; ".join(r.get("evidence") or [])]
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    out.append("")

    out += [f"## 4. {them} view", f"**Theory:** {opp.get('theory', '')}", ""]
    for a in opp.get("arguments") or []:
        out.append(f"- **{a.get('id', '')} ({a.get('strength', '')})** {a.get('point', '')}")
    out += ["", "Likely added sections:", _lst(opp.get("likely_added_sections")),
            "Opposition to bail/relief:", _lst(opp.get("bail_or_relief_opposition")), ""]

    out += [f"## 5. {us} view", f"**Theory:** {cli.get('theory', '')}", ""]
    for a in cli.get("arguments") or []:
        out.append(f"- **Answers {a.get('answers', '')} ({a.get('strength', '')})** {a.get('point', '')}")
    out += ["", "Procedural lapses:", _lst(cli.get("procedural_lapses")),
            "Defences available:", _lst(cli.get("defences_available")), ""]

    out.append("## 6. Precedents")
    for p in o.get("precedents") or []:
        out.append(f"- **{p.get('name', '')}** {p.get('citation', '')} ({p.get('court', '')}, {p.get('year', '')}), helps {p.get('helps', '')}: {p.get('holding', '')}{_src(p)}")
    out.append("")

    out.append("## 7. Strategy and next steps")
    for s in strat.get("immediate_actions") or []:
        out.append(f"- **{s.get('action', '')}** ({s.get('legal_basis', '')}). Timing: {s.get('deadline_or_timing', '')}. Risk: {s.get('risk', '')}")
    out += ["", "Evidence to preserve:", _lst(strat.get("evidence_to_preserve")),
            "Documents to obtain:", _lst(strat.get("documents_to_obtain")), ""]

    out += ["## 8. Confidence and gaps", f"Confidence: **{conf.get('level', '')}**", "Gaps:", _lst(conf.get("gaps")),
            "Must verify:", _lst(conf.get("must_verify")), "",
            "### Clarifying questions", _lst(o.get("clarifying_questions")), "",
            "## Client explainer", o.get("client_explainer", ""), ""]

    if analysis.sources:
        out.append("## Sources retrieved during research")
        out += [f"- [{s.get('title') or s['url']}]({s['url']})" for s in analysis.sources]
    return "\n".join(out) + "\n"

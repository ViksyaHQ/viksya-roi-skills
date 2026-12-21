"""
roi.pitch — read-only harvest and memo renderer.

Self-contained for this skill (each Viksya skill repo stands alone).

Supports two separately-licensed Viksya products, chosen by the user at
the start of the session ("edition"):

  ROI  = AI Investment ROI Calculator v1.1
  LOC  = AI Investment ROI Model v2.0 — Location-Adjusted Edition

This script NEVER writes to the user's workbook. It:
  * verify()            — confirms right product/edition, formulas untouched
  * harvest_outputs()   — reads values the workbook itself already computed
  * token_values()      — formats those values as {{tokens}} for the memo
  * render_memo()       — substitutes tokens into narrative text written by
                          the LLM and renders Markdown + self-contained HTML

Why tokens: every figure in a memo must come from the workbook, not from a
language model's typing. The narrative uses {{npv}}, {{roi_5yr}} etc.; this
script fills them. An unknown token is an error, never a guess.

Usage (CLI):
  python pitch_outputs.py harvest --workbook wb.xlsx --edition ROI|LOC --out-dir out/
  python pitch_outputs.py render  --values out/values.json --memo memo.json --out-dir out/
"""

from __future__ import annotations

import base64
import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import openpyxl
except ImportError:  # pragma: no cover
    openpyxl = None

PINNED_VERSIONS = {"ROI": "v1.1", "LOC": "v2.0"}
# The ROI Calculator v1.1 file ships with "v1.0" on its Cover (E8) while its
# footers and Licence tab say v1.1, so both labels identify the same file.
ACCEPTED_COVER_LABELS = {"ROI": {"v1.1", "v1.0"}, "LOC": {"v2.0"}}
EDITION_NAMES = {
    "ROI": "AI Investment ROI Calculator v1.1",
    "LOC": "AI Investment ROI Model v2.0 — Location-Adjusted Edition",
}

# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

ROI_SHEETS = [
    "🏠 Cover", "📋 Instructions", "⚙️ Program Config", "💰 Cost Model",
    "📈 Benefits Model", "📊 ROI Dashboard", "🔀 What-If Scenarios",
    "🚪 Gate Planner", "🌡️ Sensitivity", "📄 Executive Summary", "Licence",
]
LOC_SHEETS = ROI_SHEETS[:3] + ["🌍 Market Config"] + ROI_SHEETS[3:] + ["Parameters"]

_COMMON_SENTINELS = {
    "⚙️ Program Config": ["C28", "C29", "C35", "C36", "C37"],
    "📊 ROI Dashboard": ["D14", "D15", "D17", "D19", "B25"],
    "💰 Cost Model": ["J30"],
    "📈 Benefits Model": ["I29"],
    "🚪 Gate Planner": ["E10", "E13"],
    "🔀 What-If Scenarios": ["C32", "C34"],
}
# ROI Calculator v1.1 ships Program Config C28 (Composite Risk Score) as a typed
# value, not a formula, so C28 is not a sentinel for the standard edition. The
# Location-Adjusted Edition calculates it (=SUM(C23:C27)) and keeps the check.
SENTINELS = {
    "ROI": {sheet: [c for c in cells if not (sheet == "⚙️ Program Config" and c == "C28")]
            for sheet, cells in _COMMON_SENTINELS.items()},
    "LOC": {
        **_COMMON_SENTINELS,
        "🌍 Market Config": ["C5", "C7", "C12", "C19", "C23"],
        "📈 Benefits Model": ["I29", "I38", "I39"],
    },
}


def _is_formula(cell) -> bool:
    return isinstance(cell.value, str) and cell.value.startswith("=")


def detect_edition(path: Path) -> str | None:
    """Returns 'LOC', 'ROI' or None from sheet names alone."""
    wb = openpyxl.load_workbook(path, read_only=True)
    names = set(wb.sheetnames)
    wb.close()
    if set(LOC_SHEETS) <= names:
        return "LOC"
    if set(ROI_SHEETS) <= names:
        return "ROI"
    return None


def check(path: Path, edition: str) -> dict:
    """Structured verification. Never raises on a bad file.

    Returns {product: OK|WRONG_OR_MODIFIED, logic: ok|modified,
    version, pinned_version, version_ok, issues:[...], blocking:[...]}.
    'blocking' issues (wrong product / wrong edition / unreadable) can never
    be overridden. 'differences' (edited calculated cells, other version)
    can be accepted by the user via accept_differences."""
    res = {"edition": edition, "product": "WRONG_OR_MODIFIED", "logic": "ok",
           "version": "", "pinned_version": PINNED_VERSIONS.get(edition, ""),
           "version_ok": True, "blocking": [], "differences": []}
    if openpyxl is None:
        res["blocking"].append("openpyxl is not available in this session.")
        return res
    if edition not in EDITION_NAMES:
        res["blocking"].append(f"Unknown edition '{edition}'. Use 'ROI' or 'LOC'.")
        return res
    try:
        wb = openpyxl.load_workbook(path, data_only=False)
    except Exception as e:  # noqa: BLE001
        res["blocking"].append(f"Could not open the file as an Excel workbook: {e}")
        return res

    names = set(wb.sheetnames)
    has_market = "🌍 Market Config" in names
    if edition == "ROI" and has_market:
        res["blocking"].append(
            "You chose the AI Investment ROI Calculator, but this file has a "
            "Market Config tab: it looks like the Location-Adjusted Edition. "
            "Restart and choose the Location-Adjusted Edition, or attach the "
            "ROI Calculator file.")
        return res
    if edition == "LOC" and not has_market and set(ROI_SHEETS) <= names:
        res["blocking"].append(
            "You chose the Location-Adjusted Edition, but this file has no "
            "Market Config tab: it looks like the standard ROI Calculator. "
            "Restart and choose the ROI Calculator, or attach the "
            "Location-Adjusted file.")
        return res
    expected = ROI_SHEETS if edition == "ROI" else LOC_SHEETS
    missing = [s for s in expected if s not in names]
    if missing:
        res["blocking"].append(
            f"This does not look like the {EDITION_NAMES[edition]} (or is a "
            f"different version): missing expected tab(s): {missing}.")
        return res

    res["product"] = "OK"
    broken = []
    for sheet, cells in SENTINELS[edition].items():
        ws = wb[sheet]
        for addr in cells:
            if not _is_formula(ws[addr]):
                broken.append(f"{sheet}!{addr}")
    if broken:
        res["logic"] = "modified"
        res["differences"].append(
            "Some calculated cells no longer contain formulas, so this file "
            f"may have been edited: {broken}.")
    try:
        found = str(wb["🏠 Cover"]["E8"].value or "").strip()
    except Exception:  # noqa: BLE001
        found = ""
    res["version"] = found
    if found and found not in ACCEPTED_COVER_LABELS[edition]:
        res["version_ok"] = False
        res["differences"].append(
            f"This file reports version {found}; this skill was built against "
            f"{PINNED_VERSIONS[edition]}. Input positions may have moved.")
    return res


def verify(path: Path, edition: str, accept_differences: bool = False) -> tuple[bool, str]:
    """Returns (ok, message). Callers must not write unless ok is True.

    Wrong product or wrong edition is always refused. An edited or
    different-version file is refused unless the user has been told and has
    chosen to proceed (accept_differences=True). The file's own results then
    govern every output."""
    r = check(path, edition)
    if r["blocking"]:
        return False, " ".join(r["blocking"])
    if r["differences"] and not accept_differences:
        return False, " ".join(r["differences"]) + " Tell the user and ask whether to proceed."
    if r["differences"]:
        return True, "Proceeding with differences accepted by the user: " + " ".join(r["differences"])
    return True, "Verified."


class NotRecalculatedError(RuntimeError):
    pass


def harvest_outputs(path: Path, edition: str) -> dict:
    """Reads cached values the workbook itself computed. The file must have
    been recalculated (LibreOffice or Excel) after the last write."""
    wb = openpyxl.load_workbook(path, data_only=True)
    d, pc = wb["📊 ROI Dashboard"], wb["⚙️ Program Config"]
    wi, gp = wb["🔀 What-If Scenarios"], wb["🚪 Gate Planner"]
    if d["D14"].value is None or d["I7"].value is None:
        raise NotRecalculatedError(
            "The workbook has no calculated values yet. Recalculate it "
            "(open and save in Excel, or run a LibreOffice headless "
            "recalculation) and try again."
        )
    cols = ["C", "D", "E", "F", "G", "H"]

    def row(r):
        return [d[f"{c}{r}"].value for c in cols]

    out = {
        "edition": edition,
        "edition_name": EDITION_NAMES[edition],
        "program": {
            "name": pc["C4"].value, "sponsor": pc["C5"].value,
            "organization": pc["C6"].value, "type": pc["C7"].value,
            "description": pc["C8"].value, "evaluation_date": str(pc["C9"].value or ""),
            "horizon_years": pc["C12"].value, "discount_rate": pc["C13"].value,
            "currency": pc["C20"].value or "$",
            "risk_score": pc["C28"].value, "risk_rating": pc["C29"].value,
        },
        "dev_cost": {"low": pc["C35"].value, "base": pc["C36"].value, "high": pc["C37"].value,
                     "low_adj_pct": pc["C33"].value, "high_adj_pct": pc["C34"].value},
        "cash_flow": {
            "years": ["Year 0", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"],
            "costs": row(7), "benefits": row(8), "net": row(9),
            "cumulative": row(10), "discounted": row(11),
            "totals": {"costs": d["I7"].value, "benefits": d["I8"].value, "net": d["I9"].value},
        },
        "metrics": {
            "npv": d["D14"].value, "irr": d["D15"].value,
            "roi_3yr": d["D16"].value, "roi_5yr": d["D17"].value,
            "payback_years": d["D18"].value, "bcr": d["D19"].value,
            "total_investment": d["D20"].value, "total_benefits": d["D21"].value,
            "net_value": d["D22"].value,
            "notes": {k: d[c].value for k, c in (
                ("npv", "F14"), ("irr", "F15"), ("roi_3yr", "F16"),
                ("roi_5yr", "F17"), ("payback", "F18"), ("bcr", "F19"),
                ("net_value", "F22"))},
        },
        "recommendation": d["B25"].value,
        "capex_opex": {"capex_year0": d["D28"].value,
                       "avg_annual_run_cost": d["D30"].value,
                       "run_cost_pct_of_total": d["D31"].value,
                       "run_cost_note": d["F31"].value},
        "scenarios": {},
        "ai_nonlinearity": {
            "extra_cycle_cost": wi["C30"].value, "included": wi["C31"].value,
            "adj_cost": wi["C32"].value, "adj_net_value": wi["C33"].value,
            "adj_roi": wi["C34"].value, "adj_signal": wi["C35"].value,
        },
        "gates": [
            {"gate": f"Gate {i + 1}", "budget": gp[f"C{5 + i}"].value,
             "go_probability": gp[f"D{5 + i}"].value,
             "expected_investment": gp[f"E{5 + i}"].value}
            for i in range(3)
        ],
        "gate_summary": {
            "risk_adjusted_expected": gp["E10"].value, "maximum": gp["E11"].value,
            "full_commitment": gp["E12"].value, "saving": gp["E13"].value,
            "saving_pct": gp["E14"].value,
        },
    }
    for name, col in (("conservative", "C"), ("base", "D"), ("aggressive", "E")):
        out["scenarios"][name] = {
            "benefits": wi[f"{col}15"].value, "costs": wi[f"{col}16"].value,
            "net_value": wi[f"{col}17"].value, "roi": wi[f"{col}18"].value,
            "bcr": wi[f"{col}19"].value, "signal": wi[f"{col}20"].value,
        }
    if edition == "LOC":
        mc, bm = wb["🌍 Market Config"], wb["📈 Benefits Model"]
        out["location"] = {
            "market": mc["C4"].value, "currency": mc["C7"].value,
            "usd_exchange_rate": mc["C8"].value,
            "local_monthly_cost_of_role": mc["C11"].value,
            "usd_monthly_cost_of_role": mc["C12"].value,
            "ai_monthly_cost_usd": mc["C13"].value,
            "substitution_ratio": mc["C14"].value,
            "substitution_note": mc["E14"].value,
            "primary_language": mc["C17"].value,
            "token_multiplier_effective": mc["C19"].value,
            "secondary_language": mc["C20"].value,
            "secondary_language_pct": mc["C22"].value,
            "blended_token_multiplier": mc["C23"].value,
            "expansion_benefits_5yr": bm["I38"].value,
            "expansion_share": bm["I39"].value,
            "expansion_note": bm["B40"].value,
        }
    return out


# ---------------------------------------------------------------------------
# HTML dashboard (self-contained; built only from harvest_outputs() values)
# ---------------------------------------------------------------------------


def _esc(v) -> str:
    return html.escape("" if v is None else str(v))


def fmt_money(v, sym="$") -> str:
    if not isinstance(v, (int, float)):
        return _esc(v) or "—"
    prefix = f"{sym} " if sym and sym[-1].isalpha() else (sym or "")
    return f"{'-' if v < 0 else ''}{_esc(prefix)}{abs(v):,.0f}"


def fmt_pct(v) -> str:
    return f"{v * 100:.1f}%" if isinstance(v, (int, float)) else _esc(v) or "—"


def fmt_x(v) -> str:
    return f"{v:.2f}x" if isinstance(v, (int, float)) else _esc(v) or "—"


def fmt_years(v) -> str:
    return f"{v:.1f} years" if isinstance(v, (int, float)) else _esc(v) or "—"


def _logo_data_uri(logo_path: Path | None) -> str:
    if logo_path and Path(logo_path).exists():
        return "data:image/png;base64," + base64.b64encode(Path(logo_path).read_bytes()).decode()
    return ""


CSS = """
:root{--ink:#1b1c2b;--muted:#5c5f6e;--line:#dcdde4;--bg:#f6f6f9;--card:#fff;--accent:#1b1c2b}
*{box-sizing:border-box}body{font-family:Georgia,'Times New Roman',serif;margin:0;background:var(--bg);color:var(--ink)}
.wrap{max-width:980px;margin:0 auto;padding:24px 16px 40px}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;border-bottom:2px solid var(--ink);padding-bottom:12px;margin-bottom:20px}
header img{height:34px}h1{font-size:1.35rem;margin:0 0 2px}.sub{color:var(--muted);font-size:.9rem}
h2{font-size:1.05rem;margin:28px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:12px}
.kpi .l{font:600 .68rem Arial,sans-serif;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
.kpi .v{font-size:1.35rem;margin-top:4px}
table{width:100%;min-width:480px;border-collapse:collapse;background:var(--card);font-size:.88rem}
th,td{border:1px solid var(--line);padding:6px 9px;text-align:right}th:first-child,td:first-child{text-align:left}
th{background:#eeeef3;font:600 .78rem Arial,sans-serif}
.signal{background:var(--card);border-left:4px solid var(--ink);padding:10px 14px;margin:10px 0}
.tw{overflow-x:auto}.note{color:var(--muted);font-size:.85rem}
footer{margin-top:32px;font:.75rem Arial,sans-serif;color:var(--muted);border-top:1px solid var(--line);padding-top:10px}
@media(max-width:600px){table{font-size:.78rem}th,td{padding:4px 5px}}
@media print{body{background:#fff}.wrap{padding:0}}
"""




# ---------------------------------------------------------------------------
# Tokens: every number in a memo comes from the workbook
# ---------------------------------------------------------------------------

BANNED_WORDS = [
    "revolutionary", "cutting-edge", "game-changing", "world-class",
    "disruptive", "unlock", "seamless", "groundbreaking", "best-in-class",
]


def token_values(v: dict) -> dict:
    """Formats harvested values as {{token}} -> string."""
    p, m, co = v["program"], v["metrics"], v["capex_opex"]
    sym = p.get("currency") or "$"
    sc, nl, gs, dv = v["scenarios"], v["ai_nonlinearity"], v["gate_summary"], v["dev_cost"]
    t = {
        "program_name": p.get("name") or "the program",
        "sponsor": p.get("sponsor") or "the sponsor",
        "organization": p.get("organization") or "the organisation",
        "program_type": p.get("type") or "",
        "horizon_years": str(p.get("horizon_years") or ""),
        "discount_rate": fmt_pct(p.get("discount_rate")),
        "risk_rating": str(p.get("risk_rating") or ""),
        "npv": fmt_money(m["npv"], sym), "irr": fmt_pct(m["irr"]),
        "roi_3yr": fmt_pct(m["roi_3yr"]), "roi_5yr": fmt_pct(m["roi_5yr"]),
        "payback": fmt_years(m["payback_years"]), "bcr": fmt_x(m["bcr"]),
        "total_investment": fmt_money(m["total_investment"], sym),
        "total_benefits": fmt_money(m["total_benefits"], sym),
        "net_value": fmt_money(m["net_value"], sym),
        "capex_year0": fmt_money(co["capex_year0"], sym),
        "avg_run_cost": fmt_money(co["avg_annual_run_cost"], sym),
        "run_cost_pct": fmt_pct(co["run_cost_pct_of_total"]),
        "workbook_recommendation": str(v.get("recommendation") or ""),
        "dev_cost_low": fmt_money(dv["low"], sym), "dev_cost_base": fmt_money(dv["base"], sym),
        "dev_cost_high": fmt_money(dv["high"], sym),
        "adj_cons_cost": fmt_money(nl["adj_cost"], sym),
        "adj_cons_net": fmt_money(nl["adj_net_value"], sym),
        "adj_cons_roi": fmt_pct(nl["adj_roi"]), "adj_cons_signal": str(nl["adj_signal"] or ""),
        "gate_expected": fmt_money(gs["risk_adjusted_expected"], sym),
        "gate_max": fmt_money(gs["maximum"], sym),
        "gate_full": fmt_money(gs["full_commitment"], sym),
        "gate_saving": fmt_money(gs["saving"], sym),
        "gate_saving_pct": fmt_pct(gs["saving_pct"]),
    }
    for name, key in (("cons", "conservative"), ("base", "base"), ("aggr", "aggressive")):
        s = sc[key]
        t[f"{name}_benefits"] = fmt_money(s["benefits"], sym)
        t[f"{name}_costs"] = fmt_money(s["costs"], sym)
        t[f"{name}_net"] = fmt_money(s["net_value"], sym)
        t[f"{name}_roi"] = fmt_pct(s["roi"])
        t[f"{name}_bcr"] = fmt_x(s["bcr"])
        t[f"{name}_signal"] = str(s["signal"] or "")
    for i, g in enumerate(v["gates"], start=1):
        t[f"gate{i}_budget"] = fmt_money(g["budget"], sym)
        t[f"gate{i}_probability"] = fmt_pct(g["go_probability"])
    if v["edition"] == "LOC" and v.get("location"):
        L = v["location"]
        t.update({
            "market": str(L["market"] or ""), "primary_language": str(L["primary_language"] or ""),
            "blended_token_multiplier": str(L["blended_token_multiplier"]),
            "substitution_ratio": fmt_x(L["substitution_ratio"]),
            "expansion_share": fmt_pct(L["expansion_share"]),
            "expansion_benefits": fmt_money(L["expansion_benefits_5yr"], sym),
        })
    return t


_TOKEN = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")


def substitute(text: str, tokens: dict) -> str:
    unknown = sorted({m for m in _TOKEN.findall(text) if m not in tokens})
    if unknown:
        raise KeyError(f"Unknown token(s) {unknown}. Available: {sorted(tokens)}")
    return _TOKEN.sub(lambda m: tokens[m.group(1)], text)


def lint_memo(memo: dict) -> list[str]:  # includes unfilled-brief check
    """Brand-voice and honesty checks. Returns warnings."""
    text = json.dumps(memo, ensure_ascii=False)
    out = [f"Banned hype word: '{w}'" for w in BANNED_WORDS if w in text.lower()]
    if "[[" in text:
        out.append("Unfilled brief placeholder '[[...]]' remains: replace it with the user's own text.")
    if "!" in text.replace("!=", ""):
        out.append("Exclamation mark found — remove.")
    # hard-coded digits that look like financial figures (should be tokens)
    stripped = _TOKEN.sub("", text)
    for hit in re.findall(r"[$₹€£]\s?\d[\d,\.]*|\b\d+(?:\.\d+)?\s?%", stripped):
        out.append(f"Hard-typed figure '{hit}' — use a {{{{token}}}} so it comes from the workbook.")
    return out


def required_disclosures(v: dict) -> list[str]:
    """Statements a memo must not omit when the workbook's own results
    call for them."""
    need = []
    sc = v["scenarios"]
    if isinstance(sc["conservative"]["roi"], (int, float)) and sc["conservative"]["roi"] <= 0:
        need.append("Conservative scenario does not return a positive ROI — state this plainly ({{cons_roi}}).")
    nl = v["ai_nonlinearity"]
    if isinstance(nl["adj_roi"], (int, float)) and nl["adj_roi"] <= 0:
        need.append("AI-adjusted Conservative case is not positive — state this ({{adj_cons_roi}}).")
    if v["edition"] == "LOC" and v.get("location"):
        es = v["location"].get("expansion_share")
        if isinstance(es, (int, float)) and es > 0.5:
            need.append("More than half of benefits come from expansion assumptions — state this ({{expansion_share}}).")
        sr = v["location"].get("substitution_ratio")
        if isinstance(sr, (int, float)) and sr < 1:
            need.append("Substitution ratio is below 1x — state this ({{substitution_ratio}}).")
    if str(v["program"].get("risk_rating") or "").find("HIGH") >= 0:
        need.append("Program risk rating is HIGH — state this ({{risk_rating}}).")
    return need


DEFAULT_MEMO_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "memo-template.html"
MEMO_CSS = CSS + ".memo p{line-height:1.55;margin:.5em 0}.memo ul{margin:.4em 0 .8em 1.2em;line-height:1.5}"


def render_memo(memo: dict, values: dict, out_dir: Path, template_path: Path | None = None,
                attribution: str = "Viksya — viksya.com") -> tuple[Path, Path]:
    """memo = {title, audience, sections:[{heading, paragraphs[], bullets[]}], asks[]}.
    Returns (html_path, markdown_path)."""
    tokens = token_values(values)
    sub = lambda s: substitute(s, tokens)  # noqa: E731
    title = sub(memo.get("title", "Executive memo"))
    audience = sub(memo.get("audience", ""))
    sections = []
    for s in memo.get("sections", []):
        sections.append({
            "heading": sub(s.get("heading", "")),
            "paragraphs": [sub(x) for x in s.get("paragraphs", [])],
            "bullets": [sub(x) for x in s.get("bullets", [])],
        })
    asks = [sub(a) for a in memo.get("asks", [])]

    sym = values["program"].get("currency") or "$"
    m = values["metrics"]
    facts = [
        ("Net present value", fmt_money(m["npv"], sym)), ("IRR", fmt_pct(m["irr"])),
        ("5-year ROI", fmt_pct(m["roi_5yr"])), ("Payback (approx.)", fmt_years(m["payback_years"])),
        ("Benefit-to-cost", fmt_x(m["bcr"])), ("Total investment (5-yr)", fmt_money(m["total_investment"], sym)),
        ("Total benefits (5-yr)", fmt_money(m["total_benefits"], sym)),
        ("Conservative ROI", fmt_pct(values["scenarios"]["conservative"]["roi"])),
    ]

    out_dir.mkdir(parents=True, exist_ok=True)
    md = [f"# {title}", ""]
    if audience:
        md += [f"*For: {audience}*", ""]
    md += ["## Key figures (from the workbook)", "", "| Measure | Value |", "|---|---|"]
    md += [f"| {k} | {v} |" for k, v in facts] + [""]
    for s in sections:
        md += [f"## {s['heading']}", ""] + [p + "\n" for p in s["paragraphs"]]
        md += [f"- {b}" for b in s["bullets"]] + [""]
    if asks:
        md += ["## Decision requested", ""] + [f"- {a}" for a in asks] + [""]
    md += ["---", "Indicative estimate based on inputs provided. Not financial advice. "
           "Validate with your Finance team. Figures are read from the workbook's own results.", ""]
    md_path = out_dir / "memo.md"
    md_path.write_text("\n".join(md), encoding="utf-8")

    body = "".join(
        f"<h2>{_esc(s['heading'])}</h2>"
        + "".join(f"<p>{_esc(p)}</p>" for p in s["paragraphs"])
        + (("<ul>" + "".join(f"<li>{_esc(b)}</li>" for b in s["bullets"]) + "</ul>") if s["bullets"] else "")
        for s in sections
    )
    ask_html = ("<h2>Decision requested</h2><ul>" + "".join(f"<li>{_esc(a)}</li>" for a in asks) + "</ul>") if asks else ""
    fact_html = "".join(f'<div class="kpi"><div class="l">{_esc(k)}</div><div class="v">{v}</div></div>' for k, v in facts)
    tk = {"TITLE": _esc(title), "AUDIENCE": _esc(audience), "KEY_FIGURES": fact_html,
          "MEMO_BODY": body, "ASKS": ask_html, "EDITION_NAME": _esc(values["edition_name"]),
          "ATTRIBUTION": _esc(attribution)}
    doc = Path(template_path or DEFAULT_MEMO_TEMPLATE).read_text(encoding="utf-8")
    end = doc.index("-->") + 3
    head, rest = doc[:end], doc[end:]
    for k, v in tk.items():
        rest = rest.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", rest)
    if left:
        raise ValueError(f"Template has unfilled tokens: {sorted(set(left))}")
    doc = head + rest
    html_path = out_dir / "memo.html"
    html_path.write_text(doc, encoding="utf-8")
    return html_path, md_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def inspect_workbook(path: Path, edition: str) -> dict:
    """Read-only status check: product, logic, version, and whether the file
    holds stored (recalculated) results. Reports no formulas or values."""
    res = check(path, edition)
    out = {"product": res["product"], "logic": res["logic"], "edition": edition,
           "edition_name": EDITION_NAMES.get(edition, ""), "version": res["version"],
           "pinned_version": res["pinned_version"], "version_ok": res["version_ok"],
           "blocking": res["blocking"], "differences": res["differences"], "recalculated": None}
    if not res["blocking"]:
        try:
            harvest_outputs(path, edition)
            out["recalculated"] = True
        except NotRecalculatedError:
            out["recalculated"] = False
    return out


def _cli() -> int:  # pragma: no cover
    import argparse

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("inspect")
    i.add_argument("--workbook", required=True)
    i.add_argument("--edition", required=True, choices=["ROI", "LOC"])
    h = sub.add_parser("harvest")
    h.add_argument("--workbook", required=True)
    h.add_argument("--edition", required=True, choices=["ROI", "LOC"])
    h.add_argument("--out-dir", required=True)
    h.add_argument("--accept-differences", action="store_true")
    r = sub.add_parser("render")
    r.add_argument("--values", required=True)
    r.add_argument("--memo", required=True)
    r.add_argument("--out-dir", required=True)
    r.add_argument("--template", default=str(DEFAULT_MEMO_TEMPLATE))
    r.add_argument("--attribution", default="Viksya — viksya.com")
    args = ap.parse_args()
    if args.cmd == "inspect":
        print(json.dumps(inspect_workbook(Path(args.workbook), args.edition), indent=2, ensure_ascii=False))
        return 0
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    if args.cmd == "harvest":
        ok, msg = verify(Path(args.workbook), args.edition, args.accept_differences)
        print(f"verify: {ok} — {msg}", file=sys.stderr)
        if not ok:
            return 1
        try:
            values = harvest_outputs(Path(args.workbook), args.edition)
        except NotRecalculatedError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        (out / "values.json").write_text(json.dumps(values, indent=2, default=str), encoding="utf-8")
        tokens = token_values(values)
        (out / "tokens.json").write_text(json.dumps(tokens, indent=2, ensure_ascii=False), encoding="utf-8")
        for line in required_disclosures(values):
            print(f"must-disclose: {line}", file=sys.stderr)
        print(str(out / "tokens.json"))
        return 0

    values = json.loads(Path(args.values).read_text(encoding="utf-8"))
    memo = json.loads(Path(args.memo).read_text(encoding="utf-8"))
    for w in lint_memo(memo):
        print(f"lint: {w}", file=sys.stderr)
    try:
        h, md = render_memo(memo, values, out, Path(args.template), args.attribution)
    except KeyError as e:
        print(f"error: {e}", file=sys.stderr)
        return 3
    print(h)
    print(md)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(_cli())

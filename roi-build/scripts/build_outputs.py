"""
roi.build — workbook writer and dashboard builder.

Self-contained for this skill (each Viksya skill repo stands alone).

Supports two separately-licensed Viksya products, selected by the user at
the start of the session ("edition"):

  ROI  = AI Investment ROI Calculator v1.1
  LOC  = AI Investment ROI Model v2.0 — Location-Adjusted Edition

Field mapping was recorded by reading the input-cell font colour
(FF0000FF) in the real workbooks and the row label immediately to the left
of each. If a future workbook version changes these addresses, verify()
refuses to write rather than writing into the wrong cell.

What this script does:
  * verify()               — confirms right product/edition, untouched formulas
  * write_session()        — writes confirmed inputs into labelled input cells
  * harvest_outputs()      — READ ONLY: reads values the workbook itself has
                             already computed (after recalculation)
  * inspect_workbook()     — READ ONLY: verification status plus labels, defaults and
                             dropdown lists taken from the user's own file
  * render_html_dashboard()— fills templates/dashboard-template.html from those values
  * build_excel_dashboard()— values-only branded Excel dashboard

What it never does: read, derive, reproduce or explain any formula in the
workbook. Results shown to the user are always the workbook's own cached
results, exactly as a person opening the file would see them.

Usage (CLI):
  python build_outputs.py inspect   --workbook in.xlsx --edition ROI|LOC          (JSON: status, labels, defaults, dropdowns)
  python build_outputs.py write     --session s.json --workbook in.xlsx --edition ROI|LOC --out-dir out/
  # recalculate out/<filled>.xlsx with LibreOffice / Excel, then:
  python build_outputs.py dashboard --workbook out/<filled>.xlsx --edition ROI|LOC --out-dir out/
"""

from __future__ import annotations

import base64
import re
import datetime as dt
import html
import json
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


# ---------------------------------------------------------------------------
# Field mapping
# ---------------------------------------------------------------------------

@dataclass
class FieldMap:
    sheet: str
    cells: dict


PROGRAM_CONFIG = FieldMap("⚙️ Program Config", {
    "program_name": "C4", "program_sponsor": "C5", "organization": "C6",
    "program_type": "C7", "program_description": "C8", "evaluation_date": "C9",
    "evaluation_horizon_years": "C12", "discount_rate": "C13",
    "annual_cost_inflation": "C14", "benefit_ramp_y1": "C15",
    "benefit_ramp_y2": "C16", "benefit_ramp_y3plus": "C17",
    "change_mgmt_buffer_pct": "C18", "risk_contingency_pct": "C19",
    "currency_symbol": "C20",
    "risk_high_complexity": "C23", "risk_vendor_dependency": "C24",
    "risk_novel_tech": "C25", "risk_change_mgmt": "C26",
    "risk_regulatory": "C27",
    "dev_cost_low_adj_pct": "C33", "dev_cost_high_adj_pct": "C34",
})

# Each cost line: (Year-0 one-time, Annual recurring)
COST_MODEL = FieldMap("💰 Cost Model", {
    "platform_licenses_setup": ("C5", "D5"),
    "systems_integration_api": ("C6", "D6"),
    "data_engineering_pipeline": ("C7", "D7"),
    "custom_model_dev": ("C8", "D8"),
    "infra_cloud_setup": ("C9", "D9"),
    "vendor_si_implementation_fee": ("C10", "D10"),
    "internal_it_labor_impl": ("C11", "D11"),
    "platform_saas_subscription": ("C13", "D13"),
    "cloud_infra_compute": ("C14", "D14"),
    "vendor_managed_service_fee": ("C15", "D15"),
    "internal_it_support": ("C16", "D16"),
    "model_retraining_mlops": ("C17", "D17"),
    "training_upskilling": ("C19", "D19"),
    "change_mgmt_program": ("C20", "D20"),
    "internal_program_mgmt": ("C21", "D21"),
    "communication_adoption": ("C22", "D22"),
    "governance_compliance_setup": ("C24", "D24"),
    "cybersecurity_privacy_assess": ("C25", "D25"),
    "legal_contractual": ("C26", "D26"),
})

# Full annual benefit, column C
BENEFITS_MODEL = FieldMap("📈 Benefits Model", {
    "fte_time_savings": "C5", "rework_reduction": "C6",
    "faster_cycle_times": "C7", "reduced_manual_reporting": "C8",
    "accelerated_decisions": "C9",
    "avoided_headcount_growth": "C11", "reduced_vendor_spend": "C12",
    "it_infra_cost_reduction": "C13", "reduced_waste": "C14",
    "license_consolidation": "C15",
    "revenue_faster_ttm": "C17", "sales_productivity": "C18",
    "customer_retention": "C19", "new_ai_enabled_revenue": "C20",
    "avoided_regulatory_fines": "C22", "reduced_fraud_security": "C23",
    "audit_readiness": "C24",
    "employee_experience": "C26", "brand_positioning": "C27",
    "data_monetization": "C28",
})

SCENARIO_LEVERS = FieldMap("🔀 What-If Scenarios", {
    # (Conservative, Base, Aggressive)
    "benefit_realization_adj_pct": ("C5", "D5", "E5"),
    "cost_overrun_adj_pct": ("C6", "D6", "E6"),
    "benefit_ramp_y1_pct": ("C7", "D7", "E7"),
    "benefit_ramp_y2_pct": ("C8", "D8", "E8"),
    "annual_cost_inflation_pct": ("C9", "D9", "E9"),
    "discount_rate": ("C10", "D10", "E10"),
    "risk_contingency_pct": ("C11", "D11", "E11"),
})

AI_NONLINEARITY = FieldMap("🔀 What-If Scenarios", {
    "extra_training_cycle_cost": "C30",
    "include_in_conservative": "C31",  # 1 = yes, 0 = no
})

GATE_PLANNER = FieldMap("🚪 Gate Planner", {
    # (Budget, Go probability)
    "gate_1": ("C5", "D5"), "gate_2": ("C6", "D6"), "gate_3": ("C7", "D7"),
})

# --- Location-Adjusted only ---

LOC_BENEFITS_EXTRA = FieldMap("📈 Benefits Model", {
    "new_customer_segment_revenue": "C33",
    "long_tail_revenue_uplift": "C34",
    "language_inclusion_retention": "C35",
    "extended_hours_value": "C36",
})
LOC_BENEFIT_TOGGLE_CELLS = {
    "new_customer_segment_revenue": "K33",
    "long_tail_revenue_uplift": "K34",
    "language_inclusion_retention": "K35",
    "extended_hours_value": "K36",
}
LOC_MARKET_CONFIG = FieldMap("🌍 Market Config", {
    "deployment_market": "C4",
    "currency_override": "C6",
    "usd_exchange_rate": "C8",
    "local_monthly_cost_of_role": "C11",
    "primary_language": "C17",
    "token_multiplier_override": "C18",
    "secondary_language": "C20",
    "secondary_language_pct": "C22",
})

# ---------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------


def write_field_map(ws, fmap: FieldMap, values: dict) -> list[str]:
    warnings: list[str] = []
    for key, val in values.items():
        if key not in fmap.cells:
            warnings.append(f"Unknown field '{key}' for sheet {fmap.sheet} — skipped.")
            continue
        addr = fmap.cells[key]
        if isinstance(addr, tuple):
            if not isinstance(val, (tuple, list)) or len(val) != len(addr):
                warnings.append(
                    f"Value for '{key}' needs {len(addr)} parts — skipped."
                )
                continue
            for a, v in zip(addr, val):
                if v is not None:
                    ws[a] = v
        else:
            ws[addr] = val
    return warnings


def validate_session(session: dict) -> list[str]:
    """Plausibility warnings only — never blocks. The interview asks the
    user to confirm anything flagged here."""
    w: list[str] = []
    pc = session.get("program_config", {})
    h = pc.get("evaluation_horizon_years")
    if h is not None and not (1 <= h <= 5):
        w.append("Evaluation horizon must be 1–5 years for this workbook.")
    for k in ("discount_rate", "annual_cost_inflation", "benefit_ramp_y1",
              "benefit_ramp_y2", "benefit_ramp_y3plus",
              "change_mgmt_buffer_pct", "risk_contingency_pct"):
        v = pc.get(k)
        if v is not None and not (0 <= v <= 1.5):
            w.append(f"{k}={v} looks outside a plausible 0–150% range — enter as a fraction (0.10 = 10%).")
    ramps = [pc.get(k) for k in ("benefit_ramp_y1", "benefit_ramp_y2", "benefit_ramp_y3plus")]
    if all(r is not None for r in ramps) and not (ramps[0] <= ramps[1] <= ramps[2]):
        w.append("Benefit ramp is not increasing year over year — confirm this is intended.")
    if pc.get("benefit_ramp_y1") is not None and pc["benefit_ramp_y1"] >= 1:
        w.append("100% benefit realisation in Year 1 is rarely credible — confirm.")
    for k in ("risk_high_complexity", "risk_vendor_dependency", "risk_novel_tech",
              "risk_change_mgmt", "risk_regulatory"):
        if k in pc and pc[k] not in (0, 1):
            w.append(f"{k} must be 0 or 1.")
    for k, v in session.get("costs", {}).items():
        if isinstance(v, (list, tuple)) and any(x is not None and x < 0 for x in v):
            w.append(f"Cost line '{k}' has a negative value.")
    for k, v in session.get("benefits", {}).items():
        if isinstance(v, (int, float)) and v < 0:
            w.append(f"Benefit line '{k}' is negative.")
    for g, v in session.get("gate_planner", {}).items():
        if isinstance(v, (list, tuple)) and len(v) == 2 and v[1] is not None and not (0 <= v[1] <= 1):
            w.append(f"{g}: go probability must be between 0 and 1.")
    nl = session.get("ai_nonlinearity", {})
    if nl.get("include_in_conservative") not in (None, 0, 1):
        w.append("include_in_conservative must be 0 or 1.")
    return w


def write_session(wb, session: dict, edition: str) -> list[str]:
    """Writes into labelled input cells of an already-verified workbook."""
    warnings = validate_session(session)
    warnings += write_field_map(wb[PROGRAM_CONFIG.sheet], PROGRAM_CONFIG, session.get("program_config", {}))
    warnings += write_field_map(wb[COST_MODEL.sheet], COST_MODEL, session.get("costs", {}))
    warnings += write_field_map(wb[BENEFITS_MODEL.sheet], BENEFITS_MODEL, session.get("benefits", {}))
    warnings += write_field_map(wb[SCENARIO_LEVERS.sheet], SCENARIO_LEVERS, session.get("scenario_levers", {}))
    warnings += write_field_map(wb[AI_NONLINEARITY.sheet], AI_NONLINEARITY, session.get("ai_nonlinearity", {}))
    warnings += write_field_map(wb[GATE_PLANNER.sheet], GATE_PLANNER, session.get("gate_planner", {}))

    loc_keys = ("benefits_extra", "benefit_toggles", "market_config")
    if edition == "ROI":
        for k in loc_keys:
            if session.get(k):
                warnings.append(
                    f"'{k}' belongs to the Location-Adjusted Edition and was ignored for the standard ROI Calculator."
                )
        return warnings

    params = wb["Parameters"]
    valid_markets = {params[f"B{r}"].value for r in range(4, 10) if params[f"B{r}"].value}
    valid_languages = {params[f"B{r}"].value for r in range(13, 24) if params[f"B{r}"].value}
    valid_toggles = {params[f"B{r}"].value for r in range(27, 30) if params[f"B{r}"].value}
    valid_currencies = {params[f"B{r}"].value for r in range(33, 39) if params[f"B{r}"].value}

    warnings += write_field_map(wb[LOC_BENEFITS_EXTRA.sheet], LOC_BENEFITS_EXTRA, session.get("benefits_extra", {}))

    bm = wb[LOC_BENEFITS_EXTRA.sheet]
    for key, val in session.get("benefit_toggles", {}).items():
        if key not in LOC_BENEFIT_TOGGLE_CELLS:
            warnings.append(f"Unknown benefit toggle '{key}' — skipped.")
        elif val not in valid_toggles:
            warnings.append(f"Toggle '{val}' for '{key}' isn't one of {sorted(valid_toggles)} — left unchanged.")
        else:
            bm[LOC_BENEFIT_TOGGLE_CELLS[key]] = val

    mc = dict(session.get("market_config", {}))
    for key, valid in (("deployment_market", valid_markets),
                       ("primary_language", valid_languages),
                       ("secondary_language", valid_languages),
                       ("currency_override", valid_currencies)):
        if key in mc and mc[key] not in (None, "") and mc[key] not in valid:
            warnings.append(f"{key} '{mc[key]}' isn't one of the workbook's options {sorted(valid)} — left unchanged.")
            mc.pop(key)
    warnings += write_field_map(wb[LOC_MARKET_CONFIG.sheet], LOC_MARKET_CONFIG, mc)
    return warnings


# ---------------------------------------------------------------------------
# Inspect: read labels, defaults and dropdown lists from the user's own file
# ---------------------------------------------------------------------------

def _dropdown_options(wb, ws, addr: str):
    """Returns the list options for a cell's data validation, or None."""
    for dv in ws.data_validations.dataValidation:
        if dv.type != "list" or addr not in dv.sqref:
            continue
        f = (dv.formula1 or "").strip()
        if f.startswith('"'):
            return [x.strip() for x in f.strip('"').split(",")]
        try:
            ref = f.lstrip("=")
            sheet_part, rng = ref.rsplit("!", 1)
            tws = wb[sheet_part.strip("'")]
            return [c.value for row in tws[rng.replace("$", "")] for c in row if c.value is not None]
        except Exception:  # noqa: BLE001
            return None
    return None


def _label(ws, addr: str) -> str:
    row = ws[addr].row
    for col in ("B", "A"):
        v = ws[f"{col}{row}"].value
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _sections(edition: str):
    secs = [
        ("program_config", PROGRAM_CONFIG), ("costs", COST_MODEL), ("benefits", BENEFITS_MODEL),
        ("scenario_levers", SCENARIO_LEVERS), ("ai_nonlinearity", AI_NONLINEARITY),
        ("gate_planner", GATE_PLANNER),
    ]
    if edition == "LOC":
        secs += [("market_config", LOC_MARKET_CONFIG), ("benefits_extra", LOC_BENEFITS_EXTRA)]
    return secs


def inspect_workbook(path: Path, edition: str) -> dict:
    """Read-only. Returns verification status plus an interview pack taken
    from the user's own workbook: the label beside each input cell, the
    value currently in it (the workbook's default) and any dropdown list.
    Formula cells are never read or reported."""
    res = check(path, edition)
    out = {
        "product": res["product"], "logic": res["logic"], "edition": edition,
        "edition_name": EDITION_NAMES.get(edition, ""), "version": res["version"],
        "pinned_version": res["pinned_version"], "version_ok": res["version_ok"],
        "blocking": res["blocking"], "differences": res["differences"], "fields": [],
    }
    if res["blocking"]:
        return out
    wb = openpyxl.load_workbook(path, data_only=False)
    for section, fmap in _sections(edition):
        ws = wb[fmap.sheet]
        for key, addr in fmap.cells.items():
            addrs = list(addr) if isinstance(addr, tuple) else [addr]
            parts = []
            for a in addrs:
                c = ws[a]
                parts.append({
                    "cell": a, "default": None if _is_formula(c) else (c.value.isoformat() if hasattr(c.value, "isoformat") else c.value),
                    "options": _dropdown_options(wb, ws, a),
                    "is_formula": _is_formula(c),
                })
            out["fields"].append({"section": section, "key": key, "sheet": fmap.sheet,
                                  "label": _label(ws, addrs[0]), "parts": parts})
    if edition == "LOC":
        ws = wb[LOC_BENEFITS_EXTRA.sheet]
        for key, a in LOC_BENEFIT_TOGGLE_CELLS.items():
            out["fields"].append({"section": "benefit_toggles", "key": key, "sheet": ws.title,
                                  "label": _label(ws, a), "parts": [{
                                      "cell": a, "default": ws[a].value,
                                      "options": _dropdown_options(wb, ws, a) or
                                      [wb["Parameters"][f"B{r}"].value for r in range(27, 30)],
                                      "is_formula": False}]})
    return out


# ---------------------------------------------------------------------------
# Read-only harvest of already-computed values
# ---------------------------------------------------------------------------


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


def _cumulative_svg(cum: list) -> str:
    vals = [v for v in cum if isinstance(v, (int, float))]
    if len(vals) < 2:
        return ""
    w, h, pad = 520, 170, 28
    lo, hi = min(min(vals), 0), max(max(vals), 0)
    span = (hi - lo) or 1
    bw = (w - 2 * pad) / len(cum)
    zero_y = pad + (hi - 0) / span * (h - 2 * pad)
    bars = []
    for i, v in enumerate(cum):
        if not isinstance(v, (int, float)):
            continue
        y = pad + (hi - max(v, 0)) / span * (h - 2 * pad)
        bh = abs(v) / span * (h - 2 * pad)
        colour = "#1f6f4a" if v >= 0 else "#a33a3a"
        bars.append(
            f'<rect x="{pad + i * bw + 6:.1f}" y="{y:.1f}" width="{bw - 12:.1f}" '
            f'height="{max(bh, 1):.1f}" fill="{colour}"/>'
            f'<text x="{pad + i * bw + bw / 2:.1f}" y="{h - 8}" text-anchor="middle" '
            f'font-size="11" fill="#555">Y{i}</text>'
        )
    return (
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Cumulative net cash flow by year" '
        f'style="width:100%;max-width:{w}px">'
        f'<line x1="{pad}" x2="{w - pad}" y1="{zero_y:.1f}" y2="{zero_y:.1f}" stroke="#999"/>'
        + "".join(bars) + "</svg>"
    )


DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "dashboard-template.html"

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


def render_html_dashboard(values: dict, out_path: Path, template_path: Path | None = None,
                          attribution: str = "Viksya — viksya.com") -> None:
    p, m, cf = values["program"], values["metrics"], values["cash_flow"]
    sym = p.get("currency") or "$"
    title = f"{p.get('name') or 'AI Program'} — ROI Dashboard"

    kpis = [
        ("Net present value", fmt_money(m["npv"], sym)),
        ("IRR", fmt_pct(m["irr"])), ("5-year ROI", fmt_pct(m["roi_5yr"])),
        ("Payback (approx.)", fmt_years(m["payback_years"])),
        ("Benefit-to-cost", fmt_x(m["bcr"])),
        ("Net value (5-yr)", fmt_money(m["net_value"], sym)),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="l">{_esc(k)}</div><div class="v">{v}</div></div>' for k, v in kpis
    )

    def cf_row(label, key):
        cells = "".join(f"<td>{fmt_money(v, sym)}</td>" for v in cf[key])
        tot = cf["totals"].get({"costs": "costs", "benefits": "benefits", "net": "net"}.get(key, ""), None)
        return f"<tr><td>{label}</td>{cells}<td>{fmt_money(tot, sym) if tot is not None else ''}</td></tr>"

    cf_html = (
        "<table><thead><tr><th></th>" + "".join(f"<th>{_esc(y)}</th>" for y in cf["years"])
        + "<th>Total</th></tr></thead><tbody>"
        + cf_row("Total costs", "costs") + cf_row("Total benefits", "benefits")
        + cf_row("Net cash flow", "net")
        + "<tr><td>Cumulative net</td>" + "".join(f"<td>{fmt_money(v, sym)}</td>" for v in cf["cumulative"]) + "<td></td></tr>"
        + "</tbody></table>"
    )

    sc = values["scenarios"]
    sc_html = (
        "<table><thead><tr><th></th><th>Conservative</th><th>Base case</th><th>Aggressive</th></tr></thead><tbody>"
        + "".join(
            f"<tr><td>{label}</td>" + "".join(f"<td>{fmt(sc[s][key], sym) if fmt is fmt_money else fmt(sc[s][key])}</td>" for s in ("conservative", "base", "aggressive")) + "</tr>"
            for label, key, fmt in (
                ("5-year benefits", "benefits", fmt_money), ("5-year costs", "costs", fmt_money),
                ("Net value", "net_value", fmt_money), ("Approx. 5-year ROI", "roi", fmt_pct),
                ("Benefit-to-cost", "bcr", fmt_x))
        )
        + "<tr><td>Signal</td>" + "".join(f"<td>{_esc(sc[s]['signal'])}</td>" for s in ("conservative", "base", "aggressive")) + "</tr>"
        + "</tbody></table>"
    )

    nl = values["ai_nonlinearity"]
    nl_html = ""
    if nl.get("adj_cost") is not None:
        nl_html = (
            f'<p class="note">AI-adjusted Conservative (extra model training cycle '
            f'{"included" if nl.get("included") == 1 else "not included"}): total cost '
            f'{fmt_money(nl["adj_cost"], sym)}, net value {fmt_money(nl["adj_net_value"], sym)}, '
            f'ROI {fmt_pct(nl["adj_roi"])}. {_esc(nl["adj_signal"])}</p>'
        )

    gs = values["gate_summary"]
    gate_rows = "".join(
        f"<tr><td>{_esc(g['gate'])}</td><td>{fmt_money(g['budget'], sym)}</td><td>{fmt_pct(g['go_probability'])}</td>"
        f"<td>{fmt_money(g['expected_investment'], sym)}</td></tr>" for g in values["gates"]
    )
    gate_html = (
        "<table><thead><tr><th>Gate</th><th>Budget</th><th>Go probability</th><th>Expected investment</th></tr></thead>"
        f"<tbody>{gate_rows}</tbody></table>"
        f'<p class="note">Risk-adjusted expected investment {fmt_money(gs["risk_adjusted_expected"], sym)}; '
        f'maximum if all gates pass {fmt_money(gs["maximum"], sym)}; full upfront commitment '
        f'{fmt_money(gs["full_commitment"], sym)}; saving from staging {fmt_money(gs["saving"], sym)} ({fmt_pct(gs["saving_pct"])}).</p>'
    )

    co, dv = values["capex_opex"], values["dev_cost"]
    loc_html = ""
    if values["edition"] == "LOC" and values.get("location"):
        L = values["location"]
        loc_html = (
            "<h2>Market context</h2><table><tbody>"
            f"<tr><td>Deployment market</td><td>{_esc(L['market'])}</td></tr>"
            f"<tr><td>Primary language</td><td>{_esc(L['primary_language'])}</td></tr>"
            f"<tr><td>Blended token cost multiplier</td><td>{_esc(L['blended_token_multiplier'])}</td></tr>"
            f"<tr><td>Substitution ratio (human cost ÷ AI cost)</td><td>{fmt_x(L['substitution_ratio'])}</td></tr>"
            f"<tr><td>Expansion benefits share of total benefits</td><td>{fmt_pct(L['expansion_share'])}</td></tr>"
            "</tbody></table>"
            f'<p class="note">{_esc(L.get("expansion_note") or "")}</p>'
        )

    inv_html = (
        "<table><tbody>"
        f"<tr><td>Capital investment (Year 0, one-time)</td><td>{fmt_money(co['capex_year0'], sym)}</td></tr>"
        f"<tr><td>Average annual run cost</td><td>{fmt_money(co['avg_annual_run_cost'], sym)}</td></tr>"
        f"<tr><td>Run cost as share of total investment</td><td>{fmt_pct(co['run_cost_pct_of_total'])}</td></tr>"
        f"<tr><td>Development cost range (low / base / high)</td><td>{fmt_money(dv['low'], sym)} / {fmt_money(dv['base'], sym)} / {fmt_money(dv['high'], sym)}</td></tr>"
        f"<tr><td>Program risk rating</td><td>{_esc(p['risk_rating'])}</td></tr></tbody></table>"
    )
    market_html = loc_html.replace("<h2>Market context</h2>", "<h2>Market context</h2>", 1)
    tokens = {
        "TITLE": _esc(title),
        "SUBTITLE": f"{_esc(p.get('organization') or '')} · Sponsor: {_esc(p.get('sponsor') or '—')} · {_esc(values['edition_name'])}",
        "KPIS": kpi_html,
        "RECOMMENDATION": _esc(values.get("recommendation")),
        "CASHFLOW_TABLE": cf_html,
        "CHART": _cumulative_svg(cf["cumulative"]),
        "SCENARIO_TABLE": sc_html,
        "NONLINEARITY_NOTE": nl_html,
        "INVESTMENT_TABLE": inv_html,
        "GATES": gate_html,
        "MARKET_SECTION": market_html,
        "ATTRIBUTION": _esc(attribution),
    }
    tpl_path = Path(template_path) if template_path else DEFAULT_TEMPLATE
    doc = tpl_path.read_text(encoding="utf-8")
    # drop the manual-fill header comment's token mentions from substitution
    head_end = doc.index("-->") + 3
    comment, body_doc = doc[:head_end], doc[head_end:]
    for k, v in tokens.items():
        body_doc = body_doc.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", body_doc)
    if left:
        raise ValueError(f"Template has unfilled tokens: {sorted(set(left))}")
    out = comment + body_doc
    out = out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    Path(out_path).write_text(out, encoding="utf-8")


def _num_fmt(sym: str) -> str:
    if not sym:
        return "#,##0;-#,##0"
    lit = sym + (" " if sym[-1].isalpha() else "")
    return f'"{lit}"#,##0;-"{lit}"#,##0'


def build_excel_dashboard(values: dict, out_path: Path, logo_path: Path | None = None,
                          attribution: str = "Viksya — viksya.com") -> None:
    """Values-only branded workbook. No formulas, no links to the source file."""
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    NAVY = "1B2A4A"
    p, m, cf, sc = values["program"], values["metrics"], values["cash_flow"], values["scenarios"]
    sym = p.get("currency") or "$"
    money = _num_fmt(sym)
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="DCDDE4")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    hfont = Font(bold=True, color="FFFFFF", name="Calibri")
    hfill = PatternFill("solid", fgColor=NAVY)
    lfill = PatternFill("solid", fgColor="EEEEF3")

    def banner(ws, title, sub):
        ws.sheet_view.showGridLines = False
        for r in (1, 2):
            for c in range(1, 10):
                ws.cell(r, c).fill = hfill
        ws["A1"] = title
        ws["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws["A2"] = sub
        ws["A2"].font = Font(size=10, color="DCDDE4")
        ws.row_dimensions[1].height = 30
        if logo_path and Path(logo_path).exists():
            img = XLImage(str(logo_path))
            ratio = 36 / img.height
            img.height, img.width = 36, int(img.width * ratio)
            ws.add_image(img, "H1")

    def header(ws, row, labels, col=1):
        for i, t in enumerate(labels):
            c = ws.cell(row, col + i, t)
            c.font, c.fill, c.border = hfont, hfill, box
            c.alignment = Alignment(horizontal="center" if i else "left")

    def put(ws, row, col, v, fmt=None, bold=False):
        c = ws.cell(row, col, v)
        c.border = box
        if bold:
            c.font = Font(bold=True)
        if fmt and isinstance(v, (int, float)):
            c.number_format = fmt
        if col > 1:
            c.alignment = Alignment(horizontal="right")
        return c

    sub = f"{p.get('organization') or ''} · Sponsor: {p.get('sponsor') or '—'} · {values['edition_name']}"
    ws = wb.active
    ws.title = "Summary"
    banner(ws, f"{p.get('name') or 'AI Program'} — ROI Dashboard", sub)
    header(ws, 4, ["Headline measure", "Result"])
    rows = [("Net present value", m["npv"], money), ("IRR", m["irr"], "0.0%"),
            ("5-year ROI", m["roi_5yr"], "0.0%"), ("Payback (approx., years)", m["payback_years"], "0.0"),
            ("Benefit-to-cost", m["bcr"], '0.00"x"'), ("Net value (5-yr)", m["net_value"], money)]
    for i, (k, v, f) in enumerate(rows, 5):
        put(ws, i, 1, k, bold=True).fill = lfill
        put(ws, i, 2, v, f)
    ws["A12"] = "Workbook recommendation"
    ws["A12"].font = Font(bold=True)
    ws["A13"] = values.get("recommendation") or ""
    ws["A13"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A13:F15")
    ws["A17"] = ("Indicative estimate based on inputs provided. Not financial advice. "
                 "Validate with your Finance team.")
    ws["A18"] = f"Values only, read from the workbook's own results. Prepared with the roi.build companion skill. {attribution}"
    for a in ("A17", "A18"):
        ws[a].font = Font(size=9, italic=True, color="5C5F6E")
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 20

    ws = wb.create_sheet("Cash flow")
    banner(ws, "Cash flow by year", sub)
    header(ws, 4, [""] + [str(y) for y in cf["years"]] + ["Total"])
    for r, (lab, key, tk) in enumerate((("Total costs", "costs", "costs"), ("Total benefits", "benefits", "benefits"),
                                        ("Net cash flow", "net", "net")), 5):
        put(ws, r, 1, lab, bold=True)
        for i, v in enumerate(cf[key]):
            put(ws, r, 2 + i, v, money)
        put(ws, r, 2 + len(cf[key]), cf["totals"].get(tk), money)
    put(ws, 8, 1, "Cumulative net", bold=True)
    for i, v in enumerate(cf["cumulative"]):
        put(ws, 8, 2 + i, v, money)
    ws.column_dimensions["A"].width = 24
    for i in range(2, 12):
        ws.column_dimensions[chr(64 + i)].width = 16

    ws = wb.create_sheet("Scenarios")
    banner(ws, "Scenarios", sub)
    header(ws, 4, ["", "Conservative", "Base case", "Aggressive"])
    for r, (lab, key, f) in enumerate((("5-year benefits", "benefits", money), ("5-year costs", "costs", money),
                                       ("Net value", "net_value", money), ("Approx. 5-year ROI", "roi", "0.0%"),
                                       ("Benefit-to-cost", "bcr", '0.00"x"'), ("Signal", "signal", None)), 5):
        put(ws, r, 1, lab, bold=True)
        for i, s in enumerate(("conservative", "base", "aggressive")):
            put(ws, r, 2 + i, sc[s][key], f)
    nl = values["ai_nonlinearity"]
    if nl.get("adj_cost") is not None:
        ws["A12"] = "AI-adjusted Conservative"
        ws["A12"].font = Font(bold=True)
        header(ws, 13, ["Total cost", "Net value", "ROI", "Signal"])
        put(ws, 14, 1, nl["adj_cost"], money); put(ws, 14, 2, nl["adj_net_value"], money)
        put(ws, 14, 3, nl["adj_roi"], "0.0%"); put(ws, 14, 4, nl["adj_signal"])
    ws.column_dimensions["A"].width = 26
    for c in "BCD":
        ws.column_dimensions[c].width = 22

    ws = wb.create_sheet("Investment")
    banner(ws, "Investment structure and staged funding", sub)
    co, dv, gs = values["capex_opex"], values["dev_cost"], values["gate_summary"]
    header(ws, 4, ["Measure", "Value"])
    inv = [("Capital investment (Year 0)", co["capex_year0"], money), ("Average annual run cost", co["avg_annual_run_cost"], money),
           ("Run cost share of total investment", co["run_cost_pct_of_total"], "0.0%"),
           ("Development cost: low", dv["low"], money), ("Development cost: base", dv["base"], money),
           ("Development cost: high", dv["high"], money), ("Program risk rating", p["risk_rating"], None)]
    for i, (k, v, f) in enumerate(inv, 5):
        put(ws, i, 1, k, bold=True); put(ws, i, 2, v, f)
    header(ws, 14, ["Gate", "Budget", "Go probability", "Expected investment"])
    for i, g in enumerate(values["gates"], 15):
        put(ws, i, 1, g["gate"]); put(ws, i, 2, g["budget"], money)
        put(ws, i, 3, g["go_probability"], "0.0%"); put(ws, i, 4, g["expected_investment"], money)
    r = 15 + len(values["gates"]) + 1
    for k, v, f in (("Risk-adjusted expected investment", gs["risk_adjusted_expected"], money),
                    ("Maximum if all gates pass", gs["maximum"], money),
                    ("Full upfront commitment", gs["full_commitment"], money),
                    ("Saving from staging", gs["saving"], money), ("Saving %", gs["saving_pct"], "0.0%")):
        put(ws, r, 1, k, bold=True); put(ws, r, 2, v, f); r += 1
    if values["edition"] == "LOC" and values.get("location"):
        L = values["location"]
        r += 1
        header(ws, r, ["Market context", "Value"]); r += 1
        for k, v, f in (("Deployment market", L["market"], None), ("Primary language", L["primary_language"], None),
                        ("Blended token cost multiplier", L["blended_token_multiplier"], None),
                        ("Substitution ratio", L["substitution_ratio"], '0.00"x"'),
                        ("Expansion benefits share", L["expansion_share"], "0.0%")):
            put(ws, r, 1, k, bold=True); put(ws, r, 2, v, f); r += 1
    ws.column_dimensions["A"].width = 38
    for c in "BCD":
        ws.column_dimensions[c].width = 22
    wb.save(out_path)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _cli() -> int:  # pragma: no cover
    import argparse

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    root = Path(__file__).resolve().parent.parent
    for name in ("inspect", "write", "dashboard"):
        s = sub.add_parser(name)
        s.add_argument("--workbook", required=True)
        s.add_argument("--edition", required=True, choices=["ROI", "LOC"])
        s.add_argument("--accept-differences", action="store_true",
                       help="Proceed with an edited or different-version file after the user has been told.")
        if name != "inspect":
            s.add_argument("--out-dir", required=True)
        if name == "write":
            s.add_argument("--session", required=True)
        if name == "dashboard":
            s.add_argument("--logo", default=str(root / "assets" / "viksya-logo.png"))
            s.add_argument("--template", default=str(DEFAULT_TEMPLATE))
            s.add_argument("--attribution", default="Viksya — viksya.com")
    args = ap.parse_args()
    wbp = Path(args.workbook)

    if args.cmd == "inspect":
        print(json.dumps(inspect_workbook(wbp, args.edition), indent=2, default=str, ensure_ascii=False))
        return 0

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ok, msg = verify(wbp, args.edition, args.accept_differences)
    print(f"verify: {ok} — {msg}", file=sys.stderr)
    if not ok:
        return 1

    if args.cmd == "write":
        session = json.loads(Path(args.session).read_text(encoding="utf-8"))
        if "evaluation_date" in session.get("program_config", {}):
            v = session["program_config"]["evaluation_date"]
            if isinstance(v, str):
                session["program_config"]["evaluation_date"] = dt.date.fromisoformat(v)
        wb = openpyxl.load_workbook(wbp)
        warnings = write_session(wb, session, args.edition)
        target = out / f"{wbp.stem}_filled.xlsx"
        wb.save(target)
        for w in warnings:
            print(f"warning: {w}", file=sys.stderr)
        print(str(target))
        print("NEXT: recalculate this file (Excel, or LibreOffice headless) before running 'dashboard'.", file=sys.stderr)
    else:
        try:
            values = harvest_outputs(wbp, args.edition)
        except NotRecalculatedError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        (out / "dashboard_values.json").write_text(json.dumps(values, indent=2, default=str), encoding="utf-8")
        render_html_dashboard(values, out / "dashboard.html", Path(args.template), args.attribution)
        build_excel_dashboard(values, out / "dashboard.xlsx", Path(args.logo), args.attribution)
        print(str(out / "dashboard.html"))
        print(str(out / "dashboard.xlsx"))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(_cli())

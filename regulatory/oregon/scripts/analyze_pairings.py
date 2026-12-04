#!/usr/bin/env python3
"""
BC-006.5 — Oregon Prioritized List diagnosis-to-procedure pairing analysis.

Follows the prespecified protocol:
  baseline/insurance-policies/oregon-pairing-protocol.md
  (repo ginalyncox/heds-beyond-classification)

Method, per protocol:
  * Parse the OFFICIAL versioned placement files published by the Oregon
    Health Authority / Health Evidence Review Commission (HERC) in the
    "Prioritized List Docs" library at oregon.gov (the searchable list is
    explicitly NOT the official placement file and is not used).
  * Normalize codes without losing leading zeros; deduplicate code-line
    pairs; retain multiple placements.
  * Join diagnosis and procedure placements BY LINE within the same
    policy version; intersect shared lines with the funded range.
  * October 1, 2026 funded range: lines 1-470 (OAR 410-141-3830 as
    amended by Permanent Administrative Order DMAP 39-2026, filed
    2026-09-29, effective 2026-10-01: the October 1, 2026 Prioritized
    List is "funded through line 470").
  * The 2026 funding cutoff is NOT applied to the January 1, 2027
    benefit structure (protocol: "2027 benefit reform requires separate
    rules, not reuse of 470 cutoff").
  * Missing or ambiguous input is classified "unknown", never negative.
  * Guideline notes, exceptions and alternative coverage mechanisms
    (diagnostic / ancillary code groups, EPSDT) are recorded separately
    from the line-pairing result.
  * List placement is not actual payment, denial, or guaranteed
    coverage; no such claim is made anywhere in the outputs.

Inputs (not redistributed with this script; see source-manifest.tsv):
  <sources>/10-1-2026 Prioritized List ICD-10-CM with decimal.txt
  <sources>/10-1-2026 CPT-4-HCPCS.txt
  <sources>/10-1-2026 Prioritized List Condition and Treatment descriptions.txt
  <sources>/10-1-2026 Guideline Mapping.txt
  <sources>/2-1-2026 ... (same family; historical comparator)
  <sources>/1-1-2027 ... (same family; 2027 implementation files)
  <sources>/socrata-group-1119-extracts.json  (Group 1119 Diagnostic
        Procedure Codes, data.oregon.gov dataset 74vi-r5ii, raw API
        responses concatenated, one JSON array per queried code)
  <sources>/socrata-group-6060-extracts.json  (Group 6060 Ancillary
        Services, dataset fq2m-i6ix)
  <sources>/socrata-group-6032-extracts.json  (Group 6032 Diagnostic
        Workup File, dataset 9pw8-pm6p)

Outputs (written next to this script's ../ directory):
  diagnosis-placements.tsv, procedure-placements.tsv, pairing-results.tsv

Manual validation (protocol: every pilot code validated against the
official source by direct inspection) was performed by the analyst on
2026-12-03 against the official October 1, 2026 Prioritized List PDF
(line 141 and line 639 blocks read in full) and the Socrata group
responses; the per-procedure outcomes are recorded in MANUAL_VALIDATION
below and emitted in pairing-results.tsv.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
DEFAULT_SOURCES = HERE.parents[3] / "sources"          # bc-oregon/sources
OUTDIR = HERE.parents[1]                                # regulatory/oregon
SOURCES = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCES

DIAGNOSES = {
    "Q79.62": "hEDS (hypermobile Ehlers-Danlos syndrome)",
    "M35.7": "HSD (hypermobility syndrome / hypermobility spectrum disorder)",
}
PROCEDURES = {
    "97161": "PT evaluation, low complexity",
    "97162": "PT evaluation, moderate complexity",
    "97163": "PT evaluation, high complexity",
    "97110": "Therapeutic procedure (therapeutic exercises)",
    "97112": "Neuromuscular re-education",
    "97140": "Manual therapy techniques",
    "97165": "OT evaluation, low complexity",
    "97166": "OT evaluation, moderate complexity",
    "97167": "OT evaluation, high complexity",
    "93306": "Echocardiography, transthoracic, complete",
    "K0005": "Ultralightweight wheelchair",
    "K0008": "Custom manual wheelchair/base",
}
VERSIONS = {
    "2026-10-01": {
        "prefix": "10-1-2026", "status": "adopted",
        "funded_max": 470,  # OAR 410-141-3830 (DMAP 39-2026)
    },
    "2026-02-01": {
        "prefix": "2-1-2026", "status": "adopted (superseded 2026-10-01)",
        "funded_max": 470,  # same funding level, OHP Q&A page
    },
    "2027-01-01": {
        "prefix": "1-1-2027",
        "status": "published official version 2026-12-01; adoption-by-rule not verified as of 2026-12-03",
        "funded_max": None,  # 2026 cutoff NOT applied to 2027 structure
    },
}
PRIMARY = "2026-10-01"


def load_placements(path):
    """Parse a HERC placement .txt: header 'Line\\tCode', one pair per row.
    Returns {code: set(lines)} with duplicates removed (protocol:
    deduplicate code-line pairs, retain multiple placements)."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        header = fh.readline()
        assert header.strip().split("\t")[:2] == ["Line", "Code"], header
        for row in fh:
            parts = row.rstrip("\n").split("\t")
            if len(parts) < 2 or not parts[0]:
                continue
            line, code = int(parts[0]), parts[1].strip()
            out.setdefault(code, set()).add(line)
    return out


def load_descriptions(path):
    """Condition/Treatment descriptions: 'Line\\tCondition\\tTreatment'."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        fh.readline()
        for row in fh:
            parts = row.rstrip("\n").split("\t")
            if len(parts) >= 3 and parts[0].isdigit():
                out[int(parts[0])] = (parts[1].strip(), parts[2].strip())
    return out


def load_guideline_mapping(path):
    """Guideline Mapping.txt: CSV 'GLNote,Line' -> {line: [notes]}."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        fh.readline()
        for row in fh:
            parts = row.strip().split(",")
            if len(parts) == 2 and parts[1].isdigit():
                out.setdefault(int(parts[1]), []).append(parts[0])
    return out


def load_group_extracts(path):
    """Socrata extracts: one JSON array per line (one per queried code).
    Returns {code: [records]} for non-empty responses. 'Current' group
    membership = a record whose dte_end starts with 2299-12-31."""
    found = {}
    text = Path(path).read_text(encoding="utf-8")
    dec = json.JSONDecoder()
    idx = 0
    while idx < len(text):
        while idx < len(text) and text[idx] not in "[{":
            idx += 1
        if idx >= len(text):
            break
        obj, end = dec.raw_decode(text, idx)
        idx = end
        if isinstance(obj, list):  # error objects (dicts) are skipped
            for rec in obj:
                code = rec.get("cde_proc") or rec.get("cde_diag")
                found.setdefault(code, []).append(rec)
    return found


def is_current(records):
    return any(r.get("dte_end", "").startswith("2299") for r in records)


# --- Alternative coverage mechanisms (recorded SEPARATELY from pairing) ---
GROUP_NOTES = {
    "93306": ("Group 1119 Diagnostic Procedure Codes (data.oregon.gov "
              "74vi-r5ii): current member since 2009-01-01; group rule: "
              "covered when billed with a current Diagnostic Workup File "
              "(Group 6032) diagnosis. Neither Q79.62 nor M35.7 is a "
              "current DWF member (checked 2026-12-03). Guideline Note "
              "135 separately states diagnostic echocardiograms for EDS "
              "are covered when medically necessary to make a diagnosis, "
              "and vascular-EDS monitoring echocardiograms no more than "
              "once per year unless symptomatic or known cardiovascular "
              "disease. Diagnostic Guideline D3 addresses echocardiograms "
              "with contrast."),
    "K0005": ("Group 6060 Ancillary Services (data.oregon.gov fq2m-i6ix): "
              "current member since 2017-01-01; group rule: ancillary "
              "codes are covered when medically appropriate and (1) part "
              "of the care for a funded ('above the line') condition, or "
              "(2) part of a covered diagnostic workup."),
    "K0008": ("Group 6060 Ancillary Services (data.oregon.gov fq2m-i6ix): "
              "current member since 2017-01-01; same ancillary rule as "
              "K0005."),
}
THERAPY_GUIDELINE = ("Guideline Note 6, Rehabilitative and Habilitative "
                     "Therapies, applies to the lines carrying these "
                     "codes (30 visits/year rehabilitative + 30/year "
                     "habilitative, criteria A-D). Lines 141 and 639 are "
                     "not among Guideline Note 6's lines.")

MANUAL_VALIDATION = {
    # Verified 2026-12-03 by direct inspection of the official sources.
    "97161": "PASS - raw rows inspected in 10-1-2026 CPT-4-HCPCS.txt; line 141 and line 639 blocks of the official List PDF read in full: code absent from both lines",
    "97162": "PASS - same inspection as 97161",
    "97163": "PASS - same inspection as 97161",
    "97110": "PASS - same inspection as 97161",
    "97112": "PASS - same inspection as 97161",
    "97140": "PASS - same inspection as 97161",
    "97165": "PASS - same inspection as 97161",
    "97166": "PASS - same inspection as 97161",
    "97167": "PASS - same inspection as 97161",
    "93306": "PASS - absent from 10-1-2026 CPT-4-HCPCS.txt (full-file grep, 0 rows) and from List PDF lines 141/639; present as current member of Socrata Group 1119 (API response inspected)",
    "K0005": "PASS - no K-code rows exist in 10-1-2026 CPT-4-HCPCS.txt (grep 'K000' = 0); present as current member of Socrata Group 6060 (API response inspected)",
    "K0008": "PASS - same inspection as K0005",
}


def main():
    data = {}
    for version, cfg in VERSIONS.items():
        p = cfg["prefix"]
        data[version] = {
            "dx": load_placements(SOURCES / f"{p} Prioritized List ICD-10-CM with decimal.txt"),
            "px": load_placements(SOURCES / f"{p} CPT-4-HCPCS.txt"),
            "desc": load_descriptions(SOURCES / f"{p} Prioritized List Condition and Treatment descriptions.txt"),
            "gl": load_guideline_mapping(SOURCES / f"{p} Guideline Mapping.txt"),
        }
    grp1119 = load_group_extracts(SOURCES / "socrata-group-1119-extracts.json")
    grp6060 = load_group_extracts(SOURCES / "socrata-group-6060-extracts.json")
    grp6032 = load_group_extracts(SOURCES / "socrata-group-6032-extracts.json")

    # ---- diagnosis-placements.tsv ----
    rows = ["version\teffective_date\tstatus\tdiagnosis_code\tstudy_label\tline\tcondition\ttreatment\tfunded_under_version_rule\tguideline_notes\tsource_file"]
    for version, cfg in VERSIONS.items():
        d = data[version]
        for code, label in DIAGNOSES.items():
            for line in sorted(d["dx"].get(code, [])):
                cond, treat = d["desc"].get(line, ("", ""))
                if cfg["funded_max"] is None:
                    funded = "not_applicable_2027_structure"
                else:
                    funded = "funded" if line <= cfg["funded_max"] else "unfunded"
                notes = ";".join(f"GN {n}" for n in d["gl"].get(line, [])) or "none"
                rows.append("\t".join([version, version, cfg["status"], code, label,
                                       str(line), cond, treat, funded, notes,
                                       f"{cfg['prefix']} Prioritized List ICD-10-CM with decimal.txt"]))
    (OUTDIR / "diagnosis-placements.tsv").write_text("\n".join(rows) + "\n")

    # ---- procedure-placements.tsv ----
    rows = ["version\teffective_date\tstatus\tprocedure_code\tstudy_label\tline\tcondition\ttreatment\tfunded_under_version_rule\tplacement_type\tsource_file"]
    for version, cfg in VERSIONS.items():
        d = data[version]
        for code, label in PROCEDURES.items():
            lines = sorted(d["px"].get(code, []))
            if lines:
                for line in lines:
                    cond, treat = d["desc"].get(line, ("", ""))
                    if cfg["funded_max"] is None:
                        funded = "not_applicable_2027_structure"
                    else:
                        funded = "funded" if line <= cfg["funded_max"] else "unfunded"
                    rows.append("\t".join([version, version, cfg["status"], code, label,
                                           str(line), cond, treat, funded,
                                           "prioritized_list_line",
                                           f"{cfg['prefix']} CPT-4-HCPCS.txt"]))
            else:
                mech = ("diagnostic_procedure_group_1119" if code in grp1119 and is_current(grp1119[code])
                        else "ancillary_group_6060" if code in grp6060 and is_current(grp6060[code])
                        else "no_placement_located")
                rows.append("\t".join([version, version, cfg["status"], code, label,
                                       "", "", "", "not_applicable_no_line_placement",
                                       mech,
                                       "data.oregon.gov Socrata groups 1119/6060 (see source-manifest)"]))
    (OUTDIR / "procedure-placements.tsv").write_text("\n".join(rows) + "\n")

    # ---- pairing-results.tsv (primary version: October 1, 2026) ----
    cfg = VERSIONS[PRIMARY]
    d = data[PRIMARY]
    dx_lines = {c: set(d["dx"].get(c, [])) for c in DIAGNOSES}
    rows = ["procedure_code\tstudy_label\tprocedure_lines_oct2026\tshared_lines_with_Q79.62_hEDS\tshared_lines_with_M35.7_HSD\tfunded_shared_lines_hEDS\tfunded_shared_lines_HSD\tclassification\tguideline_notes\talternative_mechanisms_recorded_separately\tmanual_validation\tnotes"]
    evaluable = discordant = 0
    counts = {"both": 0, "hEDS only": 0, "HSD only": 0, "neither": 0, "unknown": 0}
    for code, label in PROCEDURES.items():
        plines = set(d["px"].get(code, []))
        sh_h = sorted(plines & dx_lines["Q79.62"])
        sh_s = sorted(plines & dx_lines["M35.7"])
        f_h = [l for l in sh_h if l <= cfg["funded_max"]]
        f_s = [l for l in sh_s if l <= cfg["funded_max"]]
        if not plines and code not in grp1119 and code not in grp6060:
            cls = "unknown"
        elif not plines:
            cls = "unknown"  # no line placement: pairing not evaluable (protocol)
        elif f_h and f_s:
            cls = "both"
        elif f_h:
            cls = "hEDS only"
        elif f_s:
            cls = "HSD only"
        else:
            cls = "neither"
        counts[cls] += 1
        if cls != "unknown":
            evaluable += 1
            if bool(f_h) != bool(f_s):
                discordant += 1
        gl_note = GROUP_NOTES.get(code, THERAPY_GUIDELINE if plines else "")
        alt = GROUP_NOTES.get(code, "")
        note = ("No shared line with either diagnosis" if plines and cls == "neither"
                else "No Prioritized List line placement; line pairing not evaluable" if cls == "unknown"
                else "")
        rows.append("\t".join([
            code, label,
            ";".join(str(l) for l in sorted(plines)),
            ";".join(str(l) for l in sh_h) or "none",
            ";".join(str(l) for l in sh_s) or "none",
            ";".join(str(l) for l in f_h) or "none",
            ";".join(str(l) for l in f_s) or "none",
            cls, gl_note if code in GROUP_NOTES else (THERAPY_GUIDELINE if plines else "none"),
            alt or ("EPSDT/YSHCN carve-out and OHA individual-review policy apply program-wide (see analysis-report.md)" if plines else ""),
            MANUAL_VALIDATION[code], note]))
    (OUTDIR / "pairing-results.tsv").write_text("\n".join(rows) + "\n")

    print(f"Primary version {PRIMARY}: classifications {counts}")
    print(f"Evaluable procedures: {evaluable}; discordant funded-line pairings: {discordant}")
    if evaluable:
        print(f"Proportion discordant among evaluable: {discordant}/{evaluable} = {discordant/evaluable:.1%}")
    print(f"DWF (6032) membership for study diagnoses: "
          f"Q7962={'yes' if 'Q7962' in grp6032 else 'no'}, M357={'yes' if 'M357' in grp6032 else 'no'}")


if __name__ == "__main__":
    main()

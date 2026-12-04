# BC-006.5 — Extraction log (2026-12-03)

Analyst: Muse subagent, Beyond Classification workstream BC-006.5.
Protocol: `oregon-pairing-protocol.md` (saved first, before any acquisition).

## Acquisition route

1. The HERC Prioritized List web pages (oregon.gov/oha/HPA/DSI-HERC/Pages/) are
   SharePoint pages whose document links are not present in the static HTML.
   The site's SharePoint REST API is anonymously readable; the document
   library **"Prioritized List Docs"** (130 items) was enumerated via
   `/_api/web/lists/getbytitle('Prioritized List Docs')/items`, giving exact
   file names and server-relative paths for every versioned file.
2. 27 files were downloaded from that library (October 1, 2026 family;
   February 1, 2026 historical family; January 1, 2027 family; plus the
   October 2026 change log, interim-modifications reports, the 2027 guideline
   comparison, and the BUP workbook). Byte counts, MD5 and SHA-256 were
   computed at download time (`logs/acquisition.tsv`) and carried into
   `regulatory/oregon/source-manifest.tsv`.
3. OAR 410-141-3830 (Permanent Administrative Order DMAP 39-2026, filed
   2026-09-29, effective 2026-10-01) was downloaded from the OHA HSD policy
   library to verify the funded range and the guideline-application rule.
4. The diagnostic/ancillary code groups are published by OHA as live
   datasets on data.oregon.gov. Membership for all study codes was queried
   through the Socrata (SODA) API and the raw responses saved:
   - Group 1119 Diagnostic Procedure Codes — dataset `74vi-r5ii`
   - Group 6060 Ancillary Services — dataset `fq2m-i6ix`
   - Group 6032 Diagnostic Workup File — dataset `9pw8-pm6p`
   All three datasets show rows updated 2026-10-29. "Current" membership =
   a record with end date 2299-12-31, per each dataset's own description.

## File formats and parsing

- Placement files (`* ICD-10-CM with decimal.txt`, `* CPT-4-HCPCS.txt`):
  tab-separated, header `Line\tCode`, one code-line pair per row. Parsed by
  `regulatory/oregon/scripts/analyze_pairings.py`; duplicate code-line
  pairs deduplicated (duplicates exist, e.g. A02.9 appears twice on line
  146 in the October 2026 diagnosis file); multiple placements retained.
  Codes kept as strings (leading zeros preserved, e.g. `00102`).
- The `without decimal` October 2026 diagnosis file was cross-checked for
  the two study diagnoses: Q7962 → line 141, M357 → line 639 (identical).
- Line descriptions: `Line\tCondition\tTreatment` text files.
- Guideline mapping: CSV `GLNote,Line`.
- The full Prioritized List PDFs were text-extracted with `pdftotext` for
  manual validation only; no CPT description text is reproduced in any
  deliverable (CPT is © American Medical Association; the deliverables
  record codes, line numbers, condition/treatment line titles and
  guideline-note content published by HERC).

## Manual validation performed (2026-12-03)

- Official October 1, 2026 List PDF, **line 141 block read in full**:
  ICD-10 `M32.0, M32.10–M32.9, M35.1, M35.9, Q79.60–Q79.69` (range includes
  Q79.62); CPT/HCPCS lists contain none of the 12 pilot procedures.
- Official October 1, 2026 List PDF, **line 639 block read in full**:
  ICD-10 list includes `M35.7` explicitly; CPT list (82306, 82652, 97010,
  evaluation/management ranges, etc.) contains none of the 12 pilot
  procedures. (97010 is present on line 639; it is not a pilot code.)
- Full-file grep of `10-1-2026 CPT-4-HCPCS.txt`: `93306` → 0 rows;
  `K000` → 0 rows (no K-codes exist in the procedure placement file).
- Socrata API responses for 93306 (Group 1119, current), K0005 and K0008
  (Group 6060, current) inspected directly.
- 2027 List PDF: line 133 block (ICD range Q79.60–Q79.69), line 176 header
  and structure, and line 79 header inspected directly.

## Reproduction

`python3 regulatory/oregon/scripts/analyze_pairings.py` regenerates
`diagnosis-placements.tsv`, `procedure-placements.tsv` and
`pairing-results.tsv` from the acquired sources and prints the summary
counts. Run 2026-12-03: classifications {both: 0, hEDS only: 0, HSD only: 0,
neither: 9, unknown: 3}; evaluable 9; discordant 0 (0.0%).

## Attempt history (recorded 2026-12-03 at the requester's direction)
A first attempt at this analysis was terminated without recoverable outputs: it ended without delivering results and its temporary scratch files were lost. It produced no findings and is not a completed analysis. The analysis documented in this log is the restarted run, executed under the same prespecified protocol (baseline/insurance-policies/oregon-pairing-protocol.md) with all sources, checksums, logs, intermediate datasets, scripts, and validation results preserved in durable workspace storage (~/workspace/bc-oregon/). No procedure codes or analytical criteria were changed in response to any preliminary findings.

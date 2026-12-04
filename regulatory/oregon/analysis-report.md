# BC-006.5 — Oregon Medicaid (OHP) diagnosis–procedure pairing analysis

**Workstream:** Beyond Classification, BC-006.5 · **Date:** 2026-12-03
**Protocol:** `baseline/insurance-policies/oregon-pairing-protocol.md` (prespecified; followed throughout — no conflicts with the task brief were found)
**Primary policy version:** Oregon Prioritized List of Health Services, **October 1, 2026** (adopted)
**Comparators:** February 1, 2026 (historical, adopted; superseded) and January 1, 2027 (implementation files, published official version)

> **Disclaimer (required):** Prioritized List placement is a statement about how a
> diagnosis code and a procedure code are paired on a ranked list. **List placement
> is not actual payment, denial, medical-necessity determination, or guaranteed
> coverage for any individual.** Coverage for a specific member depends on the
> full benefit rules, guideline notes, code groups, prior authorization and
> individual review. Nothing in this report characterizes placement as a coverage
> decision for any person.

## 1. Methods

1. **Sources.** All placements trace to official files published by the Oregon
   Health Authority / Health Evidence Review Commission (HERC) in the
   "Prioritized List Docs" library at oregon.gov, acquired 2026-12-03 with
   URLs, byte counts, MD5 and SHA-256 recorded in `source-manifest.tsv`.
   The HERC *searchable* list was **not** used: the protocol identifies it as
   a convenience view, not the official placement file. Diagnostic/ancillary
   code groups were queried from OHA's official live datasets on
   data.oregon.gov (Socrata API; raw responses preserved).
2. **Normalization.** Codes were kept as strings (leading zeros preserved);
   duplicate code–line pairs were deduplicated; multiple placements retained.
3. **Join.** Within each policy version, a procedure *pairs* with a diagnosis
   on every line where both are placed. Pairings for the primary version were
   intersected with the funded range.
4. **Funded range (verified).** OAR 410-141-3830, as amended by Permanent
   Administrative Order **DMAP 39-2026** (filed 2026-09-29, effective
   2026-10-01), incorporates the October 1, 2026 Prioritized List by reference
   "**funded through line 470**". The HERC Prioritized List page states the
   legislature approved funding for lines 1–470 through December 31, 2026.
   **The funded range stated in the task (lines 1–470) is confirmed by the
   official source; no discrepancy.**
5. **2027 handling.** Per protocol, the 2026 funding cutoff was **not** applied
   to the January 1, 2027 benefit structure. No single funded-line cutoff for
   the 2027 list appears in the acquired 2027 sources, so 2027 pairings are
   reported structurally (shared lines) with no funded/unfunded determination.
6. **Classification.** Each pilot procedure is classified, for the October 2026
   version, as **both** (funded shared line with Q79.62 and with M35.7),
   **hEDS only**, **HSD only**, **neither**, or **unknown** (no line placement
   exists to evaluate — per protocol, missing input is unknown, not negative).
7. **Manual validation.** All 12 pilot procedures were validated by direct
   inspection of the official sources (see §6 and the extraction log).

## 2. Diagnosis placements (primary version: October 1, 2026)

| Diagnosis | Line | Condition (line title) | Treatment | Funded (1–470) | Guideline notes on the line |
|---|---|---|---|---|---|
| Q79.62 (hEDS) | **141** | Systemic lupus erythematosus, other diffuse diseases of connective tissue | Medical therapy | **Yes** | Guideline Note 135, Ehlers-Danlos Syndrome |
| M35.7 (HSD) | **639** | Musculoskeletal conditions with no or minimally effective treatments or no treatment necessary | Evaluation | **No** | None |

Each diagnosis is placed on exactly one line. February 1, 2026 placements are
identical (lines 141 and 639). In the January 1, 2027 list the same condition
line is renumbered **133** (Q79.62, Guideline Note 135 retained), and M35.7
moves to the new **line 176, "Evaluation and Medical Management"** — a
structural change described in §5.

## 3. Pairing results (October 1, 2026)

Full detail in `pairing-results.tsv`; placements in `procedure-placements.tsv`.

| Procedure | List lines (count) | Shared line with Q79.62 | Shared line with M35.7 | Classification |
|---|---|---|---|---|
| 97161 PT eval, low | 67 lines | none | none | neither |
| 97162 PT eval, moderate | 67 lines | none | none | neither |
| 97163 PT eval, high | 67 lines | none | none | neither |
| 97110 Therapeutic exercises | 65 lines | none | none | neither |
| 97112 Neuromuscular re-education | 62 lines | none | none | neither |
| 97140 Manual therapy | 64 lines | none | none | neither |
| 97165 OT eval, low | 63 lines | none | none | neither |
| 97166 OT eval, moderate | 63 lines | none | none | neither |
| 97167 OT eval, high | 63 lines | none | none | neither |
| 93306 Echocardiography, complete | **no line placement** | — | — | **unknown** |
| K0005 Ultralightweight wheelchair | **no line placement** | — | — | **unknown** |
| K0008 Custom manual wheelchair/base | **no line placement** | — | — | **unknown** |

**Counts.** 12 pilot procedures: **both 0 · hEDS only 0 · HSD only 0 ·
neither 9 · unknown 3.** Evaluable procedures (a line placement exists):
**9**. Procedures with discordant funded-line pairings (funded pairing for one
diagnosis but not the other): **0 of 9 evaluable = 0.0%**. The three
non-evaluable procedures are reported in the missing-data count, per protocol,
not in the denominator. This is a purposive pilot sample, not a population
estimate.

**Reading of the result.** The nine physical/occupational therapy codes are
placed on many condition lines (62–67 lines each), but on **neither** line 141
(Q79.62) **nor** line 639 (M35.7); the line-join therefore produces no funded
or unfunded pairing for either diagnosis. Because the result is symmetric, the
pilot shows **no hEDS/HSD discordance** in line pairing for these procedures —
the pairing gap is shared. This is a statement about list structure only; §4
records the separate mechanisms that the pairing result does not capture.

## 4. Guidelines, exceptions and alternative coverage mechanisms

*Recorded separately from the line-pairing result, per protocol. None of these
mechanisms changes the pairing classification above.*

- **Guideline Note 135, Ehlers-Danlos Syndrome** (attached to line 141 in 2026;
  line 133 in 2027). EDS is included on the line when the patient has a known
  genetic marker or otherwise meets the 2017 international classification
  criteria (Malfait et al., 2017). "Diagnostic testing, including genetic
  testing and **diagnostic echocardiograms, are covered when medically
  necessary to make a diagnosis**." Treatments for manifestations (e.g., joint
  sprains, strains and dislocations; cardiovascular problems) "should be
  covered when medically necessary and appropriate." Patients meeting the 2017
  criteria for vascular EDS are monitored with echocardiograms no more than
  once per year unless symptomatic or having known cardiovascular disease.
  The note is attached to the EDS line only; no equivalent note is attached
  to line 639 (M35.7), which carries no guideline notes.
- **Guideline Note 6, Rehabilitative and Habilitative Therapies** governs the
  lines that carry the nine therapy codes: 30 visits/year of rehabilitative
  therapy and 30 visits/year of habilitative therapy (physical, occupational
  and speech therapy combined within each category), with up to 30 additional
  visits in each category for a new acute injury, surgery, or significant
  change in functional status, and criteria A–D (licensed provider; objective
  measurable progress; plan of care requires a skilled provider; client/
  caregiver cannot be taught to carry out the regimen independently).
  Lines 141 and 639 are **not** among Guideline Note 6's lines.
- **93306 (echocardiography)** is a current member of **Group 1119,
  Diagnostic Procedure Codes** (effective 2009-01-01, open-ended). Under that
  group's stated rule, its codes are covered when billed with a current
  diagnosis from the **Diagnostic Workup File (Group 6032)**. Neither Q79.62
  nor M35.7 is a Diagnostic Workup File member (verified 2026-12-03).
  Guideline Note 135's diagnostic-echocardiogram statement (above) is the
  EDS-specific mechanism recorded for this code. Diagnostic Guideline D3
  separately addresses echocardiograms with contrast.
- **K0005 and K0008 (wheelchairs)** are current members of **Group 6060,
  Ancillary Services** (effective 2017-01-01, open-ended). Under that group's
  stated rule, ancillary codes are covered when medically appropriate and
  (1) part of the care for a funded ("above the line") condition, or (2) part
  of a covered diagnostic workup. The two study diagnoses differ on the
  condition this rule keys off: Q79.62 sits on a funded line (141); M35.7
  sits on an unfunded line (639). This asymmetry is a property of the
  ancillary rule, not of line pairing, and is recorded here without a
  coverage conclusion for any individual.
- **EPSDT / YSHCN.** OHA states the Prioritized List does not affect members
  with Early and Periodic Screening, Diagnostic and Treatment benefits
  (under 21) or Young Adults with Special Health Care Needs benefits
  (under 26): OHP covers all medically necessary and medically appropriate
  services for those members regardless of line.
- **Policy / individual review.** OHA states OHP may cover other services
  based on policy or individual review, and routinely covers diagnostic and
  ancillary services. OAR 410-141-3830(1) further provides that guideline
  criteria may be applied to codes and lines not explicitly specified in a
  guideline note, and to diagnostic, ancillary and excluded services
  irrespective of their inclusion on the lines of the List.

## 5. Historical and 2027 comparisons

- **February 1, 2026 → October 1, 2026:** placements for all 14 study codes
  are **identical** between the two adopted 2026 versions. The October 2026
  interim modifications did not change any study-code placement.
- **January 1, 2027 (implementation files):** the list is restructured
  (Benefit Update Project). Line numbers are **not comparable** across the
  2026→2027 boundary; comparison is by condition/treatment identity.
  - Q79.62: connective-tissue line renumbered 141 → **133**; Guideline
    Note 135 retained (2027 wording: "Treatments for Ehlers-Danlos syndrome
    are covered for diagnoses on this line only when…", with the same 2017
    criteria and diagnostic-echocardiogram statements).
  - M35.7: moved from line 639 to the new **line 176, Evaluation and Medical
    Management**, a line that by design carries no procedures of its own;
    evaluation/management and diagnostic services are intended to pair with
    it through separate Diagnostic/Management Procedures files.
  - The nine therapy codes are consolidated onto the new **line 79,
    Conditions Benefitting from PT/OT** (treatment: Physical Therapy and
    Occupational Therapy; Guideline Notes 6, 51 and 98), and some also
    appear on lines 291, 305, 427 and 438. They share **no line** with
    either diagnosis's 2027 line (133 or 176), so the structural pairing
    result is unchanged in 2027. **No funded/unfunded determination is made
    for 2027** (see §1.5).

## 6. Manual validation

All 12 pilot procedures were validated against the official sources on
2026-12-03 (per-procedure records in `pairing-results.tsv`; detail in
`logs/extraction-log.md`):

- The nine therapy codes: raw placement rows inspected in the official
  procedure placement file; the official List PDF blocks for line 141
  (ICD-10 range Q79.60–Q79.69; procedure lists contain no pilot code) and
  line 639 (ICD-10 list includes M35.7; procedure lists contain no pilot
  code) were read in full.
- 93306, K0005, K0008: absence from the procedure placement file confirmed
  by full-file search (93306: 0 rows; K-codes: 0 rows in the entire file);
  group memberships (1119 for 93306; 6060 for K0005/K0008) confirmed from
  the official dataset responses.
- Diagnoses: Q79.62 → 141 and M35.7 → 639 confirmed independently in the
  with-decimal file, the without-decimal file, and the List PDF.

## 7. Missing data, blockers and discrepancies

**Missing data**
- 3 of 12 pilot procedures (93306, K0005, K0008) have no Prioritized List
  line placement in any acquired version; their pairing cells are
  **unknown** by design of the benefit structure (they are administered
  through code groups 1119/6060), not because a source was unavailable.
- The 2027 **Diagnostic Procedures / Management Procedures files** — the
  files through which services are intended to pair with 2027 line 176 —
  were not present in the HERC library as of 2026-12-03. 2027 pairing for
  evaluation/management-type services is therefore not evaluable from the
  List files alone. This does not affect the October 2026 primary analysis.
- Membership of the two diagnoses in Groups 6030 (undefined diagnoses),
  6031 (conditions not covered) and 6033 (informational diagnoses) was not
  checked; both diagnoses are placed on List lines, and those groups
  catalogue diagnoses by non-List status. The Diagnostic Workup File
  (6032) **was** checked: neither diagnosis is a member.

**Blockers**
- None for the primary (October 2026) analysis: every required source was
  acquired from an official channel.
- For 2027: a permanent administrative order adopting the January 1, 2027
  list had not been located as of 2026-12-03, so the 2027 files are
  classified in the manifest as the *published official version* (posted
  2026-12-01, including errata and revisions as of 2026-11-30), distinct
  from both the adopted 2026 versions and the June 2026 draft (v2.0)
  reviewed during acquisition.

**Discrepancies**
- **Funded range: none.** The task's stated funded range (lines 1–470) is
  exactly what OAR 410-141-3830 (DMAP 39-2026) and the HERC page state.
- **Version drift inside 2026: none for study codes** (February vs October
  placements identical), despite the October interim modifications.
- **Cross-version line numbers are not stable identifiers** (141→133;
  639→176). Any reuse of these results must key on condition/treatment
  identity, not line number alone.
- Minor: the 2027 line-79 condition title is printed "CONDITION
  BENEFITTING FROM PT/OT" in the List PDF and "CONDITIONS BENEFITTING
  FROM PT/OT" in the descriptions file; the deliverables use the
  descriptions-file wording.

## 8. Redistribution note

Source files are preserved in the working directory for verification.
CPT® codes and descriptions are the property of the American Medical
Association; the Prioritized List PDFs carry the AMA copyright notice.
These deliverables record code numbers, line placements, HERC condition/
treatment line titles and HERC guideline-note content only; no CPT
description text is reproduced.

## 9. Deliverables

- `source-manifest.tsv` — 34 source records (27 HERC library files, the
  adopting rule, 3 code-group dataset extracts, 2 web pages consulted,
  the protocol), each with URL, effective date, status, checksums where a
  file was acquired.
- `diagnosis-placements.tsv` — Q79.62 and M35.7 placements, all 3 versions.
- `procedure-placements.tsv` — all code–line placements for the 12 pilot
  procedures, all 3 versions (1,163 data rows), plus group-placement rows
  for the 3 codes with no line placement.
- `pairing-results.tsv` — October 2026 pairing classification for all 12
  procedures, with guideline notes, alternative mechanisms recorded
  separately, and per-procedure manual-validation records.
- `scripts/analyze_pairings.py` — regenerates the three placement/pairing
  tables from the acquired sources and prints the summary counts.
- `logs/extraction-log.md` (working directory) — acquisition route, parsing
  rules, and the manual-validation record.

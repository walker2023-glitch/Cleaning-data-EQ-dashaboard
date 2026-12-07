# Repair duration leading-decimal correction — December 2, 2026

Owner-authorized isolated numeric-parsing fix, based on main dd39ec7. Actual source
verification is recorded in the private task handoff, not copied into this repository.
No departmental source rows, source files or existing history/exports are modified.

## Root cause and minimal change

`processing/_legacy/row_clean_common.py:parse_repair_hours` previously required a
leading digit in its first numeric match. Text `.5`, `.65`, `.75` became 5, 65, 75;
`0.5` and `0.75` worked. Mixed Details columns with text/unit/found values preserve
these strings; numeric-only pandas inference can mask the issue by producing 0.75.

The approved regex change recognizes a leading decimal point. It is not a new
rate, duration default, fraction/first-number heuristic or financial definition.
Integers such as 75 remain 75; there is no magnitude-based divide-by-100 repair.
Existing comma-to-dot normalization remains in place. Original uploaded legacy
sources under `legacy/clean` and their recorded hashes are unchanged. Do not regenerate
through those archived scripts: they deliberately retain the original behavior; use
the reviewed packaged application/CLI. The vendored
source-preservation test explicitly permits only this reviewed regex delta plus
existing import-location changes; it still rejects other edits.

For a synthetic 0.75-hour repair at the unchanged $12.50/hour rate, arithmetic is
9.375 before rounding and the existing per-row exported estimate is **9.38**.
Do not change rounding or source-reported totals to force arithmetic reconciliation.

## Trace and downstream impact

Raw Details → legacy repair transform → Power BI normalized candidate → financial-v2
candidate → selected canonical snapshot → V1/V2/V3 projection. The hours defect occurs
in the first transform; normalized decimal formatting and later snapshot/projection
copy that value. Financial-v2 EstimatedLaborCost/LegacyLaborCost and the legacy estimated
total inherit the misparsed hours. Reported repair/monthly costs are separate source
evidence and remain unchanged, including existing unavailable/unverified-cost warnings.

Any month with leading-decimal text may be affected. Raw spelling, pandas inference
and selected cleaner revision matter; values cannot be corrected by thresholds.
Use original Details and SourceRecordNumber/hash evidence to identify affected rows.
Hashes prove integrity, not that a faithfully preserved value is numerically correct.
The actual deployed CSV/PBIX chain still needs read-only byte/step inspection even
when source-to-candidate replay reproduces the reported error.

The existing cleaner identity hashes shared helper/repair/service sources. This edit
therefore changes repair **and service cleaner identities**, even though service
values are unchanged. No version-policy workaround is introduced. Existing immutable
revisions/exports remain; new canonical generation accepts only currently supported
selected cleaner identities. A full fresh generation can require reviewed replacement
revisions for all selected slots, not just one affected month. Prefer a separate NEW
candidate workspace when existing history must remain entirely untouched.

## Power Query distinction

Repository typed helpers use `Number.FromText(Value, "en-US")` for dot-decimal CSVs.
They do not execute in Python tests, and do not establish the deployed PBIX's query
steps. Inspect promoted-header TEXT values before the first numeric conversion:

- If the exported CSV already has hours 75 and estimated labor 937.50, the erroneous
  value is upstream; changing import locale does not repair it.
- If CSV text is 0.75 and becomes 75 only at Changed Type, investigate that query's
  explicit/implicit culture, intermediate text replacements and regional settings.
- Use one explicit approved culture at text-to-number conversion in a **backup PBIX**;
  preserve nullable numbers and text identifiers. Do not divide existing numeric values
  or strip punctuation to force totals. Keep reported and estimated money distinct.

## Tests and safe regeneration

New synthetic tests cover leading/leading-zero decimals, units, existing comma
normalization, fractions/found/defaults/typo behavior, integer 75, mixed/numeric CSV
inference, raw Details preservation, unchanged rate/rounding, 55 invented records,
real candidate revisions, complete canonical snapshots, V1/V2/V3 projections,
deterministic new outputs, old-revision/source integrity and static M culture checks.
Actual private-source replay is separate from committed invented fixtures.

1. Preserve originals, selected source/candidate/export/PBIX fingerprints and paths.
2. Inventory raw durations by month; compare exact source records with selected
   candidate values. Do not infer affected counts from “large” hours alone.
3. Process read-only original reports in a NEW private local candidate workspace
   using the reviewed build. Existing-store corrections would require explicit review
   AND processing and are not performed by this change. Never edit SQLite/manifests.
4. Preview all required report slots and supported versions, then generate NEW
   canonical and comparison containers. Missing reports block complete generation.
5. Validate hashes/contracts and run the independent analyzer. Compare record counts,
   ordering, IDs, nulls, reported costs and warnings separately from corrected hours,
   derived labor/legacy totals and expected version/hash changes. Retain old outputs.
6. Inspect/import only a separately saved backup PBIX, with explicit locale and one
   selected completed output. Manually refresh and reconcile shared-period measures.
   No production upload, SharePoint write or production refresh is authorized here.

Known limits: current PBIX/M runtime and the actual deployed snapshot are not in the
workspace. Exact departmental impact outside supplied sources cannot be inferred.
A source total matching one raw column does not authorize changing financial field
relationships, allocating missing values or reinterpreting the rate.

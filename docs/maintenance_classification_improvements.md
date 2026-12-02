# Maintenance classification — audit and owner approval proposal

December 2, 2026. Inspected main `dd39ec7e89d1c56bcc16ec73d95739f1540b8021`.
This branch implements **documentation and current-behavior regression coverage only**.
No rule, classification label, canonical column, employee decision or approval authority
changes. Proposed labels/schemas below require owner approval; examples are invented.

## 1. Existing-feature audit and coordination

`comparison_classification.py:maintenance_type` already returns exactly Preventive
Maintenance, Needed Repair, Unclassified and Needs Review under
`source-evidence-conservative-v1`. Recognized source tags, original text and secondary
cleaned descriptions contribute signals. Lower-tier contradictions cannot be hidden
by a tag; unsupported explicit tags require review. No report-title/default-unknown
rule assigns Needed Repair. `classify_records` copies inputs, retains raw descriptions,
preserves transactions and produces evidence/diagnostics. `comparison_export` includes
MaintenanceType only in V3 Repairs and Service Orders, not canonical, TMA or Equipment.

V3 audit/equipment_observations.csv stores original/cleaned descriptions, literal tag,
result and MaintenanceEvidence JSON signals. classification_diagnostics.csv flags
unclassified/review observations. The manifest pins the policy; current validation
recomputes it. The desktop's completed-comparison view shows warning counts and file
paths, not an editable record-by-record classification queue. There is no implemented
classification-correction ledger or business-approved maintenance field.

Existing tests already exercise tag precedence, negative/uncertain/mixed evidence,
missing descriptions, finance/row preservation, lineage, deterministic exports,
corruption/collision/cleanup and typed V3 headers. Existing review requests are local,
period-level, not sent/authenticated approval. `ReviewService.approve/publish` reject
those actions; Review & Approval is hidden from routine navigation. Source correction
approval tokens authorize reprocessing, not maintenance-label decisions.

Open PR [#33](https://github.com/walker2023-glitch/Cleaning-data-EQ-dashaboard/pull/33)
contains the repair-hours numeric correction on `feature/repair-hours-decimal-parsing`
at f6a11a1. It is NOT merged into or duplicated by this classification branch. No
cleaner/financial/historical code or CI workflow is changed here. Keep reviews
separate; any implementation branch must reverify main and PR #33 before regeneration.
Cleaner/source revision changes from that fix must invalidate stale classification
confirmations rather than silently carrying them onto regenerated records.
The unmerged `docs/autonomous-completion-readiness` branch also holds the proposed
3b canonical-v1-only stable reader. A new historical-v2 maintenance output is NOT
compatible with that reader merely because filenames match; updating its profile/
wrapper requires a separate approved contract change. No 3b activation state exists
or is implemented by this classification review.

The older maintenance_classification_design.md is an earlier matching/identity design,
not the current V3 feature description. Its older alternative taxonomy is not approved
for this work. Keep the four existing labels; event matching is a separate problem.

## 2. Accuracy gaps and proposed policy decisions

These are behavior findings, not measured production precision/recall. The current
policy is deliberately conservative lexical matching, not language understanding or
proof that maintenance was completed. Owner must first decide whether MaintenanceType
means requested/intended work, completed work, or an event's maintenance purpose.
The recommended examples below assume a conservative completed-work interpretation.

| Synthetic example | Current v1 | Proposed disposition, pending approval |
|---|---|---|
| PM not completed | Needs Review | Preserve; already handled |
| Inspection completed / Routine servicing completed | Preventive Maintenance | Preserve suggestion; not proof or formal approval |
| Replaced broken belt / Fixed leaking hose | Needed Repair | Preserve clear corrective evidence |
| Scheduled inspection next month | Preventive Maintenance | Needs Review for planned-only work under completed-work interpretation |
| Unable to complete PM / PM deferred / Perform PM when parts arrive | Preventive Maintenance | Needs Review; expand noncompletion/conditional scope explicitly |
| Not yet inspected / Inspections completed | Unclassified | Propose Needs Review / PM respectively only if morphology and completed-work meaning are approved |
| PM tag with separate “Not completed” or “Maybe completed” text | Preventive Maintenance | Needs Review; current v1 requires uncertainty/indicator in the same evidence channel |
| PM tag; routine service completed; no repairs needed | Needs Review | Propose PM only after clause-scoped negation proves corrective evidence is negated, not actual mixed work |
| Replaced belt in May | Needs Review | Propose Needed Repair for clear calendar context; preserve review for “may need replacement” |
| PM complete, repaired broken cord | Needs Review | Preserve mixed-work review; do not split/duplicate the source transaction |
| New belt installed | Unclassified | Propose Needs Review; replacement could be preventive or corrective |
| Serviced and lubricated equipment / missing description | Unclassified | Keep unknown; do not turn every service/action into a repair |

[31 synthetic current/proposed cases](examples/maintenance_policy_review_cases.json)
make the exact examples, outcomes and approval differences reviewable. Their current
labels are regression expectations; proposed labels are NOT adjudicated ground truth.
No proposed rule is activated by those fixtures/tests.

If approved, implement separate versioned policy `source-evidence-conservative-v2`:
explicit evidence tokens/spans, bounded clause-scoped negation, noncompletion/conditional
signals, cross-channel uncertainty and calendar-versus-modal context. Preserve unknown/mixed outcomes and all raw
text. Return stable reason codes with channels/quoted spans (e.g. negated_indicator,
planned_or_deferred, mixed_evidence, unsupported_tag, missing_description). Do not remove
all negation words, discard ambiguous evidence or let tags override contradictions.
Do not change equipment taxonomy, Kaivac precedence, aliases or financial rules.

Freeze existing V3 policy v1 and its audit byte contract. Merely changing its policy
constant/default would invalidate old V3 bundles on recomputation. New policy dispatch
must keep v1 behavior for V3 and use v2 only in an explicitly approved new profile;
V1/V2 comparisons remain unchanged. A later comparison V4 would be a separate decision.
Obtain owner-adjudicated private examples with time/equipment-grouped holdout before
claiming accuracy gains; agree false-auto-label tolerance and review workload targets
before evaluation. Synthetic coverage is not a production accuracy score.

## 3. Employee workflow proposal — one review path

Recommended placement: a **Maintenance Review** section within the existing
**Process Multiple Months → Power BI snapshot** page. Reuse Results-style evidence
presentation and the existing worker queue; do not unhide general Review & Approval,
add a new primary navigation or introduce another Approve/Publish workflow:

1. Show suggested label, current policy, original/cleaned descriptions, source tag,
   plain-language reason and conflicting/missing evidence. Filter Needs Review,
   Unclassified, suggested, locally confirmed and stale rows. Use text, not color alone.
2. Employee selects a record, sees its immutable provenance, and may confirm/change
   one of the same four labels or leave unresolved. Require a reason for a correction;
   never edit Description/RawDescription or insert a synthetic source `(PM)` tag.
3. Explicit **Save local classification correction** records an operational annotation.
   Do not call it authoritative approval or enable disabled ReviewService.approve/publish.
   Whether “approved” in the requirement means local confirmation or authenticated
   business approval is an OWNER DECISION. The latter needs separately approved identity
   and authority; it cannot be inferred from a typed employee name.
4. Reuse existing queue/worker presentation, local review storage/path checks and stale
   evidence patterns. Extend the local review infrastructure with a versioned annotation
   table only after migration/semantics approval. Source replacement tokens remain for
   source corrections, not arbitrary reclassification authority.
5. Preview effective labels/statuses before generating a NEW output. After an explicit
   owner-approved v2 migration, keep ONE regular historical-output action: prepare/retain
   its v1 materialization internally and derive v2 from those validated bytes. Employees
   do not manually assemble two CSV workflows or choose competing format buttons.
   A maintainer may explicitly select an already-completed v1 snapshot for review.
   No overwrite, auto-approval, automatic refresh or SharePoint publication.

Proposed append-only local event fields: schema, event_id, expected_previous_event_id,
report_type/month, CandidateRevisionId/CandidateOutputSHA256/CandidateCleanerVersion,
RecordId, SourceFileSHA256/SourceRecordNumber/CandidateRecordNumber, input_text_sha256,
policy_version, suggestion, selected_label, action (confirm/correct/unresolved), reason,
self_asserted_operator_label, recorded_utc and supersedes_event_id. Clock/label are not
authenticated identity. Store original suggestion/evidence; retain all superseded events.

Apply only when the complete candidate/text/policy binding matches exactly and resolves
to one occurrence. Reuse a valid annotation across an added month only if that exact
unchanged candidate binding is retained. A regenerated revision, new policy or text
invalidates it. PR #33 may change version-bound RecordId; source hash/ordinal can help
present a re-review candidate but cannot silently transfer a decision. If provenance
matches multiple occurrences, preserve every row and require review; never deduplicate.
Concurrent edits compare expected previous event under a transaction; stale updates
fail. Export captures a consistent read view of decisions; failures clean only the new
owned output. No ledger, migration or UI correction action is implemented in this PR.

## 4. Exact proposed regular output schema and compatibility

Propose **historical-powerbi-v2** (separate namespace from financial schema 2 and
comparison-preview-v3). [Full ordered schema](examples/historical_maintenance_v2_schema.proposed.json)
lists every original field/type plus additions. Original columns/values/order stay
verbatim; the additions are appended AFTER the existing provenance columns:

| Dataset | Existing columns | Proposed columns | Additions |
|---|---:|---:|---|
| Repairs_History.csv | 38 | 41 | MaintenanceType, MaintenanceDecisionStatus, MaintenancePolicyVersion |
| ServiceOrders_History.csv | 32 | 35 | Same three |
| TMAWorkOrders_History.csv | 22 | 22 | None |
| RepairFinancialSummaries.csv | 33 | 33 | None |

MaintenanceType: non-null text, exactly the four existing labels.
MaintenanceDecisionStatus: non-null text, Suggested / EmployeeConfirmed / NeedsReview /
Stale. MaintenancePolicyVersion: non-null text matching the manifest's explicit
supported policy (proposed source-evidence-conservative-v2). Existing number/date
null and semantic constraints remain exactly v1; no zero fill, ID cast or recalculation.

Proposed effective semantics: valid explicit local decision overrides the suggestion;
otherwise emit the policy suggestion with Suggested (or NeedsReview when its label is
Needs Review). A known invalidated confirmation emits Needs Review/Stale until reviewed;
a merely similar/new source is never assumed the same event. Unclassified remains a
real outcome, not Needed Repair. Choosing unresolved leaves NeedsReview status even
when an employee supplied a reason. EmployeeConfirmed is NOT authoritative approval.
Power BI can distinguish reviewed versus suggested results; a single unqualified label
column alone could not faithfully communicate that distinction. Owner must approve it.

Generate v2 as a separate derived immutable output from one validated v1 snapshot and
a consistent decision view. Root keeps four CSV filenames, new v2 manifest and
compatibility report; add audit/maintenance_decisions.csv and an exact retained
six-file v1 source copy under audit/source_canonical. Manifest binds source manifest
hash, declared policy, each dataset's ordered types/hash/month counts, decision-view
fingerprint and audit hash. Per-row audit includes suggestion/effective label/status,
reason/evidence, selected event ID and complete candidate/source occurrence binding.
No other root files are guessed or recursively concatenated. Confirmation/stale/path/
collision/cleanup safeguards apply. Keep CandidateUnverified/NotApproved and
production_ready=false; local classification review does not approve monetary values.

Existing v1 generator/validator/helper remain byte-contract compatible. Introduce a
new version-aware v2 producer/validator and typed `fnReadHistoricalSnapshotV2`; do NOT
loosen v1 exact headers or append columns under historical-powerbi-v1. Existing V3
continues from retained v1 input/policy v1; human v2 overrides do not silently alter
old V3 verification. Regular UI should use one owner-approved configured output path
after migration, with legacy compatibility for maintainers rather than competing
employee export modes. No schema/helper/default migration is implemented now.

## 5. Controlled Power BI migration — backup PBIX only

Current deployed PBIX/M/DAX/relationship artifacts are unavailable. Existing repository
findings record earlier model observations, not today's complete graph. Therefore the
following is an exact proposed procedure, not a promise that all live visuals work.

This small-update procedure is **canonical v1 → classified canonical v2** only. An
existing V3 consumer has normalized IDs/resolved names, Building/EquipmentType and an
observed Equipment lookup that canonical v2 does not add. Keep that consumer on V3
until a separate explicit profile migration is approved; do not point the V3 helper
or model at canonical v2 and silently lose those fields/key semantics. Determine the
actual imported contract from headers/manifest first, not the shared CSV filenames.

1. Preserve the original PBIX, source/query steps and v1 output. Fix/verify hours through
   PR #33 independently before comparing financial totals. Do not re-clean data merely
   to classify it; if candidate versions require regeneration, review that separately.
2. Generate v2 in a NEW local directory; verify typed headers, hashes, decision lineage,
   equal per-month rows/IDs/order/nulls and unchanged original financial/hour fields.
3. In a saved BACKUP, initially add disconnected comparison queries with the new v2
   helper. Match exactly one intended SharePoint Folder Path + Name if using a read-only
   downloaded source; never append multiple snapshots/versions from a broad folder scan.
4. For an approved backup source switch, preserve existing model table identities and
   old headers/types. Change old v1 helper calls to explicit v2; update fixed SelectColumns,
   ReorderColumns, Expand/combine-file sample schemas and Changed Type lists to include
   the three text columns. Keep explicit numeric locale; do not modify original amounts.
5. Existing key/date/equipment/building relationships need NO change solely for these
   descriptive attributes. Verify they survive the source switch. A shared maintenance
   slicer across two facts may require an approved small dimension/model review;
   it is optional, not an automatic new relationship or many-to-many join.
6. Financial visuals should need no rebuild when their original inputs/keys/grain remain
   identical, but test every measure/page/filter context. Maintenance visuals need a
   controlled field rebinding or new slicer/count visual. Existing calculated
   `Maintenance Type` and new imported `MaintenanceType` are distinct; do not silently
   overwrite/delete DAX, calculated columns or measures. Inspect actual model field
   names first; if an imported name collides with a calculated column, stage an explicit
   backup-query alias rather than silently replacing that column. Unknown/review values have no
   faithful old two-class equivalent; never remap them all to Needed Repair.
7. Review EmployeeConfirmed versus Suggested status explicitly. If formal business-approved
   classifications are required, stop for approved authority integration. Do not label
   operational local confirmation as business approval. Monthly financial summaries
   mix maintenance types: no per-type allocation or repeated joins of monthly totals.
8. Manually refresh the backup and reconcile counts, labels/statuses, source text, repeated
   events, financials, sorting, filters, relationships and precision. Roll back by restoring
   the backup v1 Source/helper/query version and retained v1 output; never edit/delete
   completed v1/v2 files. Production publication/refresh remains separately authorized.

Goal: a small source/type/field-binding update, not a dashboard rebuild. That remains
conditional on actual model inspection and acceptance, not inferred from column names.

## 6. Exact future modification map

| File/function or proposed new module | Intended change AFTER approval |
|---|---|
| comparison_classification.py:maintenance_type/_indicators | Leave current V3 implementation/policy frozen; new module delegates here only for explicit legacy v1 behavior |
| proposed maintenance_rules.py:suggest_maintenance | v2 scoped evidence/reasons with explicit policy-version dispatch; no replacement of the existing v1 default |
| review.py shared local-store/path helpers; proposed maintenance_decisions.py:append_decision/effective_decisions | Approved annotation-table migration, exact-binding append and concurrent/stale checks; capture/request/status behavior and approve/publish gates remain unchanged |
| proposed ui/maintenance_review.py:MaintenanceReviewSection (preview/select_record/save_correction/invalidate), ui/historical_dataset.py:HistoricalDatasetPage, ui/app.py:_poll/_busy_controls | Embed one review section in Power BI snapshot; existing Results/review presenter patterns reused, general approval page stays hidden/disabled |
| proposed maintenance_export.py:preview_classified_output/generate_classified_output/validate_classified_output | Derive v2 from materialized v1 plus read-consistent decisions; existing historical_dataset generation/validation stays exact and supplies the internal base |
| ui/historical_dataset.py and ui/monthly_update.py | Approved preview/status/confirmed new-output integration; no overwrite or silent schema switch |
| proposed powerquery/fnReadHistoricalSnapshotV2.pq | Exact v2 headers/types/enums/counts; no alteration of existing helpers |
| tools/acceptance/analyze_v3.py / reference.py | Keep V3 frozen; new independent v2 audit module/profile, not relaxed V3 expectations |
| tests/test_comparison_classification.py plus proposed v2 decision/export/widget tests | Version-specific golden behavior, stale/concurrent decisions and all old contracts |

Current PR only changes documentation and a new current-behavior test file. None of
those future application/schema/ledger changes are implemented or authorized by the PR.

## 7. Regression and acceptance gates

Executed current-policy regressions use the synthetic case bank, preserve all four
labels and evidence inputs, and check pure classification cannot change finance,
source fields, occurrence counts or legitimate duplicates. Existing full export tests
already verify V1/V2/V3 schemas, lineage, deterministic bytes, nulls and source integrity.
No employee correction is claimed implemented just because tests for it are proposed.

Future approval-gated cases: completed/planned/negated PM; calendar May versus modal
may; bounded clause conflicts; unknown/missing text; explicit source-tag contradictions;
confirm/correct/unresolved with required reasons; no original-description edits;
append-only supersession; exact-binding reuse versus PR #33 regeneration staleness;
two simultaneous edits and stale expected event ID; duplicates with ambiguous keys;
new-output cancellation/collision/failure cleanup; immutable v1 source/audit binding;
equal old columns/finance/counts/order/nulls in v2; strict v1 rejection of extra fields;
old V1/V2/V3 validation and M helpers unchanged; current worker/correction/history and
approval/publish gates unchanged; real Windows widgets/restart/package; backup Desktop
field/source migration and rollback with existing DAX/relationships preserved.

## 8. Effort and owner decisions

Indicative engineering/testing (some overlap): policy/rubric + approved v2 rules
2–3 days; integrated review ledger/UI 4–6; versioned export/typed helper 3–4; integrated
Windows/regression/docs 2–3. Total **11–16 engineering working days**, plus **1–3 owner/
model/employee acceptance days** and access to a private current model/labeled examples.
No production release date; identity-provider work, model redesign, data remediation
and the 3b activation implementation itself are excluded. An update of its proposed
v1-only stable reader needs its own approved integration scope/budget. A read-only evidence UI could be separately approved as a smaller first
slice (1–2 days) before persistence/schema changes.

Approve or revise: intended versus completed-work meaning and exact v2 examples;
local confirmation versus formal approval; correction binding/staleness and migration;
three appended columns/new v2 contract versus an interim separate annotation table;
Power BI field/status presentation and actual model acceptance criteria. Until then,
retain current labels and exports and stop for approval on these changes. Do not merge
the PR automatically or modify production data.

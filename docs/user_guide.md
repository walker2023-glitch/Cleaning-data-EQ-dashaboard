# Equipment Data Manager: local prototype

## Daily navigation and what happens next

Primary navigation: **Process Multiple Months**, **Results**, **Settings**, **Help**.
**Advanced Tools → Process Individual Report** opens the existing individual-report screen. Earlier revisions are under **Settings → Processing History**.

1. In Settings, confirm the raw and local candidate folders and save your settings.
2. Open **Process Multiple Months** and enter the start and end months, including a single month if needed.
3. Select **Check Files**. Choose an existing completed baseline for an update, or an independent initial build, and a trusted local output parent. Read the readiness summary and warnings. Checking saves no candidates.
4. If candidates need processing or correction, open **Review candidates requiring attention**. Review and explicitly confirm new candidate creation; corrections open the individual report workflow with the selected report context. Use **Return to Process Multiple Months** after reviewing results, then check again.
5. When ready, select **Create Exports** and confirm the displayed plan and compatibility information. Historical replacements or removals require separate confirmation. The new snapshot remains local and unapproved.
6. Select **Open Output Folder** to open a verified completed snapshot. For the next update, explicitly choose its `snapshot` folder as the baseline. A repeat with no changes writes nothing.

For an individual report, use **Advanced Tools → Process Individual Report**. Confirm the report and month, preview, and explicitly process or review a correction. The earlier detailed controls and development comparison tools remain available through **Advanced review and tools**. No action activates, publishes or refreshes Power BI.

Warnings, unavailable costs and financial totals remain visible. A successful save
is not proof of business accuracy. F1, Explain this step and the offline Help guide
explain selections, writes, recovery and next steps. Monthly updates generate new local versions only. Stable activation and Power BI
refresh remain later, separately approved milestones.

## Development comparison tools

The current development preview is **comparison-preview-v3**, with five CSVs.
Process Multiple Months → Power BI snapshot → Development tools → Create simplified
comparison export uses one completed canonical snapshot and a separate trusted
local output parent. It includes an observed Equipment lookup, shared equipment
names/types, original observed names and evidence-based Maintenance Type.

Read comparison_warnings.txt first. Conflicting names, broad equipment keywords,
missing IDs and uncertain maintenance need review. Observed Equipment is not a
complete inventory. Building labels are provisional, not validated dimension keys.
All original transactions, descriptions, financial amounts/nulls and audit evidence
remain. No cleaning, candidate mutation, activation, approval or refresh occurs.

Use **fnReadComparisonPreviewV3** only in new disconnected queries in a backup
PBIX. See [the v3 acceptance guide](comparison_exports_v3.md). Original V1/V2
exports/helpers remain supported. This is a temporary development tool, not a
permanent employee format choice.

## Historical Power BI datasets — 2026-11-12

Based on merged main eea5d01 (PR #23). Process Multiple Months → Power BI snapshot now
previews only current manifest-selected normalized candidates and creates four
deterministic local CandidateUnverified datasets with revision/source/output/summary
hashes, counts, warnings and a compatibility report. Missing/invalid slots block
generation; no older fallback, deduplication or dashboard filters are applied.
Corrections remain in the existing individually confirmed workflow.
See [snapshot workflow and Windows acceptance](historical_powerbi_dataset.md),
[ordered schemas](historical_dataset_columns.md) and
[PBIX metadata compatibility findings](historical_powerbi_compatibility.md).

No cleaning/schema-v2 changes, candidate selection mutation, authoritative approval,
Graph access, PBIX edit, production publishing or Power BI refresh. Actual owner
snapshot/import acceptance and model/finance decisions remain separate gates.
This section supersedes earlier statements that historical snapshot UI is deferred;
older sections retain their dated historical scope.


## Microsoft 365 connectivity status

Local and downloaded OneDrive-synced raw processing continue to work as before.
In Settings, **Check Microsoft 365 test configuration** reads an IT-owned local
TOML and validates it offline. A valid result is **not connected**, not a sign-in,
not permission verification and not proof of synchronization. No folder is queried
remotely and no cache is created by this check. An incomplete/invalid template says
configuration is not ready; contact IT rather than adding broad permissions.

Desktop Graph/reviewer sign-in, Approve and Publish remain unavailable. A separate
operator/API read-only pilot can run only after written IT authorization and exact
nonproduction configuration; it is not the normal employee workflow yet. See
m365_readonly_pilot.md. Do not enter passwords, secrets or token values into settings
or send them with diagnostics. Existing month persistence and local review requests
are unchanged. A successful organizational sign-in would still not grant business
approval or upload permission.

## Remembering your month and earlier results

Choose the reporting month on **Process Reports**. After saving Settings, valid
changes are remembered for this computer/profile. Confirm it again after restart;
confirmation and previews are never restored. A new profile starts at the calendar
month; loading an invented sample selects the sample month.

Open **Settings → Processing History** for earlier saved reports. This read-only
view refreshes on opening and retains current and previous revisions. **Back to
Settings** returns to setup. A saved report is a local candidate, not business
approval. Failed attempts remain in the current Results view.

Review & Approval is hidden from ordinary employee navigation. Its developer
foundation, local records and tests are retained; sign-in, final approval and
publishing remain disabled. No local request was deleted or sent by this change.
Follow departmental review procedures outside this application.

## Consolidated prototype review

Obtain the build for **integration/stable-baseline** from a successful exact-commit
Windows check; older Downloads ZIPs do not update with source code. This integration
build still requires Windows/managed-PC acceptance. Extract the complete application
folder and double-click EquipmentDataManager.exe; employees do not need Python,
Git or VS Code. Developers use the Git clone instructions in development.md.

Use Settings for downloaded local/synced raw folders and trusted local candidate
history, then choose month → Discover → confirm month → Preview → Process → review
results → Export review packet. Corrected months require explicit review. Keep
historical revisions outside Power BI snapshots; never treat an arithmetic match
as business approval. Cloud synchronization is unverified and Graph is unavailable.
For January/February reconciliation use the private real-data SOP with a separate
PBIX; do not publish or refresh production. See integration_baseline.md.

This prototype processes supported local CompuClean CSVs and TMA XLSX/legacy XLS candidates. It does not connect to Microsoft
or SharePoint. Cleaning accuracy against departmental data is **unverified**;
outputs are candidates for review, not production-validated reports.

## Launch without Python or a terminal

After the Windows prototype has been built and its automated checks pass, an
authorized maintainer can supply `EquipmentDataManager_v0.2.0_win64.zip` from the
PR's Windows build artifact. This is a review build, not an approved employee release.

1. Download the ZIP and extract **the entire folder** to an approved local location.
2. Open the extracted `EquipmentDataManager` folder and double-click
   `EquipmentDataManager.exe`. Keep the `_internal` folder beside the executable.
3. If organizational security policy blocks it, contact IT. Do not bypass device
   controls. Never run the executable from a SharePoint browser preview.

## Try the bundled synthetic sample first

1. Select **Repair Reports**, **Service Orders List** or **TMA Work Orders**.
2. Click **Load synthetic sample**. It contains invented values, not departmental data.
3. CompuClean samples use **September 2026**; TMA uses **January 2026**. Check **I confirmed this reporting month**.
4. Click **Preview Processing**. It creates no outputs or history entries. Inspect
   the filename, report type, month, proposed row counts and warnings. Select a
   table row to read its details; scroll the detail panel to read every warning.
5. Click **Process Reports**. The Results screen shows saved candidates, skipped
   files, corrections needing review and errors. Warnings do not mean production
   validation passed. The CompuClean samples deliberately include an excluded row.
6. Select a saved result and click **Open output folder** to find its CSV. For an
   earlier run use **History**, select the revision, then **Open selected revision folder**.

## Process a local report

Use **Select local raw files** for supported UTF-8 CompuClean CSV or supported TMA XLSX/legacy XLS exports. Explicitly choose
the correct report type and month, confirm the month, then preview. Filenames do
not establish the reporting month. For TMA choose the reviewed title/header/footer
XLSX or genuine BIFF8 XLS layout; its output is provisional. Unverified layouts remain
unsupported. A repair financial-disagreement warning requires review of the source
and candidate totals; it does not authorize changing calculations or using the output.

Select one version per report type/month. If different files are proposed for the
same month, the application asks you to select one. Identical content is safely
skipped even if renamed. Use separate runs for different months. Individual file selection handles one type;
folder discovery can preview/process all three types together.
Changing the selection, month, type or output folder requires another preview.

Use **Choose output folder** to choose an approved local folder if the default
does not suit your workflow. The default Windows location is under your user
profile's Local AppData, `EquipmentDataManager/Candidates`. Each output folder
has its own processing history; use the same one for repeat runs.

## Correct a report safely

If the month already has different data, preview marks it **Potential correction**.
Select that row and click **Review correction**. Review current/proposed row counts
and proposed totals. Open the current revision folder to compare its CSV if needed.
Check the confirmation box and click **Approve Correction for Processing**.
**This saves nothing.** Next, click **Process Reports & Save Candidate**. Only
successful processing saves/selects the new revision; the previous revision
remains available in **Settings → Processing History**. Confirmation never starts
processing automatically. A failed/stopped correction leaves the earlier saved
revision available.

Approval applies only to that preview. A changed input file or current revision
requires another preview/review. The original raw file and previous output remain
unchanged. History distinguishes current and previous **candidates**; it does not
claim that either was approved against a production baseline.

## Progress, errors and history

Processing runs in the background. Controls that would change the operation are
disabled until it finishes. **Stop after current file** lets the active file finish
safely, then stops remaining files. Closing while busy offers the same behavior.
Files already saved stay saved; stopping does not roll back the completed batch.

For errors, read the selected row's next step, fix the selection/export, then
preview again. A missing/changed previous output stops processing to protect the
recorded history; keep the folder intact and ask your maintainer for help.

Settings → Processing History lists completed candidate revisions, including CLI-created revisions.
Failed attempts remain in the current Results screen, not a permanent audit log.
Do not delete the manifest or recursively combine all version CSVs into Power BI:
the folder contains superseded revisions and may contain unselected artifacts
after interruption. No Power BI refresh or report modification occurs here.

## Before departmental use

Approved raw/cleaned example pairs, baseline totals, Windows managed-PC testing,
retention decisions and IT distribution approval remain required. SharePoint,
Microsoft sign-in and production publishing are deferred.

## Power BI CSV candidates

The **Output format** selector defaults to the recommended Power BI CSV candidate
(one header, standardized columns and dates). Legacy candidate remains available
for compatibility and comparison. Changing it
requires another month confirmation and preview. Use Legacy mode to save a
comparison/rollback CSV; the Power BI mode does not replace those artifacts.
Both modes retain the original cleaning/exclusion rules and process only local
supported reports. Power BI candidates have their own history under the base
folder's powerbi_candidates directory.

These exports are **unapproved candidates**. Financial field ambiguities, estimate
policies and trusted cleaned-output comparisons remain unresolved, so the application does not publish
approved monthly exports. Do not point a production Power BI query at either
candidate/history directory. SourceMaintenanceTag is a preserved description tag,
not an approved maintenance classification. No classifier is implemented.

Repair Power BI output now separates **ReportedTotalCost** from **EstimatedLaborCost**.
Never add estimated labor to the reported total. Original calculations remain in
Legacy columns for comparison. A separate monthly financial-summary CSV is saved
beside the repair CSV and included in review packets. Review its reconciliation
status and missing-cost count. Unequal or unconfirmed source fields stay blank;
a matching monthly total is not production approval. Previously processed months
need the normal correction review to select the new format. See
[the financial guide](repair_financial_v2.md) before changing a review Power BI query.

## Monthly folder checklist and review packets

Use **Settings** to select and save separate raw, local candidate and reserved
approved folders. Valid choices restore automatically. Select the month, then
**Discover month**. Read the missing-report checklist, confirm the
month and preview all discovered files. Resolve errors and review corrections,
then process and check every result. Click **Export review packet** only after the
intended current candidates for all three types have been saved. It exports current
manifest selections, so a failed newer attempt does not replace the last success.

Each new packet contains three report folders and packet.json with hashes/counts/
warnings. It is unapproved and does not belong in production Power BI. Exporting
never writes reports to the reserved approved folder. Files in nested history folders are
not discovered. Synchronization is unverified: unreadable or cloud-only files need
local availability checks through the approved sync client/IT procedure. Keep
candidate history on a local disk, single operator. Full steps and recovery limits:
[monthly workflow](monthly_workflow.md). Approval checks: [validation checklist](validation_checklist.md).

## First launch: Settings

Open **Settings** (shown automatically on a normal first launch). Use **Browse**
for Raw Data, Candidate Output and the reserved Approved Output folders. For
candidate storage you can choose **Use recommended local folder**. Keep candidate
history on this computer outside OneDrive, SharePoint and network sync; confirm
the local-storage checkbox. **Check Locations**, resolve the indicators, then
**Save Settings**. Missing folders require a separate creation confirmation. The
reserved approved folder may be created empty after confirmation; no report is
published there. Settings and preferred output format restore automatically next
launch. You do not need to edit TOML, run Python or open a terminal.

Raw reports belong in year-month/report-type subfolders. After setup: choose the
month, Discover Month, review missing reports, confirm, Preview Processing, resolve
errors/corrections, Process Reports, review Results and Export Review Packet when
eligible. Follow the separate departmental approval procedure. Saving folders does
not move originals/history; use the former base candidate folder to reuse history.
See the Settings guide supplied with the review build for detailed setup/recovery.

## Guided Mode and keyboard help

The left navigation has **Guided Mode** and **Brief / Detailed** (default Detailed).
Hover or focus a control for help, including disabled buttons. Press **F1** to read
its explanation in the Help page, or click **Explain this step**. The Help topic
selector and **Employee guide** work offline even if automatic tips are off.
Space/Enter activate supported focused buttons/options; disabled actions remain
inactive. Esc dismisses a tip. Your help choices are remembered without changing
cleaning results, dates, correction approvals or financial calculations.

Errors need resolution before the affected operation can proceed. Warnings need
review; repair source and calculated financial totals still require reconciliation.
Neither a saved candidate nor a review packet is a production-approved release.
Maintenance classification is available only in development comparison V3; direct
Microsoft/SharePoint integration is not enabled. Do not rename an unsupported TMA XLS file to CSV/XLSX to force processing.

If saved folders become unavailable, Settings keeps the choices and shows what
needs attention. **Reset to Defaults** asks first and only resets preferences;
it never deletes reports/history. Advanced import accepts earlier workspace TOML
as a draft; validate/reconfirm local storage and save. Export Sanitized Template
omits real paths/credentials. No OneDrive synchronization is verified by this app.

## Local and SharePoint-synced raw folders

Raw Data Browse can select local folders or reports already downloaded through the
organization's OneDrive sync client. Preview stops known offline/recall placeholders,
missing files and files that change or read only partly. Make required files available
on this device, wait for export/download completion, then preview again. Existence,
a green folder indicator or a successful local read does not verify cloud sync.

Candidate history, review packets, SQLite and authentication caches must remain on
trusted local disk outside sync services. The Advanced Settings storage diagnostics keep Microsoft
Graph unavailable: organizational sign-in and site/library selection are not enabled
in this prototype. No candidate is uploaded or published. Finance reconciliation is
not business approval. See sharepoint_foundation.md for developer tests and the
separate IT-authorized live-pilot requirements.


## Process Multiple Months — read-only inventory

In Settings, select and save **Raw folder layout**. Choose Standard for
YYYY-MM/report-type folders or SharePoint year/month for 01_Raw_Data / year /
YYYY-MM (Jan or full month name), with the three reports directly in each month.
The choice restores after restart; no original is moved or renamed.

Open **Process Multiple Months**, enter start/end as YYYY-MM (up to 120 months), and
**Discover Historical Reports**. Inspect Monthly completeness and Problems & files.
Found means one readable filename/format match, not validated contents or finances.
Missing, ambiguous, unavailable and unscanned months stay visible. Technical details
show captured versions/hashes. **Export Discovery Report** saves a new private local
JSON outside raw and synced folders; keep paths and file identities private.

To clean one complete month, use Process Reports → select that month → Discover
month → confirm → Preview Processing → review → Process Reports. Existing content
validation and explicit correction review still apply. Historical batch preview,
multi-month processing and snapshot buttons are a later milestone. Existing explicit
candidate packets/snapshot tools remain; no file is automatically approved or sent
to Power BI. Graph sign-in, business approval and publication remain disabled.

If a folder label disagrees with its number/year, or several exports match, resolve
it with the data owner; the app will not choose or reorganize sources. Legacy XLS
requires the supported workbook structure; renaming does not convert it. For unavailable/cloud-only files, use the
approved OneDrive/IT download procedure, wait for completion, then discover again.
Local readability never proves cloud synchronization. Stop ends after the current
read; later months remain Not scanned. See historical_backfill.md in the distribution
for supported names, synthetic practice and troubleshooting.


## Legacy TMA reports and missing assignments

The documented CU_Repair_WO_History_-_Previous_Month_(HI-042b)<digits>.xls family
is now recognized in shared month folders. Genuine Excel 97–2003 BIFF8 files can
be previewed without conversion or source modification. The workbook must still
have the exact supported month title, four/five headers, records and count footer.
Only Assigned To may be absent. The existing cleaner retains other valid records
with empty assignment fields and shows missing-column/source/retained counts.
CSV missing values are empty fields, not a fake employee or literal text null;
the optional backup-PBIX nullable-assignment query is described in
legacy_tma_compatibility.md. Existing text-blank pilot semantics remain unchanged.

Previous_Month in a filename does not establish the reporting month. Review title,
request dates, source/retained counts and exclusions before processing. XLS/XLSX
duplicates are ambiguous; the app never prefers a format. Invalid, encrypted,
corrupt or unknown layouts stop safely. Do not rename, convert in place or edit
SharePoint originals. Any May real-data acceptance is owner-initiated, against the
original workbook, in a separate private local candidate directory. The actual May
file has not been verified by these synthetic tests. Old TMA candidates may require
explicit correction review after the cleaner-version change; old revisions remain.


## Timestamped Previous Month TMA export

The owner-described HI-042b XLS layout is supported separately from the earlier
footer format: one exact CU_Repair_WO_History_-_Previous sheet, numeric generation
serial in row 1, exact report title row 2, blank row 3, four headings row 4, and
records from row 5 through the final row with no footer. The calendar month before
the numeric generation timestamp must match your selected month, and retained
request dates must also match. Text timestamps and other layouts need review;
no date or assignment is guessed and no original file is edited.

For May's owner-inspected file, preview should show 85 physical rows, 81 source
records and 81 parseable May dates, subject to the unchanged record exclusions.
Missing Assigned To is warned and counted, with blank CSV fields. Review the
actual IDs, date range, counts, warnings and source hash before processing into a
separate private local test candidate folder. June requires a July generation
timestamp and June request dates; do not assume May's count applies. Follow
tma_timestamped_layout.md in the distribution for the full May/June checklist.
Candidates remain unapproved; Graph, approval and publishing controls stay disabled.


## If a verified May workbook is still rejected

Use tma_structure_debug.md for exact Windows commands to identify the active Git
commit, loaded TMA module and running executable. Settings → Advanced Settings
shows the TMA module path and diagnostic build marker. The new private read-only
inspector reports counts and failed conditions without employee cells or actual
source names/paths. A downloaded executable is not updated by switching Git branches.

The reader must retain Excel formatting for leading-zero IDs, but blank formatting
outside the report can inflate worksheet dimensions. Only trailing formatting-only
EMPTY/BLANK cells are excluded from timestamped content bounds. A real fifth data
column still fails; no record, date or unknown field is removed to force acceptance.
The original workbook stays unchanged. After a passing diagnostic, repeat private
May preview/count/hash acceptance; no candidate is approved or published.


## Preview historical months together

Open Process Multiple Months after choosing the raw root/layout in Settings. Enter start
and end as YYYY-MM, Discover, then **Preview Selected Months**. All three report
types are checked for every month in that range, without creating candidates.
Select a month and open Problems & files for counts, exclusions, missing values,
date checks and financial warnings. Technical details retains hashes/provenance.
Stop finishes the active file and leaves later reports Not previewed. Missing
reports are never zero reports. Changed sources require rediscovery.

Preview success is not independent business validation. Reported costs remain
separate from estimates and legacy calculations; missing costs stay missing.
Export Preview Report optionally writes a new local nonproduction diagnostic CSV
or JSON outside workspace/synced/approved folders. Do not ingest it into Power BI.
Historical range/results are session-only; saved root/layout and the separate
single reporting month retain their normal persistence. No batch processing,
approval or publication is enabled. See the historical batch preview guide in the
repository for synthetic and January–June Windows acceptance instructions.


If a historical month contains an Office lock or incomplete-download file, batch
preview ignores that extra and reports its count separately. It does not delete
it. Real reports still undergo their own integrity and cleaning checks. A missing,
ambiguous or changed source remains a real report problem. After updating this
fix, Discover again before previewing January–June; old failures are not refreshed
automatically. Never treat preview success as approval.


## Process historical months into local candidates

Discover and preview a range first. In Process Multiple Months → Batch processing, select
report rows/months and report types, then Review Processing Plan. Inspect existing
candidates, proposed actions, counts and warnings. Check the processing-intent
statement and confirm **Process Selected Reports & Save Candidates**. Scroll the panel if the controls
are below the viewport. This always uses Power BI CSV candidates with repair v2;
the single-report Legacy preference stays separate. Snapshot generation is a later,
separate step in the Power BI snapshot tab; it does not clean raw reports.

Unchanged candidates skip. Corrections remain blocked here; select one and open
the single-report correction workflow for its own month/preview/confirmation. The
batch checkbox does not approve data or authorize replacements. Stop After Current
Report finishes an active commit and leaves later rows Not started. Results show
saved/unchanged/review/failed/stopped counts and readable warnings; select rows
for details. Private output locations and original status categories remain under
Technical details and the diagnostic export. Open candidate folder points to normalized local history.

Restart never runs an old plan. Fresh discovery/preview/plan/confirmation consults
durable history and skips completed equivalent files. Never recursively ingest
versions or orphan directories into Power BI. Optional processing-summary CSV/JSON
is a private nonproduction diagnostic outside raw/candidate/approved/synced folders.
No original is modified and no review request, approval, upload, snapshot or Power BI
refresh is automatic. Test this first using a separate local candidate workspace.

## Simplified monthly processing

On **Process Multiple Months**, enter the inclusive start and end months and select
**Check Files**. Choose a completed `snapshot` baseline for an update, or explicitly
choose an independent initial build, then choose a trusted local output parent. The
check is read-only and lists missing reports, validation warnings, candidate state,
financial evidence and the proposed update. It does not approve or commit candidates.

If candidates require processing or correction, use **Review candidates requiring
attention**. The existing candidate plan requires explicit confirmation for new
candidates; corrections use the individual report workflow. Return to the monthly
screen and check again. Once every selected candidate is committed and the update
plan is eligible, **Create Exports** asks for plan and compatibility confirmation;
changes to earlier history require separate confirmation. A new immutable local,
unapproved snapshot is produced. **Open Output Folder** opens the newly completed
snapshot or an explicitly checked previous baseline. It does not publish or refresh
Power BI. Use **Advanced review and tools** for the existing detailed controls.

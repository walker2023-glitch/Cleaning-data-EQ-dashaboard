"""Automated, visible-window smoke check using only bundled synthetic samples."""

import csv
import json
from pathlib import Path
from time import monotonic

from equipment_data_manager.processing.models import ProcessingStatus as Status, ReportType


def write_progress(directory, state, app=None, *, stage='desktop'):
    """Synthetic smoke heartbeat: allowlisted phase/state only, no report cells."""
    payload=dict(stage=stage,phase=state['phase'],elapsed_seconds=round(monotonic()-state['started'],1),
        job=app.job if app is not None else '',worker_busy=bool(app.worker.busy) if app is not None else False,
        settings_busy=bool(app.settings_worker.busy) if app is not None else False)
    (Path(directory)/'smoke-progress.json').write_text(json.dumps(payload),encoding='utf-8')


def run_smoke(directory: Path | None) -> int:
    if directory is None:
        return 2
    from equipment_data_manager.ui.app import EquipmentDataManager, sample_path

    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    # Each check uses a new output store, even if the diagnostic directory exists.
    write_progress(directory,{'phase':-1,'started':monotonic()},stage='startup')
    from tempfile import mkdtemp
    workspace = Path(mkdtemp(prefix="desktop-check-", dir=directory))
    source = workspace / "synthetic.csv"
    source.write_bytes(sample_path(ReportType.REPAIRS).read_bytes())
    from equipment_data_manager.ui.workflow import DesktopWorkflow
    app = EquipmentDataManager(workspace / "candidates", workflow=DesktopWorkflow(workspace / "candidates"))
    state = {"phase": 0, "started": monotonic(), "first_artifact": None, "status": "failed"}
    app.set_files([str(source)])
    app.month.set("September")
    app.year.set("2026")
    app.month_confirmed.set(True)

    def finish(passed):
        state["status"] = "passed" if passed else "failed"
        (directory / "desktop-smoke.json").write_text(json.dumps({
            "status": state["status"], "phase": state["phase"], "failure_kind": state.get("failure_kind"),
            "checks": ["window", "preview_without_writes", "M1_processing", "duplicate_skip",
                       "explicit_correction_review", "previous_revision_retained", "history", "TMA_XLSX_preview_process", "powerbi_all_report_types", "publication_blocked", "monthly_discovery", "mixed_preview_process", "candidate_review_packet", "approved_folder_untouched", "visual_settings", "saved_preferences", "guided_brief_detailed", "F1_help", "bundled_employee_guide", "restart_restores_settings", "monthly_review_evidence", "local_unsent_request", "final_approval_publish_disabled", "reporting_month_restored", "review_sections", "identity_unavailable", "historical_standard_inventory", "historical_sharepoint_inventory", "historical_export", "folder_layout_restored", "legacy_xls_preview_process", "missing_assignment_counts", "legacy_xls_source_hash", "timestamped_tma_june", "timestamped_tma_counts", "timestamped_tma_source_hash", "historical_batch_preview", "historical_batch_no_writes", "historical_batch_export", "historical_ignored_extra_notice", "historical_processing_plan", "historical_processing_confirmation", "historical_candidate_commit", "historical_processing_retry_skip", "historical_dataset_selected_revisions", "historical_dataset_integrity", "historical_dataset_repeatability", "historical_dataset_no_candidate_mutation", "comparison_development_action", "comparison_projection_integrity", "comparison_retained_canonical_lineage", "monthly_update_recommendation", "monthly_update_explicit_confirmation", "monthly_update_version_and_retry", "simplified_monthly_primary_actions", "advanced_individual_report_navigation"],
        }, indent=2), encoding="utf-8")
        app._close()

    def advance():
        try:
            heartbeat=(state['phase'],app.job,app.worker.busy,app.settings_worker.busy)
            if heartbeat!=state.get('heartbeat') or monotonic()-state.get('heartbeat_time',0)>2:
                write_progress(directory,state,app)
                state['heartbeat']=heartbeat;state['heartbeat_time']=monotonic()
            if monotonic() - state["started"] > 90:
                finish(False)
                return
            if app.worker.busy or app.settings_worker.busy:
                app.after(50, advance)
                return
            phase = state["phase"]
            if phase == 0:
                assert app.settings_page.graph_button.cget('state') == 'disabled'
                assert 'synchronization unverified' in app.settings_page.connection_status.cget('text')
                app.preview_button.invoke()
            elif phase == 1:
                assert app.previews[0].result.status == Status.SUCCESS
                assert not app.workflow.output_root.exists()
                app.process_button.invoke()
            elif phase == 2:
                assert app.results[0].result.status == Status.SUCCESS
                assert "Saved successfully" in app.table.item("0", "values")[3]
                assert "SHA-256" not in app.detail.get("1.0", "end")
                app.technical_button.invoke()
                assert "SHA-256" in app.technical_detail.get("1.0", "end")
                app.technical_button.invoke()
                state["first_artifact"] = app.results[0].result.output_location
                assert "History" not in app.navigation and "Review & Approval" not in app.navigation
                assert app.navigation["Historical Data"].cget("text") == "Process Multiple Months"
                app.show_page("Process Reports")
                app.preview_button.invoke()
            elif phase == 3:
                assert app.previews[0].result.status == Status.SKIPPED
                app.process_button.invoke()
            elif phase == 4:
                assert app.results[0].result.status == Status.SKIPPED
                source.write_bytes(source.read_bytes().replace(b"$10.00", b"$20.00"))
                app.set_files([str(source)])
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 5:
                assert app.previews[0].result.status == Status.NEEDS_REVIEW
                assert app.process_button.cget("state") == "disabled"
                app.review_button.invoke()
                app.update_idletasks()
                assert app.dialog.confirm_button.cget("state") == "disabled"
                app.dialog.confirmation_check.toggle()
                app.dialog.confirm_button.invoke()
                assert app.can_process()
                assert "no correction has been saved" in app.status.get()
                assert len(app.workflow.coordinator.store.history()) == 1
                app.process_button.invoke()
            elif phase == 6:
                assert app.results[0].result.status == Status.SUCCESS
                assert state["first_artifact"].is_file()
                assert app.results[0].result.output_location != state["first_artifact"]
                app.show_page("Settings"); app.settings_page.history_button.invoke()
            elif phase == 7:
                assert len(app.history_entries) == 2
                assert sum(entry.is_current for entry in app.history_entries) == 1
                app.report_buttons[2].invoke()
                app.sample_button.invoke()
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 8:
                assert app.previews[0].result.code == "ready_to_process"
                assert app.previews[0].result.output_rows == 3
                app.process_button.invoke()
            elif phase == 9:
                assert app.results[0].result.status == Status.SUCCESS
                assert app.results[0].result.output_rows == 3
                app.format_selector.set("Power BI CSV candidate")
                app._output_format_changed()
                app.show_page("Process Reports")
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 10:
                assert app.previews[0].result.code == "ready_to_process"
                assert app.previews[0].result.cleaned.schema[0].name == "WorkOrderId"
                assert "production_publication_blocked" in app.previews[0].result.warnings
                app.process_button.invoke()
            elif phase == 11:
                assert app.results[0].result.status == Status.SUCCESS
                assert app.results[0].result.output_rows == 3
                app.report_buttons[0].invoke()
                app.sample_button.invoke()
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 12:
                assert app.previews[0].result.code == "ready_to_process"
                assert app.previews[0].result.cleaned.schema[0].name == "LegacyRowNumber"
                app.process_button.invoke()
            elif phase == 13:
                assert app.results[0].result.status == Status.SUCCESS
                assert app.results[0].result.output_location.read_text(encoding="utf-8").startswith("LegacyRowNumber,")
                with app.results[0].result.output_location.open(encoding='utf-8', newline='') as stream:
                    repairs = list(csv.DictReader(stream))
                assert repairs and all(row['SchemaVersion'] == '2' for row in repairs)
                assert {'ReportedTotalCost', 'EstimatedLaborCost', 'LegacyPartsCost'} <= repairs[0].keys()
                from equipment_data_manager.processing.repair_financial import verify_summary
                assert verify_summary(app.results[0].result.artifact) is not None
                app.report_buttons[1].invoke()
                app.sample_button.invoke()
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 14:
                assert app.previews[0].result.code == "ready_to_process"
                assert app.previews[0].result.cleaned.schema[0].name == "EquipmentId"
                app.process_button.invoke()
            elif phase == 15:
                assert app.results[0].result.status == Status.SUCCESS
                assert len(app.workflow.coordinator.store.history()) == 3
                assert state["first_artifact"].is_file()
                # Route bundled synthetic inputs through the actual monthly UI.
                for kind in ReportType:
                    folder = workspace / "raw" / "2026-01" / kind.value
                    folder.mkdir(parents=True)
                    sample = sample_path(kind)
                    raw = sample.read_bytes()
                    if sample.suffix == ".csv":
                        raw = raw.replace(b"2026-09", b"2026-01")
                    (folder / sample.name).write_bytes(raw)
                config = workspace / "workspace.toml"
                config.write_text('raw_folder="raw"\ncandidate_folder="monthly-candidates"\napproved_folder="approved"\n', encoding="utf-8")
                from tkinter import filedialog
                original_picker = filedialog.askopenfilename
                try:
                    filedialog.askopenfilename = lambda **kwargs: str(config)
                    app.workspace_button.invoke()
                finally:
                    filedialog.askopenfilename = original_picker
                assert app.workflow.output_format == "powerbi"
                app.month.set("January")
                app.scan_button.invoke()
            elif phase == 16:
                assert len(app.sources) == 3 and not app.monthly_selection.missing
                assert not app.workflow.output_root.exists()
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 17:
                assert len(app.previews) == 3 and app.can_process()
                assert not app.workflow.output_root.exists()
                app.process_button.invoke()
            elif phase == 18:
                assert len(app.results) == 3 and all(e.result.status == Status.SUCCESS for e in app.results)
                app.packet_button.invoke()
            elif phase == 19:
                packets = tuple((app.workspace.candidate_folder / "review_packets").iterdir())
                assert len(packets) == 1
                packet = json.loads((packets[0] / "packet.json").read_text(encoding="utf-8"))
                assert packet["status"] == "CandidateUnverified" and packet["production_ready"] is False
                assert packet["sync_verified"] is False and len(packet["files"]) == 3
                assert len(packet['supplemental_files']) == 1
                assert packet['supplemental_files'][0]['report_type'] == 'repair_financial_summary'
                assert (packets[0] / packet['supplemental_files'][0]['file']).is_file()
                assert not app.workspace.approved_folder.exists()
                assert "Candidate review packet saved" in app.status.get()
                # Persist the already existing workspace through the actual form.
                # Keep the reserved approved folder absent: no publication occurs.
                app.settings_page.path_vars['approved_folder'].set(str(workspace / 'reserved-approved'))
                (workspace / 'reserved-approved').mkdir()
                app.settings_page.local_confirmed.set(True)
                app.settings_page.save_button.invoke()
            elif phase == 20:
                assert 'Settings saved' in app.status.get()
                assert app.settings_store.path.exists()
                assert app.saved_settings.preferences.candidate_local_confirmed
                assert app.settings_store.load().preferences.reporting_period=='2026-01'
                assert app.page == 'Historical Data'
                app.advanced_report_button.invoke()
                app.help_level.set('Brief')
                app.help_preferences_changed()
            elif phase == 21:
                assert app.settings_store.load().preferences.detail == 'brief'
                app.guidance.schedule(app.process_button,'process')
                app.guidance.show()
                assert app.guidance.popup is not None
                app.guidance.hide()
                app.guided_switch.toggle()
            elif phase == 22:
                assert app.settings_store.load().preferences.guided is False
                app.guidance.schedule(app.process_button,'process')
                assert app.guidance.pending is None and app.guidance.popup is None
                app.guidance.key='preview'
                app.event_generate('<F1>')
                app.update_idletasks()
                assert app.page == 'Help'
                assert 'Checks the selected files' in app.help_text.get('1.0','end')
                app.show_employee_guide()
                assert 'Equipment Data Manager' in app.help_text.get('1.0','end')
                app.help_level.set('Detailed')
                app.help_preferences_changed()
            elif phase == 23:
                assert app.settings_store.load().preferences.detail == 'detailed'
                app.load_startup_settings()
            elif phase == 24:
                assert app.settings_page.graph_button.cget('state') == 'disabled'
                assert app.page == 'Historical Data' and app.workspace is not None
                assert not app.guided.get() and app.explanation_level.get() == 'Detailed'
                assert list((workspace / 'reserved-approved').iterdir()) == []
                app.show_page('Review & Approval')
                app.business_review_page.load_button.invoke()
            elif phase == 25:
                page = app.business_review_page
                assert page.captured is not None and not page.captured['evidence']['missing_reports']
                assert page.tabs.get() == 'Overview' and 'REPORT COUNTS' in page.counts.get('1.0','end')
                assert page.sign_in_button.cget('state') == 'disabled'
                assert page.approve_button.cget('state') == page.publish_button.cget('state') == 'disabled'
                page.note.insert(0, 'Synthetic packaged-smoke evidence only')
                page.request_button.invoke()
            elif phase == 26:
                page = app.business_review_page
                records = page.service().history()
                assert len(records) == 1 and records[0]['approval'] is None
                assert page.service().status(records[0]) == 'ReviewRequestedLocallyNotSent'
                assert page.approve_button.cget('state') == page.publish_button.cget('state') == 'disabled'
                assert list((workspace / 'reserved-approved').iterdir()) == []
                app.show_page('Historical Data')
                app.historical_page.start.set('2026-01')
                app.historical_page.end.set('2026-02')
                app.historical_page.discover_button.invoke()
            elif phase == 27:
                page = app.historical_page
                assert page.inventory.months[0].complete
                assert not page.inventory.months[1].complete
                assert len(page.table.get_children()) == 2
                # Build a second SYNTHETIC raw tree, without moving any source.
                folder = workspace / 'sharepoint-raw' / '2026' / '2026-01 (January)'
                folder.mkdir(parents=True)
                names = ['CompuClean Repair Report.csv', 'CompuClean Service Orders List.csv', 'Work Orders January 2026.xlsx']
                for kind, name in zip(ReportType, names):
                    sample = sample_path(kind)
                    raw = sample.read_bytes()
                    if sample.suffix == '.csv':
                        raw = raw.replace(b'2026-09', b'2026-01')
                    (folder / name).write_bytes(raw)
                app.settings_page.path_vars['raw_folder'].set(str(workspace / 'sharepoint-raw'))
                app.settings_page.folder_layout.set('SharePoint year/month layout')
                app.settings_page.save_button.invoke()
            elif phase == 28:
                assert app.settings_store.load().preferences.folder_layout == 'sharepoint_year_month'
                app.show_page('Historical Data')
                assert app.historical_page.inventory is None
                app.historical_page.discover_button.invoke()
            elif phase == 29:
                page = app.historical_page
                assert page.inventory.months[0].complete and not page.inventory.months[1].complete
                from tkinter import filedialog
                original = filedialog.asksaveasfilename
                try:
                    filedialog.asksaveasfilename = lambda **kwargs: str(workspace / 'historical-inventory.json')
                    page.export_button.invoke()
                finally:
                    filedialog.asksaveasfilename = original
            elif phase == 30:
                report = json.loads((workspace / 'historical-inventory.json').read_text(encoding='utf-8'))
                assert report['inventory_only'] and report['processing_performed'] is False
                assert report['approval'] == 'not_granted' and report['sync_verified'] is False
                assert list((workspace / 'reserved-approved').iterdir()) == []
                assert app.business_review_page.approve_button.cget('state') == app.business_review_page.publish_button.cget('state') == 'disabled'
                # Exercise genuine bundled synthetic BIFF8 through the real picker route.
                from importlib.resources import files
                legacy = files('equipment_data_manager').joinpath('resources/samples/tma_legacy_sample.xls').read_bytes()
                folder = workspace / 'sharepoint-raw/2026/2026-05 (May)'
                folder.mkdir()
                state['legacy_path'] = folder / 'CU_Repair_WO_History_-_Previous_Month_(HI-042b)1234567890.xls'
                state['legacy_path'].write_bytes(legacy)
                state['legacy_bytes'] = legacy
                app.show_page('Process Reports')
                app.month.set('May')
                app.scan_button.invoke()
            elif phase == 31:
                assert len(app.sources) == 1 and app.sources[0].name.endswith('.xls')
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 32:
                result = app.previews[0].result
                assert result.status == Status.SUCCESS and result.output_rows == 2
                assert 'tma_assigned_to_source_column_missing_retained:2' in result.warnings
                app.process_button.invoke()
            elif phase == 33:
                from hashlib import sha256
                result = app.results[0].result
                assert result.status == Status.SUCCESS and result.output_rows == 2
                assert result.artifact.source_hash == sha256(state['legacy_bytes']).hexdigest()
                with result.output_location.open(newline='', encoding='utf-8') as stream:
                    rows = list(csv.DictReader(stream))
                assert all(row['AssignedTo'] == '' for row in rows)
                assert rows[0]['WorkOrderId'] == '000123'
                assert state['legacy_path'].read_bytes() == state['legacy_bytes']
                assert list((workspace / 'reserved-approved').iterdir()) == []
                assert app.business_review_page.approve_button.cget('state') == app.business_review_page.publish_button.cget('state') == 'disabled'
                from importlib.resources import files
                timestamped = files('equipment_data_manager').joinpath('resources/samples/tma_timestamped_sample.xls').read_bytes()
                folder = workspace / 'sharepoint-raw/2026/2026-06 (June)'
                folder.mkdir()
                state['timestamped_path'] = folder / 'CU_Repair_WO_History_-_Previous_Month_(HI-042b)1234567891.xls'
                state['timestamped_path'].write_bytes(timestamped)
                state['timestamped_bytes'] = timestamped
                app.show_page('Process Reports')
                app.month.set('June')
                app.scan_button.invoke()
            elif phase == 34:
                assert len(app.sources) == 1
                app.month_confirmed.set(True)
                app.preview_button.invoke()
            elif phase == 35:
                result = app.previews[0].result
                assert result.status == Status.SUCCESS and result.input_rows == result.output_rows == 3
                assert 'tma_timestamped_previous_month_layout' in result.warnings
                assert 'tma_physical_worksheet_rows:7' in result.warnings
                assert 'tma_formatting_only_edges_ignored' in result.warnings
                assert 'tma-structure-v1-content-bounds' in app.runtime_info
                app.process_button.invoke()
            elif phase == 36:
                from hashlib import sha256
                result = app.results[0].result
                assert result.status == Status.SUCCESS and result.output_rows == 3
                assert result.artifact.source_hash == sha256(state['timestamped_bytes']).hexdigest()
                with result.output_location.open(newline='', encoding='utf-8') as stream:
                    rows = list(csv.DictReader(stream))
                assert all(r['AssignedTo'] == '' and r['RequestDate'].startswith('2026-06-') for r in rows)
                assert state['timestamped_path'].read_bytes() == state['timestamped_bytes']
                assert state['legacy_path'].read_bytes() == state['legacy_bytes']
                assert list((workspace / 'reserved-approved').iterdir()) == []
                assert app.business_review_page.approve_button.cget('state') == app.business_review_page.publish_button.cget('state') == 'disabled'
                (workspace / 'sharepoint-raw/2026/2026-01 (January)/~$Work Orders January 2026.xlsx').write_bytes(b'SYNTHETIC OFFICE LOCK - NEVER READ')
                # A new invented February month ensures packaged batch creation is exercised.
                from openpyxl import Workbook
                folder = workspace / 'sharepoint-raw/2026/2026-02 (February)'
                folder.mkdir(parents=True)
                for kind, name in [(ReportType.REPAIRS, 'CompuClean Repair Report.csv'), (ReportType.SERVICE_ORDERS, 'CompuClean Service Orders List.csv')]:
                    (folder / name).write_bytes(sample_path(kind).read_bytes().replace(b'2026-09', b'2026-02').replace(b'2026-02-30', b'2026-02-28'))
                book = Workbook(); sheet = book.active
                for row in [['CU Repair WO History — February 2026','','','',''],
                            ['Work Order #','Request Date','Requestor','Request','Assigned To'],
                            ['000439','02/15/2026','Synthetic Requestor','Synthetic request',''],
                            ['Total: 1 records','','','','']]: sheet.append(row)
                book.save(folder / 'Work Orders February 2026.xlsx');book.close()
                state['batch_before'] = {str(p): sha256(p.read_bytes()).hexdigest()
                    for p in workspace.rglob('*') if p.is_file()}
                app.show_page('Historical Data')
                app.historical_page.start.set('2026-01')
                app.historical_page.end.set('2026-06')
                app.historical_page.discover_button.invoke()
            elif phase == 37:
                assert app.historical_page.preview_button.cget('state') == 'normal'
                app.historical_page.preview_button.invoke()
            elif phase == 38:
                from hashlib import sha256
                page = app.historical_page
                assert page.batch is not None and len(page.batch.reports) == 18
                assert all(r.retained_records is not None for r in page.batch.reports[:3])
                notice, = page.batch.inventory_notices
                assert notice.month == '2026-01' and notice.code == 'historical_temporary_file_ignored' and notice.count == 1
                assert all(not r.source_filename.startswith('~$') for r in page.batch.reports)
                june = next(r for r in page.batch.reports if r.month == '2026-06' and r.report_type == 'tma_work_orders')
                assert june.retained_records == 3 and 'tma_timestamped_previous_month_layout' in june.warnings
                after = {str(p): sha256(p.read_bytes()).hexdigest() for p in workspace.rglob('*') if p.is_file()}
                assert after == state['batch_before']
                assert any(r.status == 'missing' for r in page.batch.reports)
                from tkinter import filedialog
                original = filedialog.asksaveasfilename
                try:
                    filedialog.asksaveasfilename = lambda **kwargs: str(workspace / 'batch-preview.csv')
                    page.preview_export_button.invoke()
                finally:
                    filedialog.asksaveasfilename = original
            elif phase == 39:
                assert 'NonproductionDiagnosticPreview' in (workspace / 'batch-preview.csv').read_text(encoding='utf-8-sig')
                assert app.business_review_page.approve_button.cget('state') == app.business_review_page.publish_button.cget('state') == 'disabled'
                app.historical_page.show_review()
                app.historical_page.tabs.set('Batch processing')
                processing=app.historical_page.processing
                processing.select_all();processing.plan_button.invoke()
            elif phase == 40:
                processing=app.historical_page.processing
                assert processing.winfo_ismapped()
                processing._parent_canvas.yview_moveto(1)
                app.update_idletasks()
                assert processing.plan is not None and sum(i.action=='create' for i in processing.plan.items)>=3
                assert processing.process_button.cget('state')=='disabled'
                state['batch_corrections']=[(i.month,i.report_type,i.preview.existing_revision) for i in processing.plan.items if i.action=='correction']
                from tkinter import messagebox
                original=messagebox.askyesno
                try:
                    messagebox.askyesno=lambda *args,**kwargs: True
                    processing.confirm.toggle();processing.process_button.invoke()
                finally:messagebox.askyesno=original
            elif phase == 41:
                from equipment_data_manager.processing.repair_financial import powerbi_coordinator
                engine=powerbi_coordinator(app.workspace.candidate_folder)
                run=app.historical_page.processing.run
                assert run is not None and run.summary['created']>=3
                assert run.summary['failed']==run.summary['blocked']==0
                entries=engine.store.history();state['batch_history_size']=len(entries)
                for month,kind,revision in state['batch_corrections']:
                    assert next(e for e in entries if e.period==month and e.report_type==kind and e.is_current).artifact.revision_id==revision
                assert list((workspace/'reserved-approved').iterdir())==[]
                app.historical_page.discover_button.invoke()
            elif phase == 42:
                app.historical_page.preview_button.invoke()
            elif phase == 43:
                processing=app.historical_page.processing
                processing.select_all();processing.plan_button.invoke()
            elif phase == 44:
                processing=app.historical_page.processing
                assert not any(i.action=='create' for i in processing.plan.items)
                assert any(i.action=='skip' for i in processing.plan.items)
                from tkinter import messagebox
                original=messagebox.askyesno
                try:
                    messagebox.askyesno=lambda *args,**kwargs: True
                    processing.confirm.toggle();processing.process_button.invoke()
                finally:messagebox.askyesno=original
            elif phase == 45:
                from equipment_data_manager.processing.repair_financial import powerbi_coordinator
                assert app.historical_page.processing.run.summary['created']==0
                assert len(powerbi_coordinator(app.workspace.candidate_folder).store.history())==state['batch_history_size']
                assert app.business_review_page.approve_button.cget('state')==app.business_review_page.publish_button.cget('state')=='disabled'
                page=app.historical_page
                page.start.set('2026-02');page.end.set('2026-02')
                page.tabs.set('Power BI snapshot');page.dataset.preview_button.invoke()
            elif phase in (46,48):
                dataset=app.historical_page.dataset
                assert dataset.plan.ready and len(dataset.plan.selections)==3
                from tkinter import filedialog,messagebox
                pick,confirm=filedialog.askdirectory,messagebox.askyesno
                try:
                    filedialog.askdirectory=lambda **kwargs:str(workspace/'snapshot-test-output')
                    messagebox.askyesno=lambda *args,**kwargs:True
                    dataset.compatibility.toggle();dataset.local_check.toggle()
                    dataset.create_button.invoke()
                finally:filedialog.askdirectory,messagebox.askyesno=pick,confirm
            elif phase in (47,49):
                from equipment_data_manager.processing.repair_financial import powerbi_coordinator
                from equipment_data_manager.historical_dataset import validate_dataset
                dataset=app.historical_page.dataset
                assert dataset.output is not None
                manifest=validate_dataset(dataset.output)
                digests=[e['sha256'] for e in manifest['datasets']]
                assert len(digests)==4 and not manifest['production_ready']
                assert len(powerbi_coordinator(app.workspace.candidate_folder).store.history())==state['batch_history_size']
                assert app.business_review_page.approve_button.cget('state')==app.business_review_page.publish_button.cget('state')=='disabled'
                if phase==47:
                    state['dataset_hashes']=digests;dataset.preview_button.invoke()
                else:
                    assert state['dataset_hashes']==digests
            elif phase == 50:
                from tkinter import filedialog,messagebox
                dataset=app.historical_page.dataset
                dataset.development_button.invoke()
                choices=iter([dataset.output,workspace/'comparison-output'])
                pick,confirm=filedialog.askdirectory,messagebox.askyesno
                try:
                    filedialog.askdirectory=lambda **kwargs:str(next(choices))
                    messagebox.askyesno=lambda *args,**kwargs:True
                    dataset.comparison_button.invoke()
                finally:filedialog.askdirectory,messagebox.askyesno=pick,confirm
                assert app.worker.busy
            elif phase == 51:
                from equipment_data_manager.comparison_export import validate_comparison
                from equipment_data_manager.historical_dataset import validate_dataset
                dataset=app.historical_page.dataset
                comparison=validate_comparison(dataset.comparison_output)
                assert comparison['export_schema']=='comparison-preview-v3'
                assert 'warning_counts' in comparison and (dataset.comparison_output/'audit/diagnostics.csv').exists()
                assert 'Building labels are format-based' in dataset.detail.get('1.0','end')
                assert len(comparison['datasets'])==5 and not comparison['production_ready']
                assert (dataset.comparison_output/'Equipment_History.csv').exists()
                assert (dataset.comparison_output/'audit/equipment_observations.csv').exists()
                assert validate_dataset(dataset.output)['status']=='CandidateUnverified'
                monthly=dataset.monthly
                monthly.baseline=dataset.output
                state['monthly_baseline']=dataset.output
                monthly.destination=workspace/'monthly-no-change'
                monthly.preview_button.invoke()
            elif phase == 52:
                monthly=app.historical_page.dataset.monthly
                assert monthly.plan.recommendation=='No Update Needed'
                assert monthly.generate_button.cget('state')=='disabled'
                assert not monthly.destination.exists()
                from tkinter import messagebox
                confirm=messagebox.askyesno
                try:
                    messagebox.askyesno=lambda *args,**kwargs:True
                    monthly.initial_button.invoke()
                finally:messagebox.askyesno=confirm
                monthly.destination=workspace/'monthly-initial'
                monthly.preview_button.invoke()
            elif phase == 53:
                monthly=app.historical_page.dataset.monthly
                assert monthly.plan.recommendation=='Rebuild History'
                assert monthly.generate_button.cget('state')=='disabled'
                from tkinter import messagebox
                confirm=messagebox.askyesno
                try:
                    monthly.confirm.toggle()
                    messagebox.askyesno=lambda *args,**kwargs:False
                    monthly.generate_button.invoke()
                    assert not app.worker.busy and not monthly.destination.exists()
                    messagebox.askyesno=lambda *args,**kwargs:True
                    monthly.generate_button.invoke()
                finally:messagebox.askyesno=confirm
                assert app.worker.busy
            elif phase == 54:
                from equipment_data_manager.historical_dataset import validate_dataset
                dataset=app.historical_page.dataset;monthly=dataset.monthly
                assert dataset.output!=state['monthly_baseline']
                manifest=validate_dataset(dataset.output)
                assert [e['sha256'] for e in manifest['datasets']]==state['dataset_hashes']
                assert validate_dataset(state['monthly_baseline'])['complete']
                assert 'Saved successfully' in monthly.recommendation.cget('text')
                monthly.baseline=dataset.output
                monthly.destination=workspace/'monthly-retry'
                monthly.preview_button.invoke()
            elif phase == 55:
                monthly=app.historical_page.dataset.monthly
                assert monthly.plan.recommendation=='No Update Needed'
                assert not monthly.destination.exists() and monthly.generate_button.cget('state')=='disabled'
                page=app.historical_page
                page.show_simple()
                assert [page.simple.check_button.cget('text'), page.simple.create_button.cget('text'),
                        page.simple.open_button.cget('text')] == ['Check Files', 'Create Exports', 'Open Output Folder']
                assert page.simple.create_button.cget('state') == 'disabled'
                app.advanced_report_button.invoke()
                assert app.page == 'Process Reports'
                app.return_monthly_button.invoke()
                assert app.page == 'Historical Data' and page.simple.result is None
                app.month.set('January');app.show_page('Process Reports')
                finish(True);return
            state["phase"] += 1
            app.after(50, advance)
        except Exception as exc:
            state["failure_kind"]=type(exc).__name__
            finish(False)

    app.after(100, advance)
    app.mainloop()
    if state["status"] != 'passed':
        return 1
    # A real restart is another process: do not reuse Tk's global trackers.
    import subprocess
    import sys
    launch=[sys.executable] if getattr(sys,'frozen',False) else [sys.executable,'-m','equipment_data_manager.ui.app']
    write_progress(directory,state,stage='restart')
    try:
        child=subprocess.run(launch+['--smoke-restore-settings',str(app.settings_store.path),'--smoke-dir',str(directory)],timeout=35)
        outcome={'passed':child.returncode==0,'exit_code':child.returncode}
    except (OSError,subprocess.TimeoutExpired):
        outcome={'passed':False,'exit_code':'launch_or_timeout'}
    if not outcome['passed']:
        report=json.loads((directory/'desktop-smoke.json').read_text(encoding='utf-8'))
        report['status']='failed'
        report['restart_exit_code']=outcome.get('exit_code')
        (directory/'desktop-smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if outcome['passed'] else 1


def run_restore_smoke(settings_path, report_directory=None):
    """Fresh-process source/executable restart; reads only synthetic settings."""
    from equipment_data_manager.ui.app import EquipmentDataManager
    from equipment_data_manager.settings import SettingsStore
    from equipment_data_manager.historical import LAYOUT_LABELS
    expected_layout=SettingsStore(settings_path).load().preferences.folder_layout
    restored=EquipmentDataManager(settings_path=settings_path)
    outcome={'passed':False,'started':monotonic()}
    def check():
        if restored.settings_worker.busy and monotonic()-outcome['started']<30:
            restored.after(50,check)
            return
        outcome['passed']=(not restored.settings_worker.busy and restored.workspace is not None
            and restored.page=='Historical Data' and not restored.guided.get()
            and restored.explanation_level.get()=='Detailed'
            and (not restored.saved_settings.preferences.reporting_period
                or restored.period()==restored.saved_settings.preferences.reporting_period)
            and restored.saved_settings.preferences.folder_layout==expected_layout
            and restored.settings_page.folder_layout.get()==LAYOUT_LABELS[expected_layout]
            and not restored.month_confirmed.get())
        if report_directory is not None:
            report=dict(passed=outcome['passed'],page=restored.page,workspace_configured=restored.workspace is not None,
                guided=restored.guided.get(),detail=restored.explanation_level.get(),settings_busy=restored.settings_worker.busy,
                reporting_period=restored.period(),month_confirmed=restored.month_confirmed.get(),
                folder_layout=restored.saved_settings.preferences.folder_layout)
            (Path(report_directory)/'restore-smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        restored._close()
    # CTk's Windows mainloop startup pumps events while setting the titlebar.
    # Finish initial mapping before attaching a self-closing test callback, or
    # that callback can destroy the root inside the titlebar initialization.
    restored.update()
    restored.after(100,check)
    restored.mainloop()
    return 0 if outcome['passed'] else 1

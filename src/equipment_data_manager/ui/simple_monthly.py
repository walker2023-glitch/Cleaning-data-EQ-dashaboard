"""Single-screen monthly review using the existing guarded services."""
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from equipment_data_manager.historical import discover_history, periods_between
from equipment_data_manager.historical_preview import preview_history
from equipment_data_manager.historical_processing import make_plan
from equipment_data_manager.monthly import _packet_identifier
from equipment_data_manager.monthly_update import preview_update, generate_update
from equipment_data_manager.processing.models import ProcessingError
from equipment_data_manager.storage.local import LocalFolderStorage


@dataclass(frozen=True)
class MonthlyCheck:
    inventory: object
    batch: object
    candidates: object | None
    update: object | None

    @property
    def ready(self):
        return (not self.inventory.stopped and not self.batch.stopped and self.candidates is not None
                and not self.candidates.stopped and all(i.action == 'skip' for i in self.candidates.items)
                and self.update is not None and bool(self.update.permitted))


def check_months(workspace, start, end, layout, destination, baseline=None, *, progress, cancelled):
    """Discover and preview without committing; bind a plan to the exact evidence."""
    inventory = discover_history(LocalFolderStorage(workspace.raw_folder), start, end, layout,
                                 progress=progress, cancelled=cancelled)
    batch = preview_history(LocalFolderStorage(workspace.raw_folder), inventory, workspace.candidate_folder,
                            progress=progress, cancelled=cancelled)
    keys = tuple((r.month, r.report_type) for r in batch.reports)
    candidates = None
    if keys and not inventory.stopped and not batch.stopped:
        candidates = make_plan(workspace, layout, inventory, batch, keys, progress=progress, cancelled=cancelled)
    update = None
    if not cancelled.is_set():
        update = preview_update(workspace, start, end, layout, destination, baseline=baseline,
                                progress=progress, cancelled=cancelled)
    return MonthlyCheck(inventory, batch, candidates, update)


class SimpleMonthlyPage(ctk.CTkFrame):
    def __init__(self, parent, history):
        super().__init__(parent, fg_color='white')
        self.history, self.app = history, history.app
        self.result = None
        self.output = None
        self.previous = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(self, text='Check your reports, review any required candidates, then create a local export.',
                     wraplength=780, justify='left').grid(row=0, column=0, sticky='w', padx=16, pady=10)
        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky='ew', padx=16)
        self.fields = []
        for column, (label, variable) in enumerate((('Start Month (YYYY-MM)', history.start), ('End Month (YYYY-MM)', history.end))):
            ctk.CTkLabel(form, text=label).grid(row=0, column=column, padx=8, sticky='w')
            entry = ctk.CTkEntry(form, textvariable=variable, width=170)
            entry.grid(row=1, column=column, padx=8, pady=5)
            self.fields.append(entry)
        actions = ctk.CTkFrame(self, fg_color='transparent')
        actions.grid(row=2, column=0, sticky='w', padx=16, pady=10)
        self.check_button = ctk.CTkButton(actions, text='Check Files', command=self.check)
        self.check_button.pack(side='left', padx=4)
        self.create_button = ctk.CTkButton(actions, text='Create Exports', command=self.create)
        self.create_button.pack(side='left', padx=4)
        self.open_button = ctk.CTkButton(actions, text='Open Output Folder', command=self.open_output)
        self.open_button.pack(side='left', padx=4)
        self.details = ctk.CTkTextbox(self, wrap='word')
        self.details.grid(row=3, column=0, sticky='nsew', padx=16, pady=4)
        self.review_button = ctk.CTkButton(self, text='Review candidates requiring attention', command=history.show_review)
        self.review_button.grid(row=4, column=0, sticky='w', padx=16, pady=6)
        self.review_button.grid_remove()
        advanced = ctk.CTkLabel(self, text='Advanced review and tools', text_color='#087F8C', cursor='hand2')
        advanced.grid(row=5, column=0, sticky='w', padx=16, pady=4)
        advanced.bind('<Button-1>', lambda _event: history.show_review())
        self.invalidate()

    def invalidate(self):
        self.result = None
        if hasattr(self, 'details'):
            self.history._text(self.details, 'Choose a range and select Check Files. You will choose an existing baseline or an initial build and a trusted local output location. No files are changed by checking.')
            self.review_button.grid_remove()
            self.busy(False)

    def busy(self, value):
        busy = value or self.app.worker.busy or self.app.settings_worker.busy
        for field in self.fields:
            field.configure(state='disabled' if busy else 'normal')
        self.check_button.configure(state='disabled' if busy else 'normal')
        self.create_button.configure(state='normal' if not busy and self.result and self.result.ready else 'disabled')
        self.open_button.configure(state='disabled' if busy else 'normal')
        self.review_button.configure(state='disabled' if busy else 'normal')

    def check(self):
        if self.app.worker.busy or self.app.settings_worker.busy: return
        self.invalidate()
        workspace = self.app.workspace
        if not workspace:
            self.history._text(self.details, 'Choose the raw and candidate folders in Settings first.')
            return
        start, end = self.history.start.get(), self.history.end.get()
        try: periods_between(start, end)
        except ProcessingError:
            self.history._text(self.details, 'Enter a valid inclusive range as YYYY-MM, up to 120 months.')
            return
        choice = messagebox.askyesnocancel('Choose historical baseline',
            'Use a previously completed snapshot as the baseline?\nChoose No only for an independent initial build.', parent=self.app)
        if choice is None: return
        baseline = None
        if choice:
            baseline = filedialog.askdirectory(parent=self.app, title='Choose a completed baseline folder named snapshot')
            if not baseline: return
        parent = filedialog.askdirectory(parent=self.app, title='Choose a trusted local output parent outside workspace and production folders')
        if not parent: return
        destination = Path(parent) / ('Monthly_Update_Test_' + _packet_identifier())
        layout = self.app.folder_layout
        self.app._start('simple_check', lambda progress, stop: check_months(
            workspace, start, end, layout, destination, baseline, progress=progress, cancelled=stop))

    def checked(self, result):
        if (result.batch.start, result.batch.end, result.batch.layout) != (
                self.history.start.get(), self.history.end.get(), self.app.folder_layout):
            self.failed()
            self.app.status.set('Selection changed during checking. Check Files again.')
            return
        self.result = result
        self.history.completed(result.inventory)
        self.history.preview_completed(result.batch)
        from equipment_data_manager.ui.messages import error_message, warning_message
        lines = []
        for r in result.batch.reports:
            kind = r.report_type.replace('_', ' ')
            category = ('Missing file' if r.status == 'missing' else
                        'Blocking error' if r.status not in ('previewed', 'warnings') else
                        'Correction requires explicit review' if r.candidate_status == 'needs_review' else
                        'Candidate requires processing' if r.candidate_status == 'success' else
                        'Existing candidate' if r.candidate_status == 'skipped' else 'Candidate needs review')
            lines.append(f'{r.month} {kind}: {category}' + (f' — {error_message(r.code)}' if r.code and category in ('Missing file', 'Blocking error') else ''))
            lines += [f'  Validation warning: {warning_message(w)}' for w in r.warnings]
        if result.candidates:
            for item in result.candidates.items:
                if item.action in ('blocked', 'correction'):
                    lines.append(f'{item.month} {item.report_type}: {item.action} ({item.code})')
        if result.update:
            lines.extend(['', result.update.summary()])
            if result.update.baseline and result.update.baseline_digest:
                self.previous = Path(result.update.baseline)
        lines.insert(0, 'Ready for export — review the plan below.' if result.ready else
                     'Not ready for export. Resolve the issues below, then Check Files again.')
        self.history._text(self.details, '\n'.join(lines))
        if result.candidates and any(i.action in ('create', 'correction') for i in result.candidates.items):
            self.review_button.grid()
        self.busy(False)
        self.app.status.set('File check completed. No candidates or snapshots were written.')

    def create(self):
        if not self.result or not self.result.ready or self.app.worker.busy: return
        plan = self.result.update
        mode = plan.permitted[0]
        if not messagebox.askyesno('Confirm local unapproved export',
            f'{mode}\n{plan.dataset.start} through {plan.dataset.end}\nDestination: {plan.destination}\n\n'
            'Confirm the displayed plan, compatibility gaps and trusted local storage? This creates an unapproved snapshot; no publication or refresh occurs.', parent=self.app): return
        changes = False
        if plan.changes_history:
            changes = messagebox.askyesno('Confirm historical changes',
                'Authorize the replacements and removals displayed in the plan for this new version? Previous snapshots remain unchanged.', parent=self.app)
            if not changes: return
        workspace = self.app.workspace
        self.result = None
        self.app._start('simple_create', lambda progress, stop: generate_update(workspace, plan, mode=mode,
            confirmation=plan.confirmation(mode), changes_confirmed=changes, local_confirmed=True,
            compatibility_acknowledged=True, progress=progress, cancelled=stop))

    def completed(self, path):
        self.output = Path(path)
        self.history._text(self.details, f'New local snapshot completed: {path}\nUnapproved and not published. Review the compatibility report and financial warnings before use.')
        self.app.status.set('New local unapproved snapshot completed.')
        self.busy(False)

    def failed(self):
        self.result = None
        self.history._text(self.details, 'The operation stopped or failed. No new completed output is claimed. Check the status, then Check Files again. Earlier snapshots remain unchanged.')
        self.busy(False)

    def open_output(self):
        if self.app.worker.busy or self.app.settings_worker.busy: return
        path = self.output or self.previous
        if not path:
            messagebox.showinfo('No completed snapshot', 'No completed snapshot is available in this session. Generate one or select and check a previous baseline.', parent=self.app)
            return
        from equipment_data_manager.historical_dataset import validate_dataset
        def verify(progress, stop):
            validate_dataset(path)
            return path
        self.app._start('simple_open', verify)

    def opened(self, path):
        try:
            from equipment_data_manager.ui.app import open_directory
            open_directory(path)
            self.app.status.set(('Newly generated snapshot: ' if path == self.output else 'Previously existing snapshot: ') + str(path))
        except OSError:
            self.app.status.set('Could not open the validated snapshot folder. Use the displayed local path.')
        self.busy(False)

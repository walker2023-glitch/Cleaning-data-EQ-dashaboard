"""Synthetic integration checks for the three-button orchestration."""
from threading import Event

import pytest

from equipment_data_manager.ui.simple_monthly import check_months
from equipment_data_manager.monthly_update import generate_update, UNCHANGED
from equipment_data_manager.processing.models import ProcessingError
from test_historical_processing import prepare, execute
from test_historical_dataset import selected
from equipment_data_manager.historical_dataset import validate_dataset
from test_monthly_update import source


def check(workspace, target, start='2026-01', end='2026-01', baseline=None):
    return check_months(workspace, start, end, 'sharepoint_year_month', target, baseline,
                        progress=lambda *_: None, cancelled=Event())


def test_new_candidates_need_confirmation_before_export(tmp_path):
    w, _, _ = prepare(tmp_path)
    result = check(w, tmp_path/'out')
    assert not result.ready
    assert {i.action for i in result.candidates.items} == {'create'}
    assert not w.candidate_folder.exists()
    with pytest.raises(ProcessingError, match='confirmation_required'):
        from equipment_data_manager.historical_processing import execute_plan
        execute_plan(w, 'sharepoint_year_month', result.candidates, 'not-confirmed')
    assert not w.candidate_folder.exists()
    execute(w, result.inventory, result.candidates)
    ready = check(w, tmp_path/'out')
    assert ready.ready and {i.action for i in ready.candidates.items} == {'skip'}
    p = ready.update
    snapshot = generate_update(w, p, mode=p.permitted[0], confirmation=p.confirmation(p.permitted[0]),
        local_confirmed=True, compatibility_acknowledged=True)
    assert validate_dataset(snapshot)['complete']
    retry = check(w, tmp_path/'retry', baseline=snapshot)
    assert not retry.ready and retry.update.recommendation == UNCHANGED


def test_missing_invalid_and_corrected_candidates_block(tmp_path):
    w=selected(tmp_path)
    path=source(w)
    original=path.read_bytes()
    path.unlink()
    missing=check(w,tmp_path/'missing')
    assert not missing.ready and any(r.status == 'missing' for r in missing.batch.reports)
    path.write_bytes(b'invalid file')
    invalid=check(w,tmp_path/'invalid')
    assert not invalid.ready and any(r.status in ('failed','unsupported') for r in invalid.batch.reports)
    path.write_bytes(original+b'\n')
    corrected=check(w,tmp_path/'corrected')
    assert not corrected.ready and any(i.action == 'correction' for i in corrected.candidates.items)


def test_existing_baseline_addition_is_bound_and_immutable(tmp_path):
    w=selected(tmp_path,(1,2))
    first=check(w,tmp_path/'first')
    p=first.update
    baseline=generate_update(w,p,mode=p.permitted[0],confirmation=p.confirmation(p.permitted[0]),
        local_confirmed=True,compatibility_acknowledged=True)
    before={f.name:f.read_bytes() for f in baseline.iterdir()}
    update=check(w,tmp_path/'second',end='2026-02',baseline=baseline)
    assert update.ready and update.update.added == ('2026-02',)
    p=update.update
    result=generate_update(w,p,mode=p.permitted[0],confirmation=p.confirmation(p.permitted[0]),
        local_confirmed=True,compatibility_acknowledged=True)
    assert validate_dataset(result)['end']=='2026-02'
    assert {f.name:f.read_bytes() for f in baseline.iterdir()} == before


def test_invalid_range_fails_without_writes(tmp_path):
    w,_,_=prepare(tmp_path)
    with pytest.raises(ProcessingError): check(w,tmp_path/'out',start='2026-02',end='2026-01')
    assert not (tmp_path/'out').exists()

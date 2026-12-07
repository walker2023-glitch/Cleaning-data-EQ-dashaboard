"""Invented durations and records only; departmental source files are not fixtures."""
import csv
from decimal import Decimal
from io import StringIO
from pathlib import Path

import pandas as pd
import pytest

from equipment_data_manager.processing._legacy.row_clean_common import parse_repair_hours,LABOR_RATE_PER_HOUR
from equipment_data_manager.processing.models import ProcessingRequest
from equipment_data_manager.processing.repair_financial import powerbi_coordinator,read_summary
from equipment_data_manager.historical_dataset import preview_dataset,generate_dataset,validate_dataset,NAMES
from equipment_data_manager.comparison_export import generate_comparison,validate_comparison
from test_repair_financial import raw_report,clean,records
from test_historical_dataset import selected
from test_historical_discovery import snapshot
from report_samples import csv_bytes


@pytest.mark.parametrize('text,expected',[
    ('.5','0.5'),('.65','0.65'),('.75','0.75'),('0.5','0.5'),('0.75','0.75'),
    ('.5 hr','0.5'),('.65 hrs','0.65'),(' .75 HOURS ','0.75'),
    (',75','0.75'),('0,75','0.75'),('75','75'),('75.00','75'),('1.25','1.25'),
    ('found','0.5'),('found in storage','0.5'),('','1'),('unrecognized','1'),
    ('1/2 hr','0.5'),('3/4 hours','0.75'),('1 5','1.5'),('0/0','1'),
])
def test_duration_decimal_recognition_preserves_existing_rules(text,expected):
    assert Decimal(str(parse_repair_hours(text,pd.Series({'Details':text}))))==Decimal(expected)
    assert LABOR_RATE_PER_HOUR==12.5


def invented(month=7,count=7,mixed=True):
    # Different totals/identity from the private July report; all fields invented.
    raw=raw_report(month,count,['$10.00']*count,str(10*count),'5.00',str(10*count-5))
    reader=csv.DictReader(StringIO(raw.decode("utf-8-sig")));headers=reader.fieldnames;rows=list(reader)
    values=['.5','.65','.75','0.5','0.75','.5 hr','found'] if mixed else ['.75']*count
    for index,row in enumerate(rows):
        row['Details']=values[index%len(values)]
        row['PersonnelId1']='Equipment Id: R000001'
        row['PersonnelId5']='Equip. Name: Synthetic Vacuum'
        row['CompletedDate1']=f'{month}/20/2026'
    return csv_bytes(headers,[[r[k] for k in headers] for r in rows])


@pytest.mark.parametrize('mixed',[True,False])
def test_csv_inference_paths_produce_correct_hours_and_retained_raw_details(mixed):
    rows=records(clean(invented(mixed=mixed),7))
    expected=['0.5','0.65','0.75','0.5','0.75','0.5','0.5'] if mixed else ['0.75']*7
    for row,hours in zip(rows,expected):
        assert Decimal(row['RepairPersonHours'])==Decimal(hours)
        assert Decimal(row['EstimatedLaborCost'])==Decimal(str(round(float(hours)*12.5,2)))
        assert row['LegacyLaborCost']==row['EstimatedLaborCost']
        assert Decimal(row['ReportedTotalCost'])==10
    if mixed:assert rows[2]['Details']=='.75' and Decimal(rows[2]['EstimatedLaborCost'])==Decimal('9.38')
    summary=read_summary(clean(invented(mixed=mixed),7).supplemental_outputs[0][1])
    assert summary['ReportedRepairCount']==7 and summary['ReportedTotalCost']==70
    assert summary['ReportedLaborCost']==5 and summary['ReportedPartsCost']==65


def test_full_55_record_synthetic_report_preserves_count_and_source_financial_summary():
    raw=invented(count=55);result=clean(raw,7);out=records(result)
    assert len(out)==55 and len({r['RecordId'] for r in out})==55
    summary=read_summary(result.supplemental_outputs[0][1])
    assert summary['SourceRecordCount']==summary['RetainedRepairCount']==summary['ReportedRepairCount']==55
    assert summary['ReportedTotalCost']==550 and summary['ReportedLaborCost']==5 and summary['ReportedPartsCost']==545
    assert summary['ReconciliationStatus']=='arithmetic_match'
    assert all(Decimal(r['RepairPersonHours'])<1 for r in out)


def test_real_candidate_canonical_and_all_comparison_versions_preserve_corrected_values(tmp_path):
    w=selected(tmp_path);engine=powerbi_coordinator(w.candidate_folder)
    raw=invented(month=1)
    request=ProcessingRequest('repairs','2026-01',raw_bytes=raw,source_name='synthetic-hours.csv')
    from dataclasses import replace
    proposal=engine.preview(request);assert proposal.replacement_token
    prior=snapshot(w.candidate_folder/'powerbi_candidates/versions')
    saved=engine.process(replace(request,replacement_token=proposal.replacement_token));assert saved.status=='success'
    assert all((w.candidate_folder/'powerbi_candidates/versions'/p).read_bytes()==b for p,b in prior.items())
    before=snapshot(w.candidate_folder);p=preview_dataset(w,'2026-01','2026-01')
    assert p.ready
    outputs=[generate_dataset(w,p,tmp_path/f'canonical-{i}',confirmation=p.fingerprint,
        local_confirmed=True,compatibility_acknowledged=True) for i in (1,2)]
    canonical=outputs[0];assert validate_dataset(canonical)['complete']
    for name in NAMES.values():assert (canonical/name).read_bytes()==(outputs[1]/name).read_bytes()
    rows=list(csv.DictReader(StringIO((canonical/NAMES['repairs']).read_text())))
    assert Decimal(rows[2]['RepairPersonHours'])==Decimal('.75') and Decimal(rows[2]['EstimatedLaborCost'])==Decimal('9.38')
    for version in ('v1','v2','v3'):
        comparison=generate_comparison(w,canonical,tmp_path/version,confirmed=True,export_schema='comparison-preview-'+version)
        assert validate_comparison(comparison)['export_schema']=='comparison-preview-'+version
        projected=list(csv.DictReader(StringIO((comparison/NAMES['repairs']).read_text())))
        assert [r['RepairPersonHours'] for r in projected]==[r['RepairPersonHours'] for r in rows]
        assert [r['EstimatedLaborCost'] for r in projected]==[r['EstimatedLaborCost'] for r in rows]
        assert len(projected)==len(rows)==7
    assert snapshot(w.candidate_folder)==before


def test_repository_power_query_helpers_pin_dot_decimal_culture():
    root=Path(__file__).resolve().parents[1]
    for name in ['fnReadHistoricalSnapshot.pq','fnReadComparisonPreview.pq','fnReadComparisonPreviewV2.pq','fnReadComparisonPreviewV3.pq']:
        source=(root/'powerquery'/name).read_text()
        assert 'Number.FromText(Value, "en-US")' in source
        assert 'RepairPersonHours' in source
    # Static contract evidence only; Microsoft Power Query is not executed here.

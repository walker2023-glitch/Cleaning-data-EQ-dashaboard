"""Current-policy characterization, not approval of the proposed replacement policy."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from equipment_data_manager.comparison_classification import MAINTENANCE_POLICY,maintenance_type,classify_records
from equipment_data_manager.historical_dataset import columns,NAMES

ROOT=Path(__file__).resolve().parents[1]
REVIEW=json.loads((ROOT/'docs/examples/maintenance_policy_review_cases.json').read_text())
CASES=REVIEW['cases']
LABELS={'Preventive Maintenance','Needed Repair','Unclassified','Needs Review'}


@pytest.mark.parametrize('case',CASES,ids=lambda c:c['id'])
def test_current_policy_remains_explicit_while_proposals_await_approval(case):
    label,evidence=maintenance_type(case['tag'],case['original'],case['cleaned'])
    assert label==case['current_label']
    detail=json.loads(evidence)
    assert (detail['tag'],detail['original'],detail['cleaned'])==(case['tag'],case['original'],case['cleaned'])
    assert label in LABELS


@pytest.mark.parametrize('case',CASES,ids=lambda c:c['id'])
def test_classification_preserves_occurrences_financial_values_and_original_evidence(case):
    row=dict(EquipmentId='E00045',EquipmentName='Synthetic Vacuum',ReportMonth='2026-01',
        RecordId='synthetic-original',SourceFileSHA256='a'*64,SourceRecordNumber='1',
        Description=case['cleaned'],RawDescription=case['original'],SourceMaintenanceTag=case['tag'],
        RepairPersonHours='0.75',ReportedTotalCost='10.00',EstimatedLaborCost='9.38',
        LegacyPartsCost='10.00',LegacyLaborCost='9.38',LegacyEstimatedTotalCost='19.38',
        EstimatedPrice='',Location='Synthetic Room')
    original=dict(repairs=[],service_orders=[dict(row),dict(row)],
        tma_work_orders=[dict(WorkOrderId='00042',Request='PM not completed')],
        repair_financial_summary=[dict(ReportedTotalCost='10.00',ReportedLaborCost='1.00')])
    before=deepcopy(original)
    tables,evidence,audit,diagnostics,counts,links=classify_records(original,NAMES)
    assert original==before
    assert len(tables['service_orders'])==len(audit)==len(links)==2
    for result in tables['service_orders']:
        assert all(result[k]==v for k,v in row.items())
        assert result['MaintenanceType']==case['current_label']
    assert tables['tma_work_orders']==before['tma_work_orders']
    assert tables['repair_financial_summary']==before['repair_financial_summary']
    assert [a['CanonicalRecordNumber'] for a in audit]==[1,2]
    assert all(a['OriginalDescription']==case['original'] and a['CleanedDescription']==case['cleaned']
        and a['SourceMaintenanceTag']==case['tag'] for a in audit)


def test_review_fixture_cannot_silently_authorize_or_replace_policy():
    assert REVIEW['implementation_approved'] is False
    assert REVIEW['policy_under_test']==MAINTENANCE_POLICY=='source-evidence-conservative-v1'
    assert len({c['id'] for c in CASES})==len(CASES)
    assert any(c['current_label']!=c['proposed_label'] for c in CASES)
    for c in CASES:
        assert c['proposed_label'] in LABELS and c['reason']
        assert c['policy_change_requires_approval']==(c['current_label']!=c['proposed_label'])


def test_proposed_schema_preserves_every_current_header_and_marks_itself_unimplemented():
    proposed=json.loads((ROOT/'docs/examples/historical_maintenance_v2_schema.proposed.json').read_text())
    assert proposed['status']=='PROPOSED_NOT_IMPLEMENTED_REQUIRES_OWNER_APPROVAL'
    assert proposed['source_contract']=='historical-powerbi-v1'
    for kind,filename in NAMES.items():
        fields=proposed['datasets'][kind]['columns'];names=[f['name'] for f in fields]
        assert proposed['datasets'][kind]['file']==filename
        assert names[:len(columns(kind))]==list(columns(kind))
        assert names[len(columns(kind)):]==(['MaintenanceType','MaintenanceDecisionStatus','MaintenancePolicyVersion']
            if kind in ('repairs','service_orders') else [])
    assert proposed['production_ready'] is False and proposed['financial_schema_version']=='2'


def test_neither_report_name_nor_report_type_turns_missing_evidence_into_repair():
    tables=dict(repairs=[],service_orders=[],tma_work_orders=[],repair_financial_summary=[])
    for kind in ('repairs','service_orders'):
        for ordinal,description in enumerate(('', 'Generic equipment note'),1):
            row=dict(EquipmentId='E00045',EquipmentName='Synthetic Vacuum',ReportMonth='2026-01',
                ReportType=kind,SourceFileName='Synthetic Repair Report.csv',
                RecordId=f'{kind}-{ordinal}',SourceRecordNumber=str(ordinal),Description=description)
            if kind=='service_orders':row.update(RawDescription=description,SourceMaintenanceTag='')
            tables[kind].append(row)
    before=deepcopy(tables)
    result,*_=classify_records(tables,NAMES)
    assert tables==before
    assert all(row['MaintenanceType']=='Unclassified' for kind in ('repairs','service_orders') for row in result[kind])
    assert len(result['repairs'])==len(result['service_orders'])==2

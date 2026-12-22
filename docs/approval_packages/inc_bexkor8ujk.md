# Approval package: inc\_bexkor8ujk

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_salfen\_263p
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `a76807bcb5bc11509ba8f10ec0c5d9d86f9b568772c4e4fb240957f245b36a98`

## Diagnosis

- Root cause: The removal of the dataEditor role on dataset ds\_umbdre\_sa7v caused the access denied failure in pipeline pl\_salfen\_263p (C-004)
- Is incident: yes
- Severity: sev2
- Failure class: auth\_permissions\_connectivity
- Verifier verdict: upheld
- Confidence caps applied: none

Causal chain:

1. IAM policy on resource datasets/ds\_umbdre\_sa7v was updated to remove role roles/bigquery.dataEditor for member sa:sa-nyxex\_qfht at ts 2026-04-19T04:20:00Z
2. Pipeline pl\_salfen\_263p failed with error 403 access denied at start\_ts 2026-04-19T06:08:00Z
3. Removal of the write permission on dataset ds\_umbdre\_sa7v caused pipeline pl\_salfen\_263p to encounter a 403 access denied error when attempting to write output

## Claims

### C-001 (observation, validator: valid)

Pipeline pl\_salfen\_263p failed with error 403 access denied at start\_ts 2026-04-19T06:08:00Z

Evidence: E-0001

Quotes were not recorded in this saved result.

### C-002 (observation, validator: valid)

IAM policy on resource datasets/ds\_umbdre\_sa7v was updated to remove role roles/bigquery.dataEditor for member sa:sa-nyxex\_qfht at ts 2026-04-19T04:20:00Z

Evidence: E-0004

Quotes were not recorded in this saved result.

### C-003 (causal_link, validator: valid)

Removal of the write permission on dataset ds\_umbdre\_sa7v caused pipeline pl\_salfen\_263p to encounter a 403 access denied error when attempting to write output

Evidence: E-0001, E-0004

Quotes were not recorded in this saved result.

### C-004 (root_cause, validator: valid)

The removal of the dataEditor role on dataset ds\_umbdre\_sa7v caused the access denied failure in pipeline pl\_salfen\_263p

Evidence: E-0001, E-0004

Quotes were not recorded in this saved result.

## Missing evidence

- Mapping of pipeline pl\_salfen\_263p to service account sa-nyxex\_qfht
- Error clustering across platform during incident window

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001

```text
{"bytes": 44429950, "duration_s": 610, "pipeline": "pl_salfen_263p", "rows": 376519, "run_id": "r009", "start_ts": "2026-04-10T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 631, "pipeline": "pl_salfen_263p", "rows": 375327, "run_id": "r008", "start_ts": "2026-04-11T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 592, "pipeline": "pl_salfen_263p", "rows": 374804, "run_id": "r007", "start_ts": "2026-04-12T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 621, "pipeline": "pl_salfen_263p", "rows": 375292, "run_id": "r006", "start_ts": "2026-04-13T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 605, "pipeline": "pl_salfen_263p", "rows": 374357, "run_id": "r005", "start_ts": "2026-04-14T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 628, "pipeline": "pl_salfen_263p", "rows": 377526, "run_id": "r004", "start_ts": "2026-04-15T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 596, "pipeline": "pl_salfen_263p", "rows": 376107, "run_id": "r003", "start_ts": "2026-04-16T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 593, "pipeline": "pl_salfen_263p", "rows": 378014, "run_id": "r002", "start_ts": "2026-04-17T05:20:00Z", "status": "success"}
{"bytes": 44429950, "duration_s": 600, "pipeline": "pl_salfen_263p", "rows": 378797, "run_id": "r001", "start_ts": "2026-04-18T05:20:00Z", "status": "success"}
{"bytes": 0, "duration_s": 41, "error": "403 access denied", "pipeline": "pl_salfen_263p", "rows": 0, "run_id": "r000", "start_ts": "2026-04-19T06:08:00Z", "status": "FAILED"}
summary: {"failed": 1, "first_failed_start_ts": "2026-04-19T06:08:00Z", "last_success_start_ts": "2026-04-18T05:20:00Z", "median_duration_s": 602.5, "runs": 10}
```

### E-0004

```text
{"delta": [], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"}
{"delta": [{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds_unrelated", "ts": "2026-04-19T01:20:00Z"}
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_174c02»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
summary: {"binding_additions": 1, "binding_removals": 1, "iam_events": 3, "mention_entity": 0}
```

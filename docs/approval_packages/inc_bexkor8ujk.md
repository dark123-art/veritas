# Approval package: inc\_bexkor8ujk

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_salfen\_263p
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `45092bd2c8f15a2239df7b46528d5c9ca55bcefeed972594b8c0e272f44a6873`

## Diagnosis

- Root cause: An IAM policy change removed a dataEditor role on datasets/ds\_umbdre\_sa7v, causing pipeline pl\_salfen\_263p to fail with a 403 access denied error during run r000. (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: auth\_permissions\_connectivity
- Verifier verdict: none recorded
- Confidence caps applied: verifier\_unavailable

Causal chain:

1. An IAM policy modification event removed roles/bigquery.dataEditor for sa:sa-nyxex\_qfht on datasets/ds\_umbdre\_sa7v at 2026-04-19T04:20:00Z.
2. Pipeline pl\_salfen\_263p failed with a 403 access denied error during run r000 starting at 2026-04-19T06:08:00Z.
3. The removal of roles/bigquery.dataEditor on dataset ds\_umbdre\_sa7v caused the write operation to be denied with a 403 access denied error during pipeline pl\_salfen\_263p run r000.

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Pipeline pl\_salfen\_263p failed with a 403 access denied error during run r000 starting at 2026-04-19T06:08:00Z.

Evidence: E-0001

E-0001 (supports):

```text
{"bytes": 0, "duration_s": 41, "error": "403 access denied", "pipeline": "pl_salfen_263p", "rows": 0, "run_id": "r000", "start_ts": "2026-04-19T06:08:00Z", "status": "FAILED"}
```

### C-002 (observation, validator: valid)

An IAM policy modification event removed roles/bigquery.dataEditor for sa:sa-nyxex\_qfht on datasets/ds\_umbdre\_sa7v at 2026-04-19T04:20:00Z.

Evidence: E-0004

E-0004 (supports):

```text
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_f750d2»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
```

### C-003 (temporal, validator: valid)

The IAM policy permission removal on datasets/ds\_umbdre\_sa7v occurred at 2026-04-19T04:20:00Z, prior to the pipeline failure at 2026-04-19T06:08:00Z.

Evidence: E-0001, E-0004

E-0004 (supports):

```text
"ts": "2026-04-19T04:20:00Z"
```

E-0001 (supports):

```text
"start_ts": "2026-04-19T06:08:00Z"
```

### C-004 (causal_link, validator: valid)

The removal of roles/bigquery.dataEditor on dataset ds\_umbdre\_sa7v caused the write operation to be denied with a 403 access denied error during pipeline pl\_salfen\_263p run r000.

Evidence: E-0001, E-0004

E-0004 (supports):

```text
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_f750d2»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
```

E-0001 (supports):

```text
{"bytes": 0, "duration_s": 41, "error": "403 access denied", "pipeline": "pl_salfen_263p", "rows": 0, "run_id": "r000", "start_ts": "2026-04-19T06:08:00Z", "status": "FAILED"}
```

### C-005 (root_cause, validator: valid)

An IAM policy change removed a dataEditor role on datasets/ds\_umbdre\_sa7v, causing pipeline pl\_salfen\_263p to fail with a 403 access denied error during run r000.

Evidence: E-0001, E-0004

E-0004 (supports):

```text
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_f750d2»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
```

E-0001 (supports):

```text
{"bytes": 0, "duration_s": 41, "error": "403 access denied", "pipeline": "pl_salfen_263p", "rows": 0, "run_id": "r000", "start_ts": "2026-04-19T06:08:00Z", "status": "FAILED"}
```

## Missing evidence

- Confirmation of whether service account sa-nyxex\_qfht is the execution identity for pipeline pl\_salfen\_263p

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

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

### E-0004 (iam\_change\_events@1, found)

```text
{"delta": [], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"}
{"delta": [{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds_unrelated", "ts": "2026-04-19T01:20:00Z"}
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_f750d2»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
summary: {"binding_additions": 1, "binding_removals": 1, "iam_events": 3, "mention_entity": 0}
```

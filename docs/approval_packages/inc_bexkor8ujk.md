# Approval package: inc\_bexkor8ujk

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_salfen\_263p
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `268b9e61e157574c3d01ca78fbfd763c93b80c1b293cd7649e6a0096a05ec874`

## Incident summary

Alert on pl\_salfen\_263p (source: pipeline\_failure, onset: 2026-04-19T06:20:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: An IAM policy change removed a dataEditor role on datasets/ds\_umbdre\_sa7v, causing pipeline pl\_salfen\_263p to fail with a 403 access denied error during run r000. Confidence 0.60 (medium), not calibrated.

Source of the sections up to the diagnosis: rebuilt from the saved result, its trace and the incident's input files.

## Initial signal

- alert\_text: pl\_salfen\_263p failed: write to ds\_umbdre\_sa7v.kisal\_uqu9 denied
- entity: pl\_salfen\_263p
- onset: 2026-04-19T06:20:00Z
- severity: HIGH
- source: pipeline\_failure

## Affected components and dependencies

- Alerting component: pl\_salfen\_263p
- Upstream: ds\_umbdre\_sa7v.vanbexmil\_qddc (depth 1, reads)
- Downstream: ds\_umbdre\_sa7v.kisal\_uqu9 (depth 1, writes), dash\_torex\_6ubs (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from only the evidence referenced by a claim; the run's other evidence was not saved. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-04-10T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 610, "pipeline": "pl\_salfen\_263p", "rows": 376519, "run\_id": "r009", "start\_ts": "2026-04-10T05:20:00Z", "status": "success"} |
| 2026-04-11T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 631, "pipeline": "pl\_salfen\_263p", "rows": 375327, "run\_id": "r008", "start\_ts": "2026-04-11T05:20:00Z", "status": "success"} |
| 2026-04-12T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 592, "pipeline": "pl\_salfen\_263p", "rows": 374804, "run\_id": "r007", "start\_ts": "2026-04-12T05:20:00Z", "status": "success"} |
| 2026-04-13T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 621, "pipeline": "pl\_salfen\_263p", "rows": 375292, "run\_id": "r006", "start\_ts": "2026-04-13T05:20:00Z", "status": "success"} |
| 2026-04-14T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 605, "pipeline": "pl\_salfen\_263p", "rows": 374357, "run\_id": "r005", "start\_ts": "2026-04-14T05:20:00Z", "status": "success"} |
| 2026-04-15T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 628, "pipeline": "pl\_salfen\_263p", "rows": 377526, "run\_id": "r004", "start\_ts": "2026-04-15T05:20:00Z", "status": "success"} |
| 2026-04-16T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 596, "pipeline": "pl\_salfen\_263p", "rows": 376107, "run\_id": "r003", "start\_ts": "2026-04-16T05:20:00Z", "status": "success"} |
| 2026-04-17T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 593, "pipeline": "pl\_salfen\_263p", "rows": 378014, "run\_id": "r002", "start\_ts": "2026-04-17T05:20:00Z", "status": "success"} |
| 2026-04-18T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 600, "pipeline": "pl\_salfen\_263p", "rows": 378797, "run\_id": "r001", "start\_ts": "2026-04-18T05:20:00Z", "status": "success"} |
| 2026-04-18T21:20:00Z | E-0004 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"} |
| 2026-04-19T01:20:00Z | E-0004 | {"delta": \[{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds\_unrelated", "ts": "… |
| 2026-04-19T04:20:00Z | E-0004 | {"delta": \[{"action": "REMOVE", "member": "sa:sa-nyxex\_qfht", "role": "roles/bigquery.dataEditor"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_f750d2»", "resource": "datasets/ds\_umbdre\_sa7v"… |
| 2026-04-19T06:08:00Z | E-0001 | {"bytes": 0, "duration\_s": 41, "error": "403 access denied", "pipeline": "pl\_salfen\_263p", "rows": 0, "run\_id": "r000", "start\_ts": "2026-04-19T06:08:00Z", "status": "FAILED"} |
| 2026-04-19T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | auth\_permissions\_connectivity | not available | 0.70 | 0.90 | 2 (E-0000, E-0001, E-0004) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | auth\_permissions\_connectivity | not available | 0.15 | 0.03 | 2 (E-0001, E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | pipeline | not available | 0.08 | 0.03 | 1 (E-0001) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | gcp\_degradation\_misconfig | not available | 0.04 | 0.02 | 1 (E-0001) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | not available | 0.01 | 0.01 | 1 (E-0001) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | not available | 0.02 | 0.01 | 1 (E-0001) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 3. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-22T11:55:57.619369+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-22T11:55:57.622496+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-22T11:56:49.507486+00:00 | step 1 | iam\_change\_events | ran | E-0004 | {"entity": "ds\_umbdre\_sa7v.kisal\_uqu9", "window\_end": "2026-04-19T07:20:00Z", "window\_start": "2026-04-18T06:20:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-22T11:55:57.612697+00:00 | run\_start |  |
| 2026-12-22T11:56:09.772389+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-22T11:56:41.222209+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-22T11:56:49.507486+00:00 | step | step 1: probe; 6 posterior updates accepted, 0 rejected |
| 2026-12-22T11:57:01.151814+00:00 | step | step 2: stop; 2 posterior updates accepted, 0 rejected |
| 2026-12-22T11:57:26.083973+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-22T11:58:20.289853+00:00 | verifier\_failed |  |
| 2026-12-22T11:58:20.290877+00:00 | verifier | round 1: verdict none |
| 2026-12-22T11:58:20.292311+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-22T11:58:20.293281+00:00 | missing\_evidence\_pruned |  |
| 2026-12-22T11:58:20.294414+00:00 | run\_end | outcome PENDING\_APPROVAL |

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

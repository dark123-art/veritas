# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_bexkor8ujk, revision 1
- Package hash (sha256): `be3866d8643aa54ebc70a0e7e2aa83b39d5aceb965a6f0f38bd619f56dfe45f8`

The package follows as it was written, before any decision.

---

# Approval package: inc\_bexkor8ujk

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_salfen\_263p
- Run: inc\_bexkor8ujk-20261225T102850598Z-4c7b13
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `be3866d8643aa54ebc70a0e7e2aa83b39d5aceb965a6f0f38bd619f56dfe45f8`

## Incident summary

Alert on pl\_salfen\_263p (source: pipeline\_failure, onset: 2026-04-19T06:20:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: An IAM policy update explicitly revoked the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, causing subsequent write operations by pipeline pl\_salfen\_263p to fail with access denied errors Confidence 0.60 (medium), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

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

Timestamped records from all evidence collected by the run. Order in time does not show cause.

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
| 2026-04-18T10:20:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_d15b9b»", "resource": "ds\_umbdre\_sa7v.scratch", "ts": "2026-04-18T10:20:00Z"} |
| 2026-04-18T21:20:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"} |
| 2026-04-19T01:20:00Z | E-0005 | {"delta": \[{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds\_unrelated", "ts": "… |
| 2026-04-19T04:20:00Z | E-0005 | {"delta": \[{"action": "REMOVE", "member": "sa:sa-nyxex\_qfht", "role": "roles/bigquery.dataEditor"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_d15b9b»", "resource": "datasets/ds\_umbdre\_sa7v"… |
| 2026-04-19T06:08:00Z | E-0001 | {"bytes": 0, "duration\_s": 41, "error": "403 access denied", "pipeline": "pl\_salfen\_263p", "rows": 0, "run\_id": "r000", "start\_ts": "2026-04-19T06:08:00Z", "status": "FAILED"} |
| 2026-04-19T06:09:00Z | E-0004 | {"baseline\_count": 0, "count": 25, "example": "403 Access Denied: Dataset ds\_umbdre\_sa7v: Permission bigquery.tables.updateData denied for sa-nyxex\_qfht (attempt 0)", "first\_seen": "2026-04-19T06:09:0… |
| 2026-04-19T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | auth\_permissions\_connectivity | Service account sa-nyxex\_qfht lost dataset-level IAM write permissions due to an explicit revocation. | 0.80 | 0.98 | 1 (E-0004, E-0005) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | Pipeline execution code or orchestration configuration changed to use an incorrect target dataset path. | 0.08 | 0.01 | 1 (E-0005) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | api\_rate\_limit\_dependency | Google Cloud BigQuery IAM API experienced internal propagation delays or transient authorization outages. | 0.04 | 0.01 | 1 (E-0004) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | An undetermined failure condition occurred outside the scope of known permission or configuration categories. | 0.05 | 0.00 | 1 (E-0005) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown (benign) | The pipeline failure is a transient glitch that successfully recovered on a subsequent automatic retry. | 0.03 | 0.00 | 1 (E-0001) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-25T10:28:50.618453+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-25T10:28:50.622506+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-25T10:28:50.638313+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-25T10:28:50.649501+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_salfen\_263p"} |
| 2026-12-25T10:28:50.653465+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_salfen\_263p"} |
| 2026-12-25T10:28:50.658694+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "ds\_umbdre\_sa7v.vanbexmil\_qddc"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-25T10:28:50.612221+00:00 | run\_start |  |
| 2026-12-25T10:28:53.323007+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-25T10:29:05.518954+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-25T10:29:07.479334+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-25T10:29:13.687148+00:00 | diagnosis | round 1: 4 claims |
| 2026-12-25T10:29:17.279593+00:00 | verifier | round 1: verdict upheld |
| 2026-12-25T10:29:17.281958+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-25T10:29:19.782254+00:00 | remediation |  |
| 2026-12-25T10:29:19.783594+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Diagnosis

- Root cause: An IAM policy update explicitly revoked the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, causing subsequent write operations by pipeline pl\_salfen\_263p to fail with access denied errors (C-004)
- Is incident: yes
- Severity: sev2
- Failure class: auth\_permissions\_connectivity
- Verifier verdict: upheld
- What limits the confidence: an event that is said to have happened during a run is dated outside it

Causal chain:

1. An IAM policy update removed the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v
2. Pipeline pl\_salfen\_263p failed with an access denied error
3. The removal of the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v caused write operations to fail with access denied errors during pipeline pl\_salfen\_263p execution

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Restore the roles/bigquery.dataEditor role to service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v to resolve access denied errors during pipeline pl\_salfen\_263p execution.

- Strategy: rollback
- Addresses: C-004
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Step 1 (immediate): Restore the roles/bigquery.dataEditor role for service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v via IAM policy update

- Component: ds\_umbdre\_sa7v (infrastructure)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: The IAM policy update explicitly revoked the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, causing write operations to fail.
- Based on: C-001, C-002, C-003, C-004, E-0001, E-0004, E-0005
- Rollback: Remove IAM binding: member: sa:sa-nyxex\_qfht, role: roles/bigquery.dataEditor on dataset ds\_umbdre\_sa7v
- Validation: Check the dataset IAM policy to confirm roles/bigquery.dataEditor is present for sa-nyxex\_qfht and check logs to confirm the error no longer appears

Proposed change (not applied):

```text
Add IAM binding: member: sa:sa-nyxex_qfht, role: roles/bigquery.dataEditor on dataset ds_umbdre_sa7v
```

### Risks

- Restoring permissions may re-grant unintended write access if security requirements have changed.

### Confirm first

- Confirm that service account sa-nyxex\_qfht requires dataEditor access on dataset ds\_umbdre\_sa7v.

### Alternatives considered

- Creating a new service account: requires updating all pipeline configurations instead of reverting the accidental removal.

### Information the evidence lacks

None listed.

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| ds\_umbdre\_sa7v | would be changed by step 1 |
| pl\_salfen\_263p | raised the alert |
| ds\_umbdre\_sa7v.kisal\_uqu9 | downstream of the alerting component; may see the effect |
| dash\_torex\_6ubs | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

An IAM policy update removed the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v

Evidence: E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"method": "SetIamPolicy"…"principal": "user:«EMAIL_d15b9b»"…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_salfen\_263p failed with an access denied error

Evidence: E-0001

E-0001 (supports):

```text
"error": "403 access denied"…"pipeline": "pl_salfen_263p"…"run_id": "r000"…"start_ts": "2026-04-19T06:08:00Z"…"status": "FAILED"
```

### C-003 (causal_link, validator: weak)

The removal of the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v caused write operations to fail with access denied errors during pipeline pl\_salfen\_263p execution

Evidence: E-0004, E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

E-0004 (supports):

```text
"example": "403 Access Denied: Dataset ds_umbdre_sa7v: Permission bigquery.tables.updateData denied for sa-nyxex_qfht (attempt 0)"…"first_seen": "2026-04-19T06:09:00Z"…"resources": ["pl_salfen_263p"]
```

### C-004 (root_cause, validator: valid)

An IAM policy update explicitly revoked the roles/bigquery.dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, causing subsequent write operations by pipeline pl\_salfen\_263p to fail with access denied errors

Evidence: E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

## Missing evidence

- The timing does not fit: it says that this happened during a run, but the cited record is dated 2026-04-19 04:20:00 UTC and the run lasted from 2026-04-19 06:08:00 UTC to 2026-04-19 06:08:41 UTC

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

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-04-18T06:20:00Z..2026-04-19T07:20:00Z severity>=WARNING
{"baseline_count": 0, "count": 25, "example": "403 Access Denied: Dataset ds_umbdre_sa7v: Permission bigquery.tables.updateData denied for sa-nyxex_qfht (attempt 0)", "first_seen": "2026-04-19T06:09:00Z", "last_seen": "2026-04-19T06:12:36Z", "new_vs_baseline": true, "resources": ["pl_salfen_263p"], "severity": "ERROR", "template": "<N> Access Denied: Dataset ds_umbdre_sa7v: Permission bigquery.tables.updateData denied for sa-nyxex_qfht (attempt <N>)"}
```

### E-0005 (change\_timeline@1, found)

```text
{"delta": [], "method": "jobservice.insert", "principal": "user:«EMAIL_d15b9b»", "resource": "ds_umbdre_sa7v.scratch", "ts": "2026-04-18T10:20:00Z"}
{"delta": [], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"}
{"delta": [{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds_unrelated", "ts": "2026-04-19T01:20:00Z"}
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_d15b9b»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
```

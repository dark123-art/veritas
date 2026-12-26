# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_bexkor8ujk, revision 1
- Package hash (sha256): `d6fd16a01127f55242fb23ece109d9a05ecf3b280834d126d87c19edc8a3c193`

The package follows as it was written, before any decision.

---

# Approval package: inc\_bexkor8ujk

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_salfen\_263p
- Run: inc\_bexkor8ujk-20261226T172055441Z-0f4d05
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `d6fd16a01127f55242fb23ece109d9a05ecf3b280834d126d87c19edc8a3c193`

## Incident summary

Alert on pl\_salfen\_263p (source: pipeline\_failure, onset: 2026-04-19T06:20:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: An IAM policy change removed the dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, which caused pipeline pl\_salfen\_263p to fail with a 403 access denied error during its write operation. Confidence 0.60 (medium), not calibrated.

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
| 2026-04-18T00:20:00Z | E-0006 | {"author": "Dev «EMAIL\_c140fc»", "files": \[{"path": "docs/README.md", "status": "modified"}\], "message": "Update README for onboarding", "sha": "9ce744b9d625", "ts": "2026-04-18T00:20:00Z"} |
| 2026-04-18T05:20:00Z | E-0001 | {"bytes": 44429950, "duration\_s": 600, "pipeline": "pl\_salfen\_263p", "rows": 378797, "run\_id": "r001", "start\_ts": "2026-04-18T05:20:00Z", "status": "success"} |
| 2026-04-18T10:20:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_c140fc»", "resource": "ds\_umbdre\_sa7v.scratch", "ts": "2026-04-18T10:20:00Z"} |
| 2026-04-18T21:20:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"} |
| 2026-04-19T01:20:00Z | E-0005 | {"delta": \[{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds\_unrelated", "ts": "… |
| 2026-04-19T04:20:00Z | E-0005 | {"delta": \[{"action": "REMOVE", "member": "sa:sa-nyxex\_qfht", "role": "roles/bigquery.dataEditor"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_c140fc»", "resource": "datasets/ds\_umbdre\_sa7v"… |
| 2026-04-19T06:08:00Z | E-0001 | {"bytes": 0, "duration\_s": 41, "error": "403 access denied", "pipeline": "pl\_salfen\_263p", "rows": 0, "run\_id": "r000", "start\_ts": "2026-04-19T06:08:00Z", "status": "FAILED"} |
| 2026-04-19T06:09:00Z | E-0004 | {"baseline\_count": 0, "count": 25, "example": "403 Access Denied: Dataset ds\_umbdre\_sa7v: Permission bigquery.tables.updateData denied for sa-nyxex\_qfht (attempt 0)", "first\_seen": "2026-04-19T06:09:0… |
| 2026-04-19T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | auth\_permissions\_connectivity | The service account executing pl\_salfen\_263p lost its dataEditor role on dataset ds\_umbdre\_sa7v due to an IAM policy change. | 0.80 | 0.99 | 1 (E-0004, E-0005) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | The pipeline code or configuration for pl\_salfen\_263p was updated to use a different, unauthorized service account or target location. | 0.10 | 0.01 | 1 (E-0005) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | The pipeline failure was caused by an undetermined combination of platform IAM synchronization delays and environment misconfiguration. | 0.05 | 0.00 | 1 (E-0005) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | An upstream data quality or availability failure in ds\_umbdre\_sa7v.vanbexmil\_qddc caused the downstream pipeline to fail secure or abort before writing. | 0.04 | 0.00 | 1 (E-0009) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown (benign) | The pipeline failure signal is a transient monitoring glitch or false positive due to a temporary control plane timeout. | 0.01 | 0.00 | 1 (E-0004) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 7. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:20:55.467087+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:20:55.469505+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:20:55.479920+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:20:55.486063+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_salfen\_263p"} |
| 2026-12-26T17:20:55.488325+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_salfen\_263p"} |
| 2026-12-26T17:20:55.490792+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "ds\_umbdre\_sa7v.vanbexmil\_qddc"} |
| 2026-12-26T17:20:55.506073+00:00 | baseline | related\_components | ran | E-0010, E-0011, E-0012, E-0013 | {"entity": "pl\_salfen\_263p"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:20:55.462353+00:00 | run\_start |  |
| 2026-12-26T17:20:55.509422+00:00 | suspect\_tests | 5 possible causes tested by code |
| 2026-12-26T17:20:58.982261+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:21:15.042082+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-26T17:21:20.698449+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-26T17:21:22.926784+00:00 | diagnosis | round 1: 4 claims |
| 2026-12-26T17:21:22.929938+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:21:26.652778+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:21:26.656661+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:21:26.658124+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-26T17:21:28.845304+00:00 | remediation |  |
| 2026-12-26T17:21:28.846173+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-1): timing: it came before the first bad run or measurement (2026-04-19T06:08:00Z) and after the last good one (2026-04-18T05:20:00Z); reach: ds\_umbdre\_sa7v is pl\_salfen\_263p itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself
- The problem began at 2026-04-19T06:08:00Z, 0.2 h before the alert; last normal at 2026-04-18T05:20:00Z
- Sign: pl\_salfen\_263p ended with FAILED
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | SetIamPolicy on ds\_umbdre\_sa7v: \[{"action": "REMOVE", "member": "sa:sa-nyxex\_qfht", "role": "roles/bigquery.dataEditor"}\] | 2026-04-19T04:20:00Z | timing: passed (it came before the first bad run or measurement (2026-04-19T06:08:00Z) and after the last good one (2026-04-18T05:20:00Z)); reach: passed (ds\_umbdre\_sa7v is pl\_salfen\_263p itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0005 |
| S-2 | SetIamPolicy on ds\_unrelated: \[{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}\] | 2026-04-19T01:20:00Z | timing: passed (it came before the first bad run or measurement (2026-04-19T06:08:00Z) and after the last good one (2026-04-18T05:20:00Z)); reach: unclear (no record connects ds\_unrelated to pl\_salfen\_263p); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-3 | google.iam.admin.v1.CreateServiceAccount on p-8ujk | 2026-04-18T21:20:00Z | timing: passed (it came before the first bad run or measurement (2026-04-19T06:08:00Z) and after the last good one (2026-04-18T05:20:00Z)); reach: unclear (no record connects p-8ujk to pl\_salfen\_263p); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-4 | jobservice.insert on ds\_umbdre\_sa7v.scratch | 2026-04-18T10:20:00Z | timing: passed (it came before the first bad run or measurement (2026-04-19T06:08:00Z) and after the last good one (2026-04-18T05:20:00Z)); reach: unclear (no record connects ds\_umbdre\_sa7v.scratch to pl\_salfen\_263p); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-5 | commit 9ce744b9d625 to docs/README.md | 2026-04-18T00:20:00Z | timing: unclear (at least 1 healthy run(s) of pl\_salfen\_263p came after it and before the problem began at 2026-04-19T06:08:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: could not be tested (no record says which version pl\_salfen\_263p ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0006 |

## Diagnosis

- Root cause: An IAM policy change removed the dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, which caused pipeline pl\_salfen\_263p to fail with a 403 access denied error during its write operation. (C-004)
- Is incident: yes
- Severity: sev2
- Failure class: auth\_permissions\_connectivity
- Verifier verdict: upheld
- What limits the confidence: no cited record connects the change to the failure

Causal chain:

1. An IAM policy modification explicitly removed the roles/bigquery.dataEditor role for service account sa-nyxex\_qfht from dataset ds\_umbdre\_sa7v.
2. Pipeline pl\_salfen\_263p failed with a 403 access denied error when attempting to write to dataset ds\_umbdre\_sa7v.
3. The removal of the dataEditor role for service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v caused BigQuery to reject the write operation of pipeline pl\_salfen\_263p with a 403 access denied error.

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Restore the roles/bigquery.dataEditor role for service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v to resolve the 403 access denied error during pipeline writes.

- Strategy: rollback
- Addresses: C-004
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Restore the roles/bigquery.dataEditor role for service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v

- Component: datasets/ds\_umbdre\_sa7v (infrastructure)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: An IAM policy change removed the dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, causing pipeline pl\_salfen\_263p to fail with a 403 access denied error
- Based on: C-001, C-002, C-003, C-004, E-0001, E-0005
- Rollback: Remove IAM policy binding: role: roles/bigquery.dataEditor, member: sa:sa-nyxex\_qfht
- Validation: After the next scheduled run of pipeline pl\_salfen\_263p, check that the execution succeeds and the 403 error no longer appears in the logs

Proposed change (not applied):

```text
Add IAM policy binding: role: roles/bigquery.dataEditor, member: sa:sa-nyxex_qfht
```

### Risks

- Restoring IAM permissions grants write access back to the service account, which should be verified against security requirements.

### Confirm first

- Confirm that service account sa-nyxex\_qfht is intended to have dataEditor access on dataset ds\_umbdre\_sa7v.

### Alternatives considered

- Creating a new service account with the required permissions: more complex and unnecessary compared to restoring the previous IAM binding.

### Information the evidence lacks

None listed.

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| datasets/ds\_umbdre\_sa7v | would be changed by step 1 |
| pl\_salfen\_263p | raised the alert |
| ds\_umbdre\_sa7v.kisal\_uqu9 | downstream of the alerting component; may see the effect |
| dash\_torex\_6ubs | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

An IAM policy modification explicitly removed the roles/bigquery.dataEditor role for service account sa-nyxex\_qfht from dataset ds\_umbdre\_sa7v.

Evidence: E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"method": "SetIamPolicy"…"principal": "user:«EMAIL_c140fc»"…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_salfen\_263p failed with a 403 access denied error when attempting to write to dataset ds\_umbdre\_sa7v.

Evidence: E-0001

E-0001 (supports):

```text
"error": "403 access denied"…"pipeline": "pl_salfen_263p"…"start_ts": "2026-04-19T06:08:00Z"…"status": "FAILED"
```

### C-003 (causal_link, validator: valid)

The removal of the dataEditor role for service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v caused BigQuery to reject the write operation of pipeline pl\_salfen\_263p with a 403 access denied error.

Evidence: E-0001, E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

E-0001 (supports):

```text
"error": "403 access denied"…"pipeline": "pl_salfen_263p"…"start_ts": "2026-04-19T06:08:00Z"
```

### C-004 (root_cause, validator: valid)

An IAM policy change removed the dataEditor role from service account sa-nyxex\_qfht on dataset ds\_umbdre\_sa7v, which caused pipeline pl\_salfen\_263p to fail with a 403 access denied error during its write operation.

Evidence: E-0001, E-0005

E-0005 (supports):

```text
"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}]…"resource": "datasets/ds_umbdre_sa7v"…"ts": "2026-04-19T04:20:00Z"
```

E-0001 (supports):

```text
"error": "403 access denied"…"pipeline": "pl_salfen_263p"…"start_ts": "2026-04-19T06:08:00Z"
```

## Missing evidence

- The link is unproven: it could not be shown that sa-nyxex\_qfht, bigquery.dataEditor affected pl\_salfen\_263p. No cited record connects them; look for a log entry or run of pl\_salfen\_263p that names what changed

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

### E-0005 (change\_timeline@1, found)

```text
{"delta": [], "method": "jobservice.insert", "principal": "user:«EMAIL_c140fc»", "resource": "ds_umbdre_sa7v.scratch", "ts": "2026-04-18T10:20:00Z"}
{"delta": [], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-8ujk", "ts": "2026-04-18T21:20:00Z"}
{"delta": [{"action": "ADD", "member": "group:analysts", "role": "roles/bigquery.dataViewer"}], "method": "SetIamPolicy", "principal": "user:platform-bot", "resource": "datasets/ds_unrelated", "ts": "2026-04-19T01:20:00Z"}
{"delta": [{"action": "REMOVE", "member": "sa:sa-nyxex_qfht", "role": "roles/bigquery.dataEditor"}], "method": "SetIamPolicy", "principal": "user:«EMAIL_c140fc»", "resource": "datasets/ds_umbdre_sa7v", "ts": "2026-04-19T04:20:00Z"}
```

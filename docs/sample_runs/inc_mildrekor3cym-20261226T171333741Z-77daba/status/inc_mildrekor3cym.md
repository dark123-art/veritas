# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_mildrekor3cym, revision 1
- Package hash (sha256): `5b5a716b466ee070b415027f221dcb60b235ad631e0c95d80b2706e1e0887683`

The package follows as it was written, before any decision.

---

# Approval package: inc\_mildrekor3cym

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milgravan\_wyt3
- Run: inc\_mildrekor3cym-20261226T171333741Z-77daba
- Revision: 1
- Confidence: 0.99 (high), computed by code, not calibrated
- Content hash (sha256): `5b5a716b466ee070b415027f221dcb60b235ad631e0c95d80b2706e1e0887683`

## Incident summary

Alert on pl\_milgravan\_wyt3 (source: pipeline\_failure, onset: 2026-03-09T06:40:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: A code defect introduced in commit e973a2be0030 caused date parsing to fail with a ValueError, resulting in pipeline pl\_milgravan\_wyt3 failing and writing zero rows Confidence 0.99 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: pl\_milgravan\_wyt3 failed: no rows were written to ds\_millur\_4y92.phogra\_7mgs
- entity: pl\_milgravan\_wyt3
- onset: 2026-03-09T06:40:00Z
- severity: HIGH
- source: pipeline\_failure

## Affected components and dependencies

- Alerting component: pl\_milgravan\_wyt3
- Upstream: ds\_millur\_4y92.umbdremil\_budg (depth 1, reads)
- Downstream: ds\_millur\_4y92.phogra\_7mgs (depth 1, writes), dash\_kinyxbex\_emma (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-02-28T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 586, "pipeline": "pl\_milgravan\_wyt3", "rows": 113183, "run\_id": "r009", "start\_ts": "2026-02-28T05:40:00Z", "status": "success"} |
| 2026-03-01T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 595, "pipeline": "pl\_milgravan\_wyt3", "rows": 113650, "run\_id": "r008", "start\_ts": "2026-03-01T05:40:00Z", "status": "success"} |
| 2026-03-02T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 612, "pipeline": "pl\_milgravan\_wyt3", "rows": 112200, "run\_id": "r007", "start\_ts": "2026-03-02T05:40:00Z", "status": "success"} |
| 2026-03-03T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 600, "pipeline": "pl\_milgravan\_wyt3", "rows": 112710, "run\_id": "r006", "start\_ts": "2026-03-03T05:40:00Z", "status": "success"} |
| 2026-03-04T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 612, "pipeline": "pl\_milgravan\_wyt3", "rows": 114214, "run\_id": "r005", "start\_ts": "2026-03-04T05:40:00Z", "status": "success"} |
| 2026-03-05T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 586, "pipeline": "pl\_milgravan\_wyt3", "rows": 112937, "run\_id": "r004", "start\_ts": "2026-03-05T05:40:00Z", "status": "success"} |
| 2026-03-06T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 600, "pipeline": "pl\_milgravan\_wyt3", "rows": 114535, "run\_id": "r003", "start\_ts": "2026-03-06T05:40:00Z", "status": "success"} |
| 2026-03-07T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 636, "pipeline": "pl\_milgravan\_wyt3", "rows": 109548, "run\_id": "r002", "start\_ts": "2026-03-07T05:40:00Z", "status": "success"} |
| 2026-03-07T23:40:00Z | E-0006 | {"author": "Dev «EMAIL\_bcd17f»", "files": \[{"path": "docs/oncall.md", "status": "modified"}\], "message": "Add an owner to the on-call list", "sha": "2255043ac92d", "ts": "2026-03-07T23:40:00Z"} |
| 2026-03-08T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 602, "pipeline": "pl\_milgravan\_wyt3", "rows": 110553, "run\_id": "r001", "start\_ts": "2026-03-08T05:40:00Z", "status": "success"} |
| 2026-03-08T10:40:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_bcd17f»", "resource": "ds\_millur\_4y92.scratch", "ts": "2026-03-08T10:40:00Z"} |
| 2026-03-08T21:40:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-3cym", "ts": "2026-03-08T21:40:00Z"} |
| 2026-03-09T00:40:00Z | E-0006 | {"author": "Dev «EMAIL\_bcd17f»", "files": \[{"path": "lib/parse\_tortaymil\_cvry.py", "status": "modified"}\], "message": "Simplify date handling", "patch": "- return datetime.fromisoformat(value)\\n+ … |
| 2026-03-09T02:40:00Z | E-0007 | {"diff": \[{"after": "loader:42", "before": "loader:41", "change": "changed", "path": "image"}\], "kind": "config", "name": "pl\_milgravan\_wyt3", "previous\_ts": "2026-02-17T06:40:00Z", "ts": "2026-03-09T… |
| 2026-03-09T02:40:00Z | E-0011 | {"data": {"image": "loader:42", "retries": 2}, "kind": "config", "name": "pl\_milgravan\_wyt3", "ts": "2026-03-09T02:40:00Z"} |
| 2026-03-09T06:28:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "unhandled exception", "pipeline": "pl\_milgravan\_wyt3", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-09T06:28:00Z", "status": "FAILED"} |
| 2026-03-09T06:29:00Z | E-0004 | {"baseline\_count": 0, "count": 5, "example": "ValueError in lib/parse\_tortaymil\_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'", "first\_seen": "2026-03-09T06:29:00Z"… |
| 2026-03-09T06:40:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | framework\_app\_code\_defect | The pipeline code change in lib/parse\_tortaymil\_cvry.py introduced a date parsing defect that causes unhandled exceptions. | 0.45 | 0.85 | 1 (E-0004, E-0006) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | infra\_config\_change | The container image update for pl\_milgravan\_wyt3 introduced incompatible runtime dependencies or execution behavior. | 0.25 | 0.05 | 1 (E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | Upstream data source formatting anomaly caused downstream parsing failures. | 0.10 | 0.03 | 1 (E-0013) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | An unclassified internal execution or platform fault caused pl\_milgravan\_wyt3 to fail outside of identified code, config, or data issues. | 0.05 | 0.03 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown (benign) | The pipeline failure alert is a transient monitoring artifact or false positive while the underlying data was successfully processed in a subsequent retry or separate execution. | 0.10 | 0.03 | 1 (E-0001) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | auth\_permissions\_connectivity | Service account or IAM permission restrictions prevented the pipeline from accessing required storage resources. | 0.05 | 0.01 | 1 (E-0008) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 7. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:13:33.765614+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:13:33.769568+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:13:33.774061+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:13:33.780763+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-26T17:13:33.782673+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-26T17:13:33.785069+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-26T17:13:33.804428+00:00 | baseline | related\_components | ran | E-0010, E-0011, E-0012, E-0013 | {"entity": "pl\_milgravan\_wyt3"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:13:33.760792+00:00 | run\_start |  |
| 2026-12-26T17:13:33.808520+00:00 | suspect\_tests | 5 possible causes tested by code |
| 2026-12-26T17:13:48.342087+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:13:58.643333+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:14:03.760649+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T17:14:09.200256+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:14:09.204869+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:14:11.849112+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:14:11.854204+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:14:11.855559+00:00 | calibration | confidence 0.9917 (high) |
| 2026-12-26T17:14:15.447068+00:00 | remediation |  |
| 2026-12-26T17:14:15.448736+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-2): timing: it came before the first bad run or measurement (2026-03-09T06:28:00Z) and after the last good one (2026-03-08T05:40:00Z); reach: pl\_milgravan\_wyt3 got a new version after it; a record about the failure names what changed, or the change is to the job itself
- The problem began at 2026-03-09T06:28:00Z, 0.2 h before the alert; last normal at 2026-03-08T05:40:00Z
- Sign: pl\_milgravan\_wyt3 ended with FAILED
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | config of pl\_milgravan\_wyt3: image "loader:41" -&gt; "loader:42" | 2026-03-09T02:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-09T06:28:00Z) and after the last good one (2026-03-08T05:40:00Z)); reach: passed (pl\_milgravan\_wyt3 is pl\_milgravan\_wyt3 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0007 |
| S-2 | commit e973a2be0030 to lib/parse\_tortaymil\_cvry.py | 2026-03-09T00:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-09T06:28:00Z) and after the last good one (2026-03-08T05:40:00Z)); reach: passed (pl\_milgravan\_wyt3 got a new version after it; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_milgravan\_wyt3 ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0006 |
| S-3 | google.iam.admin.v1.CreateServiceAccount on p-3cym | 2026-03-08T21:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-09T06:28:00Z) and after the last good one (2026-03-08T05:40:00Z)); reach: unclear (no record connects p-3cym to pl\_milgravan\_wyt3); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-4 | jobservice.insert on ds\_millur\_4y92.scratch | 2026-03-08T10:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-09T06:28:00Z) and after the last good one (2026-03-08T05:40:00Z)); reach: unclear (no record connects ds\_millur\_4y92.scratch to pl\_milgravan\_wyt3); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-5 | commit 2255043ac92d to docs/oncall.md | 2026-03-07T23:40:00Z | timing: unclear (at least 1 healthy run(s) of pl\_milgravan\_wyt3 came after it and before the problem began at 2026-03-09T06:28:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: could not be tested (no record says which version pl\_milgravan\_wyt3 ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0006 |

## Diagnosis

- Root cause: A code defect introduced in commit e973a2be0030 caused date parsing to fail with a ValueError, resulting in pipeline pl\_milgravan\_wyt3 failing and writing zero rows (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: framework\_app\_code\_defect
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. Commit e973a2be0030 modified lib/parse\_tortaymil\_cvry.py
2. An error occurred with a ValueError in lib/parse\_tortaymil\_cvry.py
3. Commit e973a2be0030 changed date parsing to a format that caused a ValueError during pipeline pl\_milgravan\_wyt3 execution

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Revert the date parsing change in lib/parse\_tortaymil\_cvry.py introduced in commit e973a2be0030 to resolve the ValueError in pipeline pl\_milgravan\_wyt3.

- Strategy: rollback
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Revert the date parsing modification to restore ISO format parsing

- Component: lib/parse\_tortaymil\_cvry.py (file)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: Commit e973a2be0030 introduced an incompatible date format that causes a ValueError in the pipeline
- Based on: C-001, C-002, C-003, C-004, C-005, E-0001, E-0004, E-0006
- Rollback: - return datetime.fromisoformat(value) + return datetime.strptime(value, "%d/%m/%Y")
- Validation: After the next scheduled pipeline run, confirm that pl\_milgravan\_wyt3 succeeds and the ValueError no longer appears in the logs

Proposed change (not applied):

```text
-    return datetime.strptime(value, "%d/%m/%Y")
+    return datetime.fromisoformat(value)
```

### Risks

- Reverting the change might affect any other new code dependent on the %d/%m/%Y date format, though none are recorded.

### Confirm first

- Confirm that no downstream consumer expects the %d/%m/%Y date parsing format introduced in commit e973a2be0030.

### Alternatives considered

- Modifying the upstream data to match the %d/%m/%Y format: rejected because changing the code to handle ISO format is simpler and matches previous behavior.

### Information the evidence lacks

- the repository that holds lib/parse\_tortaymil\_cvry.py is not recorded in the evidence

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| lib/parse\_tortaymil\_cvry.py | would be changed by step 1 |
| pl\_milgravan\_wyt3 | raised the alert |
| ds\_millur\_4y92.phogra\_7mgs | downstream of the alerting component; may see the effect |
| dash\_kinyxbex\_emma | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Commit e973a2be0030 modified lib/parse\_tortaymil\_cvry.py

Evidence: E-0006

E-0006 (supports):

```text
"files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}]…"sha": "e973a2be0030"…"ts": "2026-03-09T00:40:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_milgravan\_wyt3 failed with an unhandled exception

Evidence: E-0001

E-0001 (supports):

```text
"error": "unhandled exception"…"pipeline": "pl_milgravan_wyt3"…"run_id": "r000"…"start_ts": "2026-03-09T06:28:00Z"…"status": "FAILED"
```

### C-003 (observation, validator: valid)

An error occurred with a ValueError in lib/parse\_tortaymil\_cvry.py

Evidence: E-0004

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"…"resources": ["pl_milgravan_wyt3"]…"template": "ValueError in lib/parse_tortaymil_cvry.py line <N>: time data <S> does not match format <S>"
```

### C-004 (causal_link, validator: valid)

Commit e973a2be0030 changed date parsing to a format that caused a ValueError during pipeline pl\_milgravan\_wyt3 execution

Evidence: E-0004, E-0006

E-0006 (supports):

```text
"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"ts": "2026-03-09T00:40:00Z"
```

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"
```

### C-005 (root_cause, validator: valid)

A code defect introduced in commit e973a2be0030 caused date parsing to fail with a ValueError, resulting in pipeline pl\_milgravan\_wyt3 failing and writing zero rows

Evidence: E-0001, E-0006

E-0006 (supports):

```text
"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"ts": "2026-03-09T00:40:00Z"
```

E-0001 (supports):

```text
"error": "unhandled exception"…"pipeline": "pl_milgravan_wyt3"…"rows": 0…"start_ts": "2026-03-09T06:28:00Z"…"status": "FAILED"
```

## Missing evidence

None listed.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"bytes": 13225204, "duration_s": 586, "pipeline": "pl_milgravan_wyt3", "rows": 113183, "run_id": "r009", "start_ts": "2026-02-28T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 595, "pipeline": "pl_milgravan_wyt3", "rows": 113650, "run_id": "r008", "start_ts": "2026-03-01T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 612, "pipeline": "pl_milgravan_wyt3", "rows": 112200, "run_id": "r007", "start_ts": "2026-03-02T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 600, "pipeline": "pl_milgravan_wyt3", "rows": 112710, "run_id": "r006", "start_ts": "2026-03-03T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 612, "pipeline": "pl_milgravan_wyt3", "rows": 114214, "run_id": "r005", "start_ts": "2026-03-04T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 586, "pipeline": "pl_milgravan_wyt3", "rows": 112937, "run_id": "r004", "start_ts": "2026-03-05T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 600, "pipeline": "pl_milgravan_wyt3", "rows": 114535, "run_id": "r003", "start_ts": "2026-03-06T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 636, "pipeline": "pl_milgravan_wyt3", "rows": 109548, "run_id": "r002", "start_ts": "2026-03-07T05:40:00Z", "status": "success"}
{"bytes": 13225204, "duration_s": 602, "pipeline": "pl_milgravan_wyt3", "rows": 110553, "run_id": "r001", "start_ts": "2026-03-08T05:40:00Z", "status": "success"}
{"bytes": 0, "duration_s": 300, "error": "unhandled exception", "pipeline": "pl_milgravan_wyt3", "rows": 0, "run_id": "r000", "start_ts": "2026-03-09T06:28:00Z", "status": "FAILED"}
summary: {"failed": 1, "first_failed_start_ts": "2026-03-09T06:28:00Z", "last_success_start_ts": "2026-03-08T05:40:00Z", "median_duration_s": 600.0, "runs": 10}
```

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-03-08T06:40:00Z..2026-03-09T07:40:00Z severity>=WARNING
{"baseline_count": 0, "count": 5, "example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'", "first_seen": "2026-03-09T06:29:00Z", "last_seen": "2026-03-09T06:31:48Z", "new_vs_baseline": true, "resources": ["pl_milgravan_wyt3"], "severity": "ERROR", "template": "ValueError in lib/parse_tortaymil_cvry.py line <N>: time data <S> does not match format <S>"}
```

### E-0006 (change\_timeline@1, found)

```text
{"author": "Dev «EMAIL_bcd17f»", "files": [{"path": "docs/oncall.md", "status": "modified"}], "message": "Add an owner to the on-call list", "sha": "2255043ac92d", "ts": "2026-03-07T23:40:00Z"}
{"author": "Dev «EMAIL_bcd17f»", "files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}], "message": "Simplify date handling", "patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")", "sha": "e973a2be0030", "ts": "2026-03-09T00:40:00Z"}
```

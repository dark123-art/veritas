# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_mildrekor3cym, revision 1
- Package hash (sha256): `179d7163c8b1fa296252519822ec88254bbb398186515e10268bc1fd63480260`

The package follows as it was written, before any decision.

---

# Approval package: inc\_mildrekor3cym

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milgravan\_wyt3
- Run: inc\_mildrekor3cym-20261225T112417812Z-456bc5
- Revision: 1
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `179d7163c8b1fa296252519822ec88254bbb398186515e10268bc1fd63480260`

## Incident summary

Alert on pl\_milgravan\_wyt3 (source: pipeline\_failure, onset: 2026-03-09T06:40:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: A code defect in lib/parse\_tortaymil\_cvry.py caused date parsing to fail, resulting in pipeline failure and no written rows Confidence 0.95 (high), not calibrated.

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
| 2026-03-08T05:40:00Z | E-0001 | {"bytes": 13225204, "duration\_s": 602, "pipeline": "pl\_milgravan\_wyt3", "rows": 110553, "run\_id": "r001", "start\_ts": "2026-03-08T05:40:00Z", "status": "success"} |
| 2026-03-08T10:40:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_9e1e4c»", "resource": "ds\_millur\_4y92.scratch", "ts": "2026-03-08T10:40:00Z"} |
| 2026-03-08T21:40:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-3cym", "ts": "2026-03-08T21:40:00Z"} |
| 2026-03-09T00:40:00Z | E-0006 | {"author": "Dev «EMAIL\_9e1e4c»", "files": \[{"path": "lib/parse\_tortaymil\_cvry.py", "status": "modified"}\], "message": "Simplify date handling", "patch": "- return datetime.fromisoformat(value)\\n+ … |
| 2026-03-09T02:40:00Z | E-0007 | {"diff": \[{"after": "loader:42", "before": "loader:41", "change": "changed", "path": "image"}\], "kind": "config", "name": "pl\_milgravan\_wyt3", "previous\_ts": "2026-02-17T06:40:00Z", "ts": "2026-03-09T… |
| 2026-03-09T06:28:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "unhandled exception", "pipeline": "pl\_milgravan\_wyt3", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-09T06:28:00Z", "status": "FAILED"} |
| 2026-03-09T06:29:00Z | E-0004 | {"baseline\_count": 0, "count": 5, "example": "ValueError in lib/parse\_tortaymil\_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'", "first\_seen": "2026-03-09T06:29:00Z"… |
| 2026-03-09T06:40:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | framework\_app\_code\_defect | Pipeline pl\_milgravan\_wyt3 fails due to a date parsing code defect introduced in lib/parse\_tortaymil\_cvry.py. | 0.45 | 0.85 | 1 (E-0004, E-0006) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | schema\_contract | Upstream data format change altered the expected schema/structure for date fields, causing downstream parsing failure in pl\_milgravan\_wyt3. | 0.15 | 0.05 | 1 (E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | infra\_config\_change | An infrastructure configuration or image upgrade for pl\_milgravan\_wyt3 introduced incompatible runtime behavior. | 0.15 | 0.05 | 1 (E-0004) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | data\_quality | Upstream data quality corruption introduced malformed date values into ds\_millur\_4y92.umbdremil\_budg, causing downstream parsing errors. | 0.10 | 0.02 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | The pipeline failure is caused by an undetermined systemic factor not captured by existing failure classes. | 0.10 | 0.02 | 1 (E-0004) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown (benign) | The pipeline failure alert is a transient measurement artifact or benign hiccup, and subsequent automated retries succeed without intervention. | 0.05 | 0.01 | 1 (E-0001) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 7. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-25T11:24:17.836611+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-25T11:24:17.839674+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-25T11:24:17.843506+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-25T11:24:17.848764+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T11:24:17.850199+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T11:24:17.852697+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T11:24:41.014406+00:00 | verifier | schema\_diff | ran | E-0010 | {"entity": "ds\_millur\_4y92.umbdremil\_budg", "last\_good": "2026-03-08T06:40:00Z", "window\_end": "2026-03-09T07:40:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-25T11:24:17.831805+00:00 | run\_start |  |
| 2026-12-25T11:24:24.568481+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-25T11:24:31.952890+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-25T11:24:34.964456+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-25T11:24:37.816477+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-25T11:24:47.205482+00:00 | verifier | round 1: verdict upheld |
| 2026-12-25T11:24:47.208038+00:00 | calibration | confidence 0.9513 (high) |
| 2026-12-25T11:24:53.829567+00:00 | remediation |  |
| 2026-12-25T11:24:53.830371+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Diagnosis

- Root cause: A code defect in lib/parse\_tortaymil\_cvry.py caused date parsing to fail, resulting in pipeline failure and no written rows (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: framework\_app\_code\_defect
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. A code commit modified date handling in lib/parse\_tortaymil\_cvry.py
2. Errors occurred in lib/parse\_tortaymil\_cvry.py stating time data does not match format
3. The date handling modification introduced a datetime format mismatch that caused unhandled exceptions during pipeline execution

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Revert the date handling change in lib/parse\_tortaymil\_cvry.py to restore isoformat date parsing and resolve pipeline execution errors.

- Strategy: rollback
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Step 1 (immediate): Revert the date handling modification to restore datetime.fromisoformat

- Component: lib/parse\_tortaymil\_cvry.py (file)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: The code change introduced a datetime format mismatch causing pipeline failure
- Based on: C-001, C-002, C-004, C-005, E-0004, E-0006
- Rollback: - return datetime.fromisoformat(value) + return datetime.strptime(value, "%d/%m/%Y")
- Validation: Check the error logs for pl\_milgravan\_wyt3 to confirm that the ValueError no longer occurs

Proposed change (not applied):

```text
-    return datetime.strptime(value, "%d/%m/%Y")
+    return datetime.fromisoformat(value)
```

### Risks

- Reverting the change might reintroduce the behavior that the original commit attempted to modify, if any other callers relied on it.

### Confirm first

- Confirm that lib/parse\_tortaymil\_cvry.py is currently using datetime.strptime as shown in the change evidence

### Alternatives considered

- Fixing the format string in strptime: not preferred because isoformat was the previously working mechanism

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

A code commit modified date handling in lib/parse\_tortaymil\_cvry.py

Evidence: E-0006

E-0006 (supports):

```text
"files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}]…"message": "Simplify date handling"…"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"sha": "e973a2be0030"…"ts": "2026-03-09T00:40:00Z"
```

### C-002 (observation, validator: valid)

Errors occurred in lib/parse\_tortaymil\_cvry.py stating time data does not match format

Evidence: E-0004

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"…"last_seen": "2026-03-09T06:31:48Z"…"resources": ["pl_milgravan_wyt3"]…"severity": "ERROR"…"template": "ValueError in lib/parse_tortaymil_cvry.py line <N>: time data <S> does not match format <S>"
```

### C-003 (observation, validator: valid)

Pipeline pl\_milgravan\_wyt3 failed with an unhandled exception

Evidence: E-0001

E-0001 (supports):

```text
"error": "unhandled exception"…"pipeline": "pl_milgravan_wyt3"…"run_id": "r000"…"start_ts": "2026-03-09T06:28:00Z"…"status": "FAILED"
```

### C-004 (causal_link, validator: valid)

The date handling modification introduced a datetime format mismatch that caused unhandled exceptions during pipeline execution

Evidence: E-0004, E-0006

E-0006 (supports):

```text
"files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}]…"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"ts": "2026-03-09T00:40:00Z"
```

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"
```

### C-005 (root_cause, validator: valid)

A code defect in lib/parse\_tortaymil\_cvry.py caused date parsing to fail, resulting in pipeline failure and no written rows

Evidence: E-0004, E-0006

E-0006 (supports):

```text
"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"ts": "2026-03-09T00:40:00Z"
```

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"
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
{"author": "Dev «EMAIL_9e1e4c»", "files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}], "message": "Simplify date handling", "patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")", "sha": "e973a2be0030", "ts": "2026-03-09T00:40:00Z"}
```

# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_mildrekor3cym, revision 1
- Package hash (sha256): `ec4684b93a4211c643fd757af74ce7904e250d85628fcb9fec4652e72a54f381`

The package follows as it was written, before any decision.

---

# Approval package: inc\_mildrekor3cym

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milgravan\_wyt3
- Run: inc\_mildrekor3cym-20261225T103410117Z-b7ae4b
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `ec4684b93a4211c643fd757af74ce7904e250d85628fcb9fec4652e72a54f381`

## Incident summary

Alert on pl\_milgravan\_wyt3 (source: pipeline\_failure, onset: 2026-03-09T06:40:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: A code defect in lib/parse\_tortaymil\_cvry.py introduced an incompatible date format string that caused pipeline pl\_milgravan\_wyt3 to fail with a ValueError Confidence 0.60 (medium), not calibrated.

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
| 2026-03-08T10:40:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_cf28eb»", "resource": "ds\_millur\_4y92.scratch", "ts": "2026-03-08T10:40:00Z"} |
| 2026-03-08T21:40:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-3cym", "ts": "2026-03-08T21:40:00Z"} |
| 2026-03-09T00:40:00Z | E-0006 | {"author": "Dev «EMAIL\_cf28eb»", "files": \[{"path": "lib/parse\_tortaymil\_cvry.py", "status": "modified"}\], "message": "Simplify date handling", "patch": "- return datetime.fromisoformat(value)\\n+ … |
| 2026-03-09T02:40:00Z | E-0007 | {"diff": \[{"after": "loader:42", "before": "loader:41", "change": "changed", "path": "image"}\], "kind": "config", "name": "pl\_milgravan\_wyt3", "previous\_ts": "2026-02-17T06:40:00Z", "ts": "2026-03-09T… |
| 2026-03-09T06:28:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "unhandled exception", "pipeline": "pl\_milgravan\_wyt3", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-09T06:28:00Z", "status": "FAILED"} |
| 2026-03-09T06:29:00Z | E-0004 | {"baseline\_count": 0, "count": 5, "example": "ValueError in lib/parse\_tortaymil\_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'", "first\_seen": "2026-03-09T06:29:00Z"… |
| 2026-03-09T06:40:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | framework\_app\_code\_defect | The pipeline failed due to a code defect introduced in the date parsing logic of lib/parse\_tortaymil\_cvry.py. | 0.80 | 0.95 | 1 (E-0004, E-0006) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | infra\_config\_change | The pipeline failure was triggered by an incompatible container image configuration update. | 0.08 | 0.02 | 1 (E-0004) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | Upstream data quality anomaly supplied malformed date strings that broke parsing. | 0.05 | 0.01 | 1 (E-0006) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown (benign) | The pipeline failure alert is a transient measurement artifact or self-recovering glitch. | 0.02 | 0.01 | 1 (E-0001) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | An undetermined systemic platform or environmental fault caused pipeline pl\_milgravan\_wyt3 to fail. | 0.05 | 0.01 | 1 (E-0004) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-25T10:34:10.138738+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-25T10:34:10.143901+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-25T10:34:10.152937+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-25T10:34:10.169791+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T10:34:10.173945+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T10:34:10.178509+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_milgravan\_wyt3"} |
| 2026-12-25T10:34:40.113551+00:00 | verifier | change\_timeline | refused | none | duplicate probe call (identical probe and params); its result is E-0005, E-0006, E-0007 |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-25T10:34:10.130938+00:00 | run\_start |  |
| 2026-12-25T10:34:12.298298+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-25T10:34:18.998976+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-25T10:34:20.686613+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-25T10:34:30.449884+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-25T10:34:40.116269+00:00 | verifier | round 1: verdict weakened |
| 2026-12-25T10:34:40.120228+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-25T10:34:53.403337+00:00 | remediation |  |
| 2026-12-25T10:34:53.404518+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Diagnosis

- Root cause: A code defect in lib/parse\_tortaymil\_cvry.py introduced an incompatible date format string that caused pipeline pl\_milgravan\_wyt3 to fail with a ValueError (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: framework\_app\_code\_defect
- Verifier verdict: weakened
- What limits the confidence: the verifier found a gap in the diagnosis

Causal chain:

1. File lib/parse\_tortaymil\_cvry.py was modified in commit e973a2be0030 to change datetime parsing from fromisoformat to strptime
2. Error logs recorded ValueError in lib/parse\_tortaymil\_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'
3. The modified date parsing code raised a ValueError when encountering ISO format dates, causing the pipeline pl\_milgravan\_wyt3 to fail and write zero rows

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Revert the date parsing change in lib/parse\_tortaymil\_cvry.py back to datetime.fromisoformat to match the ISO format dates emitted by the upstream source.

- Strategy: fix
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Step 1 (immediate): Revert datetime parsing from strptime back to fromisoformat in lib/parse\_tortaymil\_cvry.py

- Component: lib/parse\_tortaymil\_cvry.py (file)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: The claims establish that a code defect in lib/parse\_tortaymil\_cvry.py introduced an incompatible date format string causing the pipeline to fail with a ValueError
- Based on: C-001, C-002, C-003, C-004, C-005, E-0001, E-0004, E-0006
- Rollback: - return datetime.fromisoformat(value) + return datetime.strptime(value, "%d/%m/%Y")
- Validation: Confirm that the ValueError no longer appears in the logs for pipeline pl\_milgravan\_wyt3

Proposed change (not applied):

```text
-    return datetime.strptime(value, "%d/%m/%Y")
+    return datetime.fromisoformat(value)
```

### Risks

- Reverting the change might re-introduce whatever use-case prompted the original modification if ISO dates are not always expected.

### Confirm first

- Confirm that upstream data continues to provide ISO format date strings such as '2026-03-09T00:00:00'.

### Alternatives considered

- Modifying upstream data emitters to output '%d/%m/%Y' format dates, which is not preferred because fixing the consumer parser is faster and directly addresses the introduced code defect.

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

Pipeline pl\_milgravan\_wyt3 failed with an unhandled exception at start\_ts 2026-03-09T06:28:00Z and wrote zero rows

Evidence: E-0001

E-0001 (supports):

```text
"bytes": 0…"duration_s": 300…"error": "unhandled exception"…"pipeline": "pl_milgravan_wyt3"…"rows": 0…"run_id": "r000"…"start_ts": "2026-03-09T06:28:00Z"…"status": "FAILED"
```

### C-002 (observation, validator: valid)

File lib/parse\_tortaymil\_cvry.py was modified in commit e973a2be0030 to change datetime parsing from fromisoformat to strptime

Evidence: E-0006

E-0006 (supports):

```text
"author": "Dev «EMAIL_cf28eb»"…"files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}]…"message": "Simplify date handling"…"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"sha": "e973a2be0030"…"ts": "2026-03-09T00:40:00Z"
```

### C-003 (observation, validator: valid)

Error logs recorded ValueError in lib/parse\_tortaymil\_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'

Evidence: E-0004

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"…"last_seen": "2026-03-09T06:31:48Z"…"resources": ["pl_milgravan_wyt3"]…"severity": "ERROR"…"template": "ValueError in lib/parse_tortaymil_cvry.py line <N>: time data <S> does not match format <S>"
```

### C-004 (causal_link, validator: valid)

The modified date parsing code raised a ValueError when encountering ISO format dates, causing the pipeline pl\_milgravan\_wyt3 to fail and write zero rows

Evidence: E-0001, E-0004, E-0006

E-0006 (supports):

```text
"patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")"…"ts": "2026-03-09T00:40:00Z"
```

E-0004 (supports):

```text
"example": "ValueError in lib/parse_tortaymil_cvry.py line 41: time data '2026-03-09T00:00:00' does not match format '%d/%m/%Y'"…"first_seen": "2026-03-09T06:29:00Z"
```

E-0001 (supports):

```text
"error": "unhandled exception"…"pipeline": "pl_milgravan_wyt3"…"rows": 0…"start_ts": "2026-03-09T06:28:00Z"
```

### C-005 (root_cause, validator: valid)

A code defect in lib/parse\_tortaymil\_cvry.py introduced an incompatible date format string that caused pipeline pl\_milgravan\_wyt3 to fail with a ValueError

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

- Comparison of environment variables or library versions between loader:41 and loader:42.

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
{"author": "Dev «EMAIL_cf28eb»", "files": [{"path": "lib/parse_tortaymil_cvry.py", "status": "modified"}], "message": "Simplify date handling", "patch": "-    return datetime.fromisoformat(value)\n+    return datetime.strptime(value, \"%d/%m/%Y\")", "sha": "e973a2be0030", "ts": "2026-03-09T00:40:00Z"}
```

# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_salzan765k, revision 1
- Package hash (sha256): `a2b02e99bf2bc278bfb8a8882bd3ec64cc7acc43b80439f84daad9b38e533bd5`

The package follows as it was written, before any decision.

---

# Approval package: inc\_salzan765k

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milro\_8a4p
- Run: inc\_salzan765k-20261226T171450437Z-df0fec
- Revision: 1
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `a2b02e99bf2bc278bfb8a8882bd3ec64cc7acc43b80439f84daad9b38e533bd5`

## Incident summary

Alert on pl\_milro\_8a4p (source: pipeline\_failure, onset: 2026-03-19T06:40:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: Upstream pipeline pl\_salkorlur\_s9dv exceeded its maximum time limit during the publish step and aborted, leaving partition 2026-03-19 missing and causing downstream pipeline pl\_milro\_8a4p to fail. Confidence 0.95 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: pl\_milro\_8a4p failed: ds\_torumbfen\_j4pb.torgravan\_3dyb has no new data
- entity: pl\_milro\_8a4p
- onset: 2026-03-19T06:40:00Z
- severity: HIGH
- source: pipeline\_failure

## Affected components and dependencies

- Alerting component: pl\_milro\_8a4p
- Upstream: ds\_torumbfen\_j4pb.exvan\_bjyk (depth 1, reads), pl\_salkorlur\_s9dv (depth 2, writes)
- Downstream: ds\_torumbfen\_j4pb.torgravan\_3dyb (depth 1, writes), dash\_gradredre\_ytcb (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-03-10T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 628, "pipeline": "pl\_milro\_8a4p", "rows": 343499, "run\_id": "r009", "start\_ts": "2026-03-10T05:40:00Z", "status": "success"} |
| 2026-03-11T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 591, "pipeline": "pl\_milro\_8a4p", "rows": 340189, "run\_id": "r008", "start\_ts": "2026-03-11T05:40:00Z", "status": "success"} |
| 2026-03-12T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 596, "pipeline": "pl\_milro\_8a4p", "rows": 342414, "run\_id": "r007", "start\_ts": "2026-03-12T05:40:00Z", "status": "success"} |
| 2026-03-13T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 608, "pipeline": "pl\_milro\_8a4p", "rows": 342294, "run\_id": "r006", "start\_ts": "2026-03-13T05:40:00Z", "status": "success"} |
| 2026-03-14T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 599, "pipeline": "pl\_milro\_8a4p", "rows": 343776, "run\_id": "r005", "start\_ts": "2026-03-14T05:40:00Z", "status": "success"} |
| 2026-03-15T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 580, "pipeline": "pl\_milro\_8a4p", "rows": 341484, "run\_id": "r004", "start\_ts": "2026-03-15T05:40:00Z", "status": "success"} |
| 2026-03-16T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 604, "pipeline": "pl\_milro\_8a4p", "rows": 343035, "run\_id": "r003", "start\_ts": "2026-03-16T05:40:00Z", "status": "success"} |
| 2026-03-17T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 622, "pipeline": "pl\_milro\_8a4p", "rows": 340841, "run\_id": "r002", "start\_ts": "2026-03-17T05:40:00Z", "status": "success"} |
| 2026-03-18T05:40:00Z | E-0001 | {"bytes": 40290274, "duration\_s": 609, "pipeline": "pl\_milro\_8a4p", "rows": 338844, "run\_id": "r001", "start\_ts": "2026-03-18T05:40:00Z", "status": "success"} |
| 2026-03-18T10:40:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_29fc04»", "resource": "ds\_torumbfen\_j4pb.scratch", "ts": "2026-03-18T10:40:00Z"} |
| 2026-03-18T10:40:00Z | E-0006 | {"author": "Dev «EMAIL\_29fc04»", "files": \[{"path": "requirements-dev.txt", "status": "modified"}\], "message": "Bump linter version", "sha": "2dbb700c186a", "ts": "2026-03-18T10:40:00Z"} |
| 2026-03-18T21:40:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-765k", "ts": "2026-03-18T21:40:00Z"} |
| 2026-03-19T05:10:00Z | E-0004 | {"baseline\_count": 0, "count": 1, "example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published", "first\_seen": "2026-03-19T05:10:00Z", "last\_seen": "… |
| 2026-03-19T06:28:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "input missing", "pipeline": "pl\_milro\_8a4p", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-19T06:28:00Z", "status": "FAILED"} |
| 2026-03-19T06:29:00Z | E-0004 | {"baseline\_count": 0, "count": 4, "example": "partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk not found, nothing to load (check 1)", "first\_seen": "2026-03-19T06:29:00Z", "last\_seen": "2026-03-19… |
| 2026-03-19T06:40:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | pipeline | Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit, causing missing input data for the downstream pipeline pl\_milro\_8a4p. | 0.50 | 0.85 | 1 (E-0004, E-0011) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | schema\_contract | An upstream schema contract violation or unexpected column type change caused the data producer to time out and fail. | 0.15 | 0.05 | 1 (E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | gcp\_degradation\_misconfig | Cloud platform degradation or resource throttling caused the upstream compute job to stall and time out. | 0.10 | 0.03 | 1 (E-0004) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | An undetermined or unclassified platform anomaly caused the pipeline execution failure. | 0.10 | 0.03 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | auth\_permissions\_connectivity | Transient authentication, permission, or network connectivity failures blocked the upstream pipeline from publishing data. | 0.10 | 0.02 | 1 (E-0004) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The pipeline failure alert is benign or a false positive resulting from a temporary monitoring glitch that left no lasting damage. | 0.05 | 0.02 | 1 (E-0001) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:14:50.461669+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:14:50.464173+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:14:50.468943+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:14:50.474361+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milro\_8a4p"} |
| 2026-12-26T17:14:50.475989+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milro\_8a4p"} |
| 2026-12-26T17:14:50.498096+00:00 | baseline | related\_components | ran | E-0009, E-0010, E-0011, E-0012 | {"entity": "pl\_milro\_8a4p"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:14:50.457246+00:00 | run\_start |  |
| 2026-12-26T17:14:50.501198+00:00 | suspect\_tests | 4 possible causes tested by code |
| 2026-12-26T17:15:01.951745+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:15:13.807821+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:15:19.984652+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T17:15:22.819173+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:15:22.823019+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:16:22.133848+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:16:22.137704+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:16:22.138983+00:00 | calibration | confidence 0.9496 (high) |
| 2026-12-26T17:16:29.998420+00:00 | remediation |  |
| 2026-12-26T17:16:29.999889+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-1): timing: it came before the first bad run or measurement (2026-03-19T06:28:00Z) and after the last good one (2026-03-18T05:40:00Z); reach: pl\_milro\_8a4p depends on pl\_salkorlur\_s9dv
- The problem began at 2026-03-19T06:28:00Z, 0.2 h before the alert; last normal at 2026-03-18T05:40:00Z
- Sign: pl\_milro\_8a4p ended with FAILED
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | pl\_salkorlur\_s9dv ended with FAILED (since 2026-03-19T04:40:00Z); bytes of pl\_salkorlur\_s9dv is unusual: 0, usually 40290274 (since 2026-03-19T04:40:00Z); duration\_s of pl\_salkorlur\_s9dv is unusual: 1800, usually 730 (since 2026-03-19T04:40:00Z); rows of pl\_salkorlur\_s9dv is unusual: 0, usually 342552 (since 2026-03-19T04:40:00Z) | 2026-03-19T04:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-19T06:28:00Z) and after the last good one (2026-03-18T05:40:00Z)); reach: passed (pl\_milro\_8a4p depends on pl\_salkorlur\_s9dv); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0011 |
| S-2 | google.iam.admin.v1.CreateServiceAccount on p-765k | 2026-03-18T21:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-19T06:28:00Z) and after the last good one (2026-03-18T05:40:00Z)); reach: unclear (no record connects p-765k to pl\_milro\_8a4p); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-3 | jobservice.insert on ds\_torumbfen\_j4pb.scratch | 2026-03-18T10:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-19T06:28:00Z) and after the last good one (2026-03-18T05:40:00Z)); reach: unclear (no record connects ds\_torumbfen\_j4pb.scratch to pl\_milro\_8a4p); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-4 | commit 2dbb700c186a to requirements-dev.txt | 2026-03-18T10:40:00Z | timing: passed (it came before the first bad run or measurement (2026-03-19T06:28:00Z) and after the last good one (2026-03-18T05:40:00Z)); reach: unclear (no record shows that pl\_milro\_8a4p uses these files); version in use: could not be tested (no record says which version pl\_milro\_8a4p ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |

## Diagnosis

- Root cause: Upstream pipeline pl\_salkorlur\_s9dv exceeded its maximum time limit during the publish step and aborted, leaving partition 2026-03-19 missing and causing downstream pipeline pl\_milro\_8a4p to fail. (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: pipeline
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. The upstream component pl\_salkorlur\_s9dv ended with FAILED status.
2. The pipeline pl\_milro\_8a4p failed with an input missing error.
3. Upstream pipeline pl\_salkorlur\_s9dv failed because its publish step exceeded the time limit, causing missing input data for downstream pipeline pl\_milro\_8a4p.

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Investigate and address the upstream pipeline timeout on pl\_salkorlur\_s9dv to allow partition generation and resolve the downstream missing input error.

- Strategy: investigate further
- Addresses: C-005
- Risk: low
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: data is missing: partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk was not published
- Not repaired by the change: the missing partition data is not automatically backfilled by the investigation step
- Recovery: UNKNOWN: the cited evidence does not show whether the source, a copy or a backup still holds the data that a recovery would need
- Recovery deadline: none shown by the evidence

### Step 1 (immediate): Check the publish step configuration and resource utilization of pipeline pl\_salkorlur\_s9dv to determine why it exceeded its 1800-second time limit.

- Component: pl\_salkorlur\_s9dv (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Upstream pipeline pl\_salkorlur\_s9dv failed because its publish step exceeded the time limit.
- Based on: C-002, C-005, E-0004
- Rollback: not needed, it changes nothing
- Validation: After the next scheduled run, check whether the publish step completes within its time limit.

Check:

```text
No change: check the job logs and configuration for pl_salkorlur_s9dv during the 2026-03-19T04:40:00Z run.
```

### Step 2 (immediate): Check the execution logs of the upstream pipeline to determine why the publish step exceeded the 1800-second time limit on 2026-03-19.

- Component: pl\_salkorlur\_s9dv (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Upstream pipeline pl\_salkorlur\_s9dv failed because its publish step exceeded the time limit, causing missing input data for downstream pipeline pl\_milro\_8a4p.
- Based on: C-002, C-004, C-005, E-0001, E-0004, E-0011
- Rollback: not needed, it changes nothing
- Validation: Read the log output for the publish step of pl\_salkorlur\_s9dv to identify the bottleneck.

Check:

```text
No change: check the publish step duration and resource utilization logs for pl_salkorlur_s9dv on 2026-03-19.
```

### Step 3 (recovery): Find out how much data is affected and whether it can be recovered

- Component: pl\_milro\_8a4p (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Stopping the fault does not repair data that is already missing
- Based on: no claim
- Rollback: not needed, it changes nothing
- Validation: Confirm that there is a list of the affected period, and for each part of it a source that still holds the data or a note that there is none

Check:

```text
No change. List the days or partitions affected since 2026-03-19T06:28:00Z, and check whether the source, a copy or a backup still holds that data and how long it is kept
```

### Risks

- Rerunning pipelines without resolving the underlying performance issue may lead to another timeout.

### Confirm first

- Confirm that the cause of the publish step timeout in pl\_salkorlur\_s9dv is understood or mitigated before triggering a retry.

### Alternatives considered

- Increasing the time limit of the publish step immediately without checking resource bottlenecks risk masking performance regressions.

### Information the evidence lacks

None listed.

### Changes made by code

None.

### Components affected

| Component | How |
|---|---|
| pl\_milro\_8a4p | raised the alert |
| ds\_torumbfen\_j4pb.torgravan\_3dyb | downstream of the alerting component; may see the effect |
| dash\_gradredre\_ytcb | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

The upstream component pl\_salkorlur\_s9dv ended with FAILED status.

Evidence: E-0011

E-0011 (supports):

```text
"component": "pl_salkorlur_s9dv"…"direction": "failed"…"measure": "status"…"newest": "FAILED"…"newest_ts": "2026-03-19T04:40:00Z"…"state": "unusual"
```

### C-002 (observation, validator: valid)

Step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published.

Evidence: E-0004

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"…"severity": "ERROR"
```

### C-003 (observation, validator: valid)

The pipeline pl\_milro\_8a4p failed with an input missing error.

Evidence: E-0001

E-0001 (supports):

```text
"error": "input missing"…"pipeline": "pl_milro_8a4p"…"start_ts": "2026-03-19T06:28:00Z"…"status": "FAILED"
```

### C-004 (causal_link, validator: valid)

Upstream pipeline pl\_salkorlur\_s9dv failed because its publish step exceeded the time limit, causing missing input data for downstream pipeline pl\_milro\_8a4p.

Evidence: E-0001, E-0004, E-0011

E-0011 (supports):

```text
"component": "pl_salkorlur_s9dv"…"measure": "status"…"newest": "FAILED"
```

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"
```

E-0001 (supports):

```text
"error": "input missing"…"pipeline": "pl_milro_8a4p"…"start_ts": "2026-03-19T06:28:00Z"…"status": "FAILED"
```

### C-005 (root_cause, validator: valid)

Upstream pipeline pl\_salkorlur\_s9dv exceeded its maximum time limit during the publish step and aborted, leaving partition 2026-03-19 missing and causing downstream pipeline pl\_milro\_8a4p to fail.

Evidence: E-0004

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"
```

## Missing evidence

- Infrastructure metrics for the project during the 2026-03-19T04:40:00Z window.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"bytes": 40290274, "duration_s": 628, "pipeline": "pl_milro_8a4p", "rows": 343499, "run_id": "r009", "start_ts": "2026-03-10T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 591, "pipeline": "pl_milro_8a4p", "rows": 340189, "run_id": "r008", "start_ts": "2026-03-11T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 596, "pipeline": "pl_milro_8a4p", "rows": 342414, "run_id": "r007", "start_ts": "2026-03-12T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 608, "pipeline": "pl_milro_8a4p", "rows": 342294, "run_id": "r006", "start_ts": "2026-03-13T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 599, "pipeline": "pl_milro_8a4p", "rows": 343776, "run_id": "r005", "start_ts": "2026-03-14T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 580, "pipeline": "pl_milro_8a4p", "rows": 341484, "run_id": "r004", "start_ts": "2026-03-15T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 604, "pipeline": "pl_milro_8a4p", "rows": 343035, "run_id": "r003", "start_ts": "2026-03-16T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 622, "pipeline": "pl_milro_8a4p", "rows": 340841, "run_id": "r002", "start_ts": "2026-03-17T05:40:00Z", "status": "success"}
{"bytes": 40290274, "duration_s": 609, "pipeline": "pl_milro_8a4p", "rows": 338844, "run_id": "r001", "start_ts": "2026-03-18T05:40:00Z", "status": "success"}
{"bytes": 0, "duration_s": 300, "error": "input missing", "pipeline": "pl_milro_8a4p", "rows": 0, "run_id": "r000", "start_ts": "2026-03-19T06:28:00Z", "status": "FAILED"}
summary: {"failed": 1, "first_failed_start_ts": "2026-03-19T06:28:00Z", "last_success_start_ts": "2026-03-18T05:40:00Z", "median_duration_s": 601.5, "runs": 10}
```

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-03-18T06:40:00Z..2026-03-19T07:40:00Z severity>=WARNING
{"baseline_count": 0, "count": 4, "example": "partition 2026-03-19 of ds_torumbfen_j4pb.exvan_bjyk not found, nothing to load (check 1)", "first_seen": "2026-03-19T06:29:00Z", "last_seen": "2026-03-19T06:32:00Z", "new_vs_baseline": true, "resources": ["pl_milro_8a4p"], "severity": "ERROR", "template": "partition <N>-<N>-<N> of ds_torumbfen_j4pb.exvan_bjyk not found, nothing to load (check <N>)"}
{"baseline_count": 0, "count": 1, "example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published", "first_seen": "2026-03-19T05:10:00Z", "last_seen": "2026-03-19T05:10:00Z", "new_vs_baseline": true, "resources": ["pl_salkorlur_s9dv"], "severity": "ERROR", "template": "step publish exceeded its time limit of <N> s, run aborted; partition <N>-<N>-<N> was not published"}
```

### E-0011 (related\_components@1, found)

```text
{"component": "pl_milro_8a4p", "direction": "failed", "first_unusual_ts": "2026-03-19T06:28:00Z", "last_usual_ts": "2026-03-18T05:40:00Z", "measure": "status", "newest": "FAILED", "newest_end_ts": "2026-03-19T06:33:00Z", "newest_ts": "2026-03-19T06:28:00Z", "pattern": "step", "points": 15, "seen_before": [], "state": "unusual"}
{"component": "pl_milro_8a4p", "measure": "hours_since_the_run_before", "newest": 24.8, "newest_ts": "2026-03-19T06:28:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_milro_8a4p", "direction": "down", "first_unusual_ts": "2026-03-19T06:28:00Z", "last_usual_ts": "2026-03-18T05:40:00Z", "measure": "bytes", "newest": 0, "newest_ts": "2026-03-19T06:28:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T05:40:00Z", 40290274], ["2026-03-15T05:40:00Z", 40290274], ["2026-03-16T05:40:00Z", 40290274], ["2026-03-17T05:40:00Z", 40290274], ["2026-03-18T05:40:00Z", 40290274], ["2026-03-19T06:28:00Z", 0]], "seen_before": [], "state": "unusual", "usual": 40290274}
{"component": "pl_milro_8a4p", "direction": "down", "first_unusual_ts": "2026-03-19T06:28:00Z", "last_usual_ts": "2026-03-18T05:40:00Z", "measure": "duration_s", "newest": 300, "newest_ts": "2026-03-19T06:28:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T05:40:00Z", 599], ["2026-03-15T05:40:00Z", 580], ["2026-03-16T05:40:00Z", 604], ["2026-03-17T05:40:00Z", 622], ["2026-03-18T05:40:00Z", 609], ["2026-03-19T06:28:00Z", 300]], "seen_before": [], "state": "unusual", "usual": 606}
{"component": "pl_milro_8a4p", "direction": "down", "first_unusual_ts": "2026-03-19T06:28:00Z", "last_usual_ts": "2026-03-18T05:40:00Z", "measure": "rows", "newest": 0, "newest_ts": "2026-03-19T06:28:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T05:40:00Z", 343776], ["2026-03-15T05:40:00Z", 341484], ["2026-03-16T05:40:00Z", 343035], ["2026-03-17T05:40:00Z", 340841], ["2026-03-18T05:40:00Z", 338844], ["2026-03-19T06:28:00Z", 0]], "seen_before": [], "state": "unusual", "usual": 341889}
{"component": "pl_milro_8a4p", "measure": "seconds_after_upstream_finished", "newest": 4680, "newest_ts": "2026-03-19T06:28:00Z", "points": 15, "state": "usual", "upstream": "pl_salkorlur_s9dv", "usual": 2870}
{"component": "pl_salkorlur_s9dv", "direction": "failed", "first_unusual_ts": "2026-03-19T04:40:00Z", "last_usual_ts": "2026-03-18T04:40:00Z", "measure": "status", "newest": "FAILED", "newest_end_ts": "2026-03-19T05:10:00Z", "newest_ts": "2026-03-19T04:40:00Z", "pattern": "step", "points": 15, "seen_before": [], "state": "unusual"}
{"component": "pl_salkorlur_s9dv", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-03-19T04:40:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_salkorlur_s9dv", "direction": "down", "first_unusual_ts": "2026-03-19T04:40:00Z", "last_usual_ts": "2026-03-18T04:40:00Z", "measure": "bytes", "newest": 0, "newest_ts": "2026-03-19T04:40:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T04:40:00Z", 40290274], ["2026-03-15T04:40:00Z", 40290274], ["2026-03-16T04:40:00Z", 40290274], ["2026-03-17T04:40:00Z", 40290274], ["2026-03-18T04:40:00Z", 40290274], ["2026-03-19T04:40:00Z", 0]], "seen_before": [], "state": "unusual", "usual": 40290274}
{"component": "pl_salkorlur_s9dv", "direction": "up", "first_unusual_ts": "2026-03-19T04:40:00Z", "last_usual_ts": "2026-03-18T04:40:00Z", "measure": "duration_s", "newest": 1800, "newest_ts": "2026-03-19T04:40:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T04:40:00Z", 733], ["2026-03-15T04:40:00Z", 735], ["2026-03-16T04:40:00Z", 730], ["2026-03-17T04:40:00Z", 744], ["2026-03-18T04:40:00Z", 730], ["2026-03-19T04:40:00Z", 1800]], "seen_before": [], "state": "unusual", "usual": 730}
{"component": "pl_salkorlur_s9dv", "direction": "down", "first_unusual_ts": "2026-03-19T04:40:00Z", "last_usual_ts": "2026-03-18T04:40:00Z", "measure": "rows", "newest": 0, "newest_ts": "2026-03-19T04:40:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-14T04:40:00Z", 343940], ["2026-03-15T04:40:00Z", 341308], ["2026-03-16T04:40:00Z", 344326], ["2026-03-17T04:40:00Z", 343294], ["2026-03-18T04:40:00Z", 340024], ["2026-03-19T04:40:00Z", 0]], "seen_before": [], "state": "unusual", "usual": 342552}
```

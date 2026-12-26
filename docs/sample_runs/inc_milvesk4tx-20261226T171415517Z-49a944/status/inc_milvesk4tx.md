# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_milvesk4tx, revision 1
- Package hash (sha256): `ace0ce9c38312a04c21f94cfe41b9c61699a6cbe6bef4c858deb2124b431b801`

The package follows as it was written, before any decision.

---

# Approval package: inc\_milvesk4tx

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milsal\_767w
- Run: inc\_milvesk4tx-20261226T171415517Z-49a944
- Revision: 1
- Confidence: 0.96 (high), computed by code, not calibrated
- Content hash (sha256): `ace0ce9c38312a04c21f94cfe41b9c61699a6cbe6bef4c858deb2124b431b801`

## Incident summary

Alert on pl\_milsal\_767w (source: pipeline\_failure, onset: 2026-04-21T06:10:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: The worker memory limit for pool\_graphotay\_64eh was lowered, causing workers to hit out of memory limits and leading to pipeline failure Confidence 0.96 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: pl\_milsal\_767w failed: nothing was loaded into ds\_kigra\_5q75.korvesro\_d4cu
- entity: pl\_milsal\_767w
- onset: 2026-04-21T06:10:00Z
- severity: HIGH
- source: pipeline\_failure

## Affected components and dependencies

- Alerting component: pl\_milsal\_767w
- Upstream: ds\_kigra\_5q75.exumb\_ufut (depth 1, reads), pool\_graphotay\_64eh (depth 1, runs)
- Downstream: ds\_kigra\_5q75.korvesro\_d4cu (depth 1, writes), dash\_zankorkor\_8a6u (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-04-12T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 627, "pipeline": "pl\_milsal\_767w", "rows": 232177, "run\_id": "r009", "start\_ts": "2026-04-12T05:10:00Z", "status": "success"} |
| 2026-04-13T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 588, "pipeline": "pl\_milsal\_767w", "rows": 231267, "run\_id": "r008", "start\_ts": "2026-04-13T05:10:00Z", "status": "success"} |
| 2026-04-14T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 592, "pipeline": "pl\_milsal\_767w", "rows": 232311, "run\_id": "r007", "start\_ts": "2026-04-14T05:10:00Z", "status": "success"} |
| 2026-04-15T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 635, "pipeline": "pl\_milsal\_767w", "rows": 227250, "run\_id": "r006", "start\_ts": "2026-04-15T05:10:00Z", "status": "success"} |
| 2026-04-16T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 599, "pipeline": "pl\_milsal\_767w", "rows": 228419, "run\_id": "r005", "start\_ts": "2026-04-16T05:10:00Z", "status": "success"} |
| 2026-04-17T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 609, "pipeline": "pl\_milsal\_767w", "rows": 230635, "run\_id": "r004", "start\_ts": "2026-04-17T05:10:00Z", "status": "success"} |
| 2026-04-18T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 618, "pipeline": "pl\_milsal\_767w", "rows": 231597, "run\_id": "r003", "start\_ts": "2026-04-18T05:10:00Z", "status": "success"} |
| 2026-04-19T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 637, "pipeline": "pl\_milsal\_767w", "rows": 231085, "run\_id": "r002", "start\_ts": "2026-04-19T05:10:00Z", "status": "success"} |
| 2026-04-20T04:10:00Z | E-0006 | {"author": "Dev «EMAIL\_80a69a»", "files": \[{"path": "docs/runbook.md", "status": "modified"}\], "message": "Fix typo in runbook", "sha": "be83abc70b23", "ts": "2026-04-20T04:10:00Z"} |
| 2026-04-20T05:10:00Z | E-0001 | {"bytes": 27160768, "duration\_s": 592, "pipeline": "pl\_milsal\_767w", "rows": 231091, "run\_id": "r001", "start\_ts": "2026-04-20T05:10:00Z", "status": "success"} |
| 2026-04-20T10:10:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_80a69a»", "resource": "ds\_kigra\_5q75.scratch", "ts": "2026-04-20T10:10:00Z"} |
| 2026-04-20T21:10:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-k4tx", "ts": "2026-04-20T21:10:00Z"} |
| 2026-04-21T01:10:00Z | E-0005 | {"delta": \[\], "method": "compute.pools.update", "principal": "user:platform-bot", "resource": "pool\_graphotay\_64eh", "ts": "2026-04-21T01:10:00Z"} |
| 2026-04-21T01:10:00Z | E-0007 | {"diff": \[{"after": 2048, "before": 8192, "change": "changed", "path": "worker.memory\_mb"}\], "kind": "config", "name": "pool\_graphotay\_64eh", "previous\_ts": "2026-04-01T06:10:00Z", "ts": "2026-04-21T0… |
| 2026-04-21T01:10:00Z | E-0011 | {"data": {"worker": {"cpu": 2, "memory\_mb": 2048}, "workers": 4}, "kind": "config", "name": "pool\_graphotay\_64eh", "ts": "2026-04-21T01:10:00Z"} |
| 2026-04-21T05:58:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "worker lost", "pipeline": "pl\_milsal\_767w", "rows": 0, "run\_id": "r000", "start\_ts": "2026-04-21T05:58:00Z", "status": "FAILED"} |
| 2026-04-21T05:59:00Z | E-0004 | {"baseline\_count": 0, "count": 6, "example": "worker 0 of pool\_graphotay\_64eh killed: out of memory, memory\_mb limit 2048 reached (attempt 1)", "first\_seen": "2026-04-21T05:59:00Z", "last\_seen": "2026… |
| 2026-04-21T06:10:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | infra\_config\_change | The reduction of worker memory limit in pool\_graphotay\_64eh caused pipeline execution failure due to out of memory errors. | 0.55 | 0.90 | 1 (E-0004, E-0007) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | An upstream data volume anomaly in ds\_kigra\_5q75.exumb\_ufut caused excessive memory consumption during processing. | 0.15 | 0.03 | 1 (E-0013) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown | The pipeline failure was caused by an undetermined transient internal framework error unrelated to configuration or data. | 0.05 | 0.03 | 1 (E-0004) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-2 | auth\_permissions\_connectivity | Service account creation and permission adjustments restricted access to execution resources, causing job failure. | 0.15 | 0.02 | 1 (E-0008) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The alert is a benign false positive triggered by a transient monitoring glitch while the pipeline completed successfully in the background. | 0.10 | 0.02 | 1 (E-0000) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 7. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:14:15.542397+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:14:15.545252+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:14:15.550105+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:14:15.556659+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milsal\_767w"} |
| 2026-12-26T17:14:15.558221+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milsal\_767w"} |
| 2026-12-26T17:14:15.560930+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pool\_graphotay\_64eh"} |
| 2026-12-26T17:14:15.582492+00:00 | baseline | related\_components | ran | E-0010, E-0011, E-0012, E-0013 | {"entity": "pl\_milsal\_767w"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:14:15.537948+00:00 | run\_start |  |
| 2026-12-26T17:14:15.586113+00:00 | suspect\_tests | 4 possible causes tested by code |
| 2026-12-26T17:14:19.579599+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:14:29.122429+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-26T17:14:32.005259+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-26T17:14:36.353907+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:14:36.357449+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:14:38.738146+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:14:38.741392+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:14:38.742396+00:00 | calibration | confidence 0.9574 (high) |
| 2026-12-26T17:14:50.384947+00:00 | remediation |  |
| 2026-12-26T17:14:50.385783+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-1): timing: it came before the first bad run or measurement (2026-04-21T05:58:00Z) and after the last good one (2026-04-20T05:10:00Z); reach: pool\_graphotay\_64eh is pl\_milsal\_767w itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself
- The problem began at 2026-04-21T05:58:00Z, 0.2 h before the alert; last normal at 2026-04-20T05:10:00Z
- Sign: pl\_milsal\_767w ended with FAILED
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | config of pool\_graphotay\_64eh: worker.memory\_mb 8192 -&gt; 2048 | 2026-04-21T01:10:00Z | timing: passed (it came before the first bad run or measurement (2026-04-21T05:58:00Z) and after the last good one (2026-04-20T05:10:00Z)); reach: passed (pool\_graphotay\_64eh is pl\_milsal\_767w itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0005, E-0007 |
| S-2 | google.iam.admin.v1.CreateServiceAccount on p-k4tx | 2026-04-20T21:10:00Z | timing: passed (it came before the first bad run or measurement (2026-04-21T05:58:00Z) and after the last good one (2026-04-20T05:10:00Z)); reach: unclear (no record connects p-k4tx to pl\_milsal\_767w); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-3 | jobservice.insert on ds\_kigra\_5q75.scratch | 2026-04-20T10:10:00Z | timing: passed (it came before the first bad run or measurement (2026-04-21T05:58:00Z) and after the last good one (2026-04-20T05:10:00Z)); reach: unclear (no record connects ds\_kigra\_5q75.scratch to pl\_milsal\_767w); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-4 | commit be83abc70b23 to docs/runbook.md | 2026-04-20T04:10:00Z | timing: unclear (at least 1 healthy run(s) of pl\_milsal\_767w came after it and before the problem began at 2026-04-21T05:58:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: could not be tested (no record says which version pl\_milsal\_767w ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0006 |

## Diagnosis

- Root cause: The worker memory limit for pool\_graphotay\_64eh was lowered, causing workers to hit out of memory limits and leading to pipeline failure (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: infra\_config\_change
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. The worker memory limit for pool\_graphotay\_64eh was changed from 8192 to 2048
2. Workers of pool\_graphotay\_64eh were killed with out of memory errors
3. The reduction of worker memory limit for pool\_graphotay\_64eh caused workers to be killed for exceeding the out of memory limit during pipeline execution

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Roll back the worker memory limit for pool\_graphotay\_64eh to 8192 MB to prevent out-of-memory worker loss during pipeline pl\_milsal\_767w execution.

- Strategy: rollback
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Restore the worker memory limit to its previous value of 8192 MB

- Component: pool\_graphotay\_64eh (infrastructure)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: The reduction of worker memory limit to 2048 MB caused workers to hit out-of-memory errors and led to pipeline failure
- Based on: C-001, C-002, C-003, C-004, C-005, E-0001, E-0004, E-0007
- Rollback: worker.memory\_mb: 8192 -&gt; 2048
- Validation: Right after the change, read the configuration setting back to confirm it is 8192 MB, and check that the next scheduled run of pipeline pl\_milsal\_767w succeeds

Proposed change (not applied):

```text
worker.memory_mb: 2048 -> 8192
```

### Risks

- Increasing memory allocation will consume more resource pool capacity

### Confirm first

- Confirm that the target worker pool pool\_graphotay\_64eh supports the 8192 MB limit

### Alternatives considered

- Optimizing the pipeline code to use less memory: requires code changes and a longer investigation time

### Information the evidence lacks

None listed.

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| pool\_graphotay\_64eh | would be changed by step 1 |
| pl\_milsal\_767w | raised the alert |
| ds\_kigra\_5q75.korvesro\_d4cu | downstream of the alerting component; may see the effect |
| dash\_zankorkor\_8a6u | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

The worker memory limit for pool\_graphotay\_64eh was changed from 8192 to 2048

Evidence: E-0007

E-0007 (supports):

```text
"diff": [{"after": 2048, "before": 8192, "change": "changed", "path": "worker.memory_mb"}]…"name": "pool_graphotay_64eh"…"ts": "2026-04-21T01:10:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_milsal\_767w failed with error worker lost

Evidence: E-0001

E-0001 (supports):

```text
"error": "worker lost"…"pipeline": "pl_milsal_767w"…"start_ts": "2026-04-21T05:58:00Z"…"status": "FAILED"
```

### C-003 (observation, validator: valid)

Workers of pool\_graphotay\_64eh were killed with out of memory errors

Evidence: E-0004

E-0004 (supports):

```text
"example": "worker 0 of pool_graphotay_64eh killed: out of memory, memory_mb limit 2048 reached (attempt 1)"…"first_seen": "2026-04-21T05:59:00Z"
```

### C-004 (causal_link, validator: valid)

The reduction of worker memory limit for pool\_graphotay\_64eh caused workers to be killed for exceeding the out of memory limit during pipeline execution

Evidence: E-0004, E-0007

E-0007 (supports):

```text
"diff": [{"after": 2048, "before": 8192, "change": "changed", "path": "worker.memory_mb"}]…"name": "pool_graphotay_64eh"…"ts": "2026-04-21T01:10:00Z"
```

E-0004 (supports):

```text
"example": "worker 0 of pool_graphotay_64eh killed: out of memory, memory_mb limit 2048 reached (attempt 1)"…"first_seen": "2026-04-21T05:59:00Z"
```

### C-005 (root_cause, validator: valid)

The worker memory limit for pool\_graphotay\_64eh was lowered, causing workers to hit out of memory limits and leading to pipeline failure

Evidence: E-0007

E-0007 (supports):

```text
"diff": [{"after": 2048, "before": 8192, "change": "changed", "path": "worker.memory_mb"}]…"name": "pool_graphotay_64eh"…"ts": "2026-04-21T01:10:00Z"
```

## Missing evidence

None listed.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"bytes": 27160768, "duration_s": 627, "pipeline": "pl_milsal_767w", "rows": 232177, "run_id": "r009", "start_ts": "2026-04-12T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 588, "pipeline": "pl_milsal_767w", "rows": 231267, "run_id": "r008", "start_ts": "2026-04-13T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 592, "pipeline": "pl_milsal_767w", "rows": 232311, "run_id": "r007", "start_ts": "2026-04-14T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 635, "pipeline": "pl_milsal_767w", "rows": 227250, "run_id": "r006", "start_ts": "2026-04-15T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 599, "pipeline": "pl_milsal_767w", "rows": 228419, "run_id": "r005", "start_ts": "2026-04-16T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 609, "pipeline": "pl_milsal_767w", "rows": 230635, "run_id": "r004", "start_ts": "2026-04-17T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 618, "pipeline": "pl_milsal_767w", "rows": 231597, "run_id": "r003", "start_ts": "2026-04-18T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 637, "pipeline": "pl_milsal_767w", "rows": 231085, "run_id": "r002", "start_ts": "2026-04-19T05:10:00Z", "status": "success"}
{"bytes": 27160768, "duration_s": 592, "pipeline": "pl_milsal_767w", "rows": 231091, "run_id": "r001", "start_ts": "2026-04-20T05:10:00Z", "status": "success"}
{"bytes": 0, "duration_s": 300, "error": "worker lost", "pipeline": "pl_milsal_767w", "rows": 0, "run_id": "r000", "start_ts": "2026-04-21T05:58:00Z", "status": "FAILED"}
summary: {"failed": 1, "first_failed_start_ts": "2026-04-21T05:58:00Z", "last_success_start_ts": "2026-04-20T05:10:00Z", "median_duration_s": 604.0, "runs": 10}
```

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-04-20T06:10:00Z..2026-04-21T07:10:00Z severity>=WARNING
{"baseline_count": 0, "count": 6, "example": "worker 0 of pool_graphotay_64eh killed: out of memory, memory_mb limit 2048 reached (attempt 1)", "first_seen": "2026-04-21T05:59:00Z", "last_seen": "2026-04-21T06:02:00Z", "new_vs_baseline": true, "resources": ["pl_milsal_767w"], "severity": "ERROR", "template": "worker <N> of pool_graphotay_64eh killed: out of memory, memory_mb limit <N> reached (attempt <N>)"}
```

### E-0007 (change\_timeline@1, found)

```text
{"diff": [{"after": 2048, "before": 8192, "change": "changed", "path": "worker.memory_mb"}], "kind": "config", "name": "pool_graphotay_64eh", "previous_ts": "2026-04-01T06:10:00Z", "ts": "2026-04-21T01:10:00Z"}
```

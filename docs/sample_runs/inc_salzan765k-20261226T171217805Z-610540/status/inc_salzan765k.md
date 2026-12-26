# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_salzan765k, revision 1
- Package hash (sha256): `68dd00613ce2ce31e8280a3e27bd51160cc94744d78962945e8e632b02e537f6`

The package follows as it was written, before any decision.

---

# Approval package: inc\_salzan765k

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_milro\_8a4p
- Run: inc\_salzan765k-20261226T171217805Z-610540
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `68dd00613ce2ce31e8280a3e27bd51160cc94744d78962945e8e632b02e537f6`

## Incident summary

Alert on pl\_milro\_8a4p (source: pipeline\_failure, onset: 2026-03-19T06:40:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and failed to publish partition 2026-03-19, which caused downstream pipeline pl\_milro\_8a4p to fail due to missing input Confidence 0.60 (medium), not calibrated.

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
| 2026-03-18T10:40:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_b2cdcd»", "resource": "ds\_torumbfen\_j4pb.scratch", "ts": "2026-03-18T10:40:00Z"} |
| 2026-03-18T10:40:00Z | E-0006 | {"author": "Dev «EMAIL\_b2cdcd»", "files": \[{"path": "requirements-dev.txt", "status": "modified"}\], "message": "Bump linter version", "sha": "2dbb700c186a", "ts": "2026-03-18T10:40:00Z"} |
| 2026-03-18T21:40:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-765k", "ts": "2026-03-18T21:40:00Z"} |
| 2026-03-19T05:10:00Z | E-0004 | {"baseline\_count": 0, "count": 1, "example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published", "first\_seen": "2026-03-19T05:10:00Z", "last\_seen": "… |
| 2026-03-19T06:28:00Z | E-0001 | {"bytes": 0, "duration\_s": 300, "error": "input missing", "pipeline": "pl\_milro\_8a4p", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-19T06:28:00Z", "status": "FAILED"} |
| 2026-03-19T06:29:00Z | E-0004 | {"baseline\_count": 0, "count": 4, "example": "partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk not found, nothing to load (check 1)", "first\_seen": "2026-03-19T06:29:00Z", "last\_seen": "2026-03-19… |
| 2026-03-19T06:40:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | pipeline | Upstream pipeline pl\_salkorlur\_s9dv failed due to a timeout, causing partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk to be missing, which in turn caused downstream pipeline pl\_milro\_8a4p to fail. | 0.70 | 0.90 | 1 (E-0004) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The pipeline failure alert is a temporary monitoring artifact or false positive caused by a delayed partition publication that subsequently succeeded and self-recovered. | 0.10 | 0.05 | 1 (E-0011) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-2 | auth\_permissions\_connectivity | A newly created service account or IAM change on projects/p-765k revoked necessary permissions for pipeline pl\_milro\_8a4p to read from upstream storage or tables. | 0.10 | 0.02 | 1 (E-0008) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown | Pipeline pl\_milro\_8a4p failed due to an undetermined or unclassified transient internal platform fault. | 0.05 | 0.02 | 1 (E-0004) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | schema\_contract | An upstream schema change or contract break in ds\_torumbfen\_j4pb.exvan\_bjyk caused the ingestion step in pl\_milro\_8a4p to fail validation and abort. | 0.05 | 0.01 | 1 (E-0004) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:12:17.836427+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:12:17.845984+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:12:17.855764+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:12:17.885174+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_milro\_8a4p"} |
| 2026-12-26T17:12:17.886852+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_milro\_8a4p"} |
| 2026-12-26T17:12:17.916240+00:00 | baseline | related\_components | ran | E-0009, E-0010, E-0011, E-0012 | {"entity": "pl\_milro\_8a4p"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:12:17.826392+00:00 | run\_start |  |
| 2026-12-26T17:12:17.920161+00:00 | suspect\_tests | 4 possible causes tested by code |
| 2026-12-26T17:12:23.882019+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:12:33.706791+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-26T17:12:35.872815+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-26T17:12:38.251356+00:00 | diagnosis | round 1: 4 claims |
| 2026-12-26T17:12:38.254492+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:12:40.948472+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:12:40.951804+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:12:40.953166+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-26T17:12:56.953772+00:00 | remediation |  |
| 2026-12-26T17:12:56.955031+00:00 | run\_end | outcome PENDING\_APPROVAL |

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

- Root cause: Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and failed to publish partition 2026-03-19, which caused downstream pipeline pl\_milro\_8a4p to fail due to missing input (C-004)
- Is incident: yes
- Severity: sev2
- Failure class: pipeline
- Verifier verdict: upheld
- What limits the confidence: no cited record connects the change to the failure

Causal chain:

1. Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and aborted without publishing partition 2026-03-19
2. Pipeline pl\_milro\_8a4p failed with input missing because partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk was not found
3. Upstream pipeline pl\_salkorlur\_s9dv exceeding its time limit prevented partition 2026-03-19 from being published, causing downstream pipeline pl\_milro\_8a4p to fail due to missing input

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Pipeline pl\_salkorlur\_s9dv exceeded its time limit and failed to publish partition 2026-03-19, causing downstream pipeline pl\_milro\_8a4p to fail due to missing input.

- Strategy: mitigate
- Addresses: C-004
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Review the configuration and timeout limit for pipeline pl\_salkorlur\_s9dv to prevent future timeouts during publication.

- Component: pl\_salkorlur\_s9dv (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and failed to publish partition 2026-03-19
- Based on: C-001, C-004, E-0004
- Rollback: not needed, it changes nothing
- Validation: Check that the timeout limit setting reads correctly as intended

Check:

```text
No change: check timeout configuration for pl_salkorlur_s9dv
```

### Step 2 (immediate): Increase the time limit for the publish step in pipeline pl\_salkorlur\_s9dv to allow partition 2026-03-19 to be published

- Component: pl\_salkorlur\_s9dv (infrastructure)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit of 1800 s and failed to publish partition 2026-03-19, causing downstream failure
- Based on: C-001, C-003, C-004, E-0004
- Rollback: step publish time limit: a person must choose the value -&gt; 1800 s
- Validation: After the next scheduled run, confirm that pipeline pl\_salkorlur\_s9dv succeeds and partition 2026-03-19 is published

Proposed change (not applied):

```text
a person must choose the value
```

### Risks

- Manual rerun without upstream completion will fail again with missing input

### Confirm first

- Confirm that upstream pipeline pl\_salkorlur\_s9dv has successfully published partition 2026-03-19 before triggering downstream runs

### Alternatives considered

- Waiting for automatic retry if configured in the scheduler

### Information the evidence lacks

None listed.

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| pl\_salkorlur\_s9dv | would be changed by step 2 |
| pl\_milro\_8a4p | raised the alert |
| ds\_torumbfen\_j4pb.torgravan\_3dyb | downstream of the alerting component; may see the effect |
| dash\_gradredre\_ytcb | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and aborted without publishing partition 2026-03-19

Evidence: E-0004

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_milro\_8a4p failed with input missing because partition 2026-03-19 of ds\_torumbfen\_j4pb.exvan\_bjyk was not found

Evidence: E-0001, E-0004

E-0001 (supports):

```text
"error": "input missing"…"pipeline": "pl_milro_8a4p"…"start_ts": "2026-03-19T06:28:00Z"…"status": "FAILED"
```

E-0004 (supports):

```text
"example": "partition 2026-03-19 of ds_torumbfen_j4pb.exvan_bjyk not found, nothing to load (check 1)"…"first_seen": "2026-03-19T06:29:00Z"
```

### C-003 (causal_link, validator: valid)

Upstream pipeline pl\_salkorlur\_s9dv exceeding its time limit prevented partition 2026-03-19 from being published, causing downstream pipeline pl\_milro\_8a4p to fail due to missing input

Evidence: E-0004

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"
```

E-0004 (supports):

```text
"example": "partition 2026-03-19 of ds_torumbfen_j4pb.exvan_bjyk not found, nothing to load (check 1)"…"first_seen": "2026-03-19T06:29:00Z"
```

### C-004 (root_cause, validator: valid)

Upstream pipeline pl\_salkorlur\_s9dv exceeded its time limit and failed to publish partition 2026-03-19, which caused downstream pipeline pl\_milro\_8a4p to fail due to missing input

Evidence: E-0004

E-0004 (supports):

```text
"example": "step publish exceeded its time limit of 1800 s, run aborted; partition 2026-03-19 was not published"…"first_seen": "2026-03-19T05:10:00Z"
```

## Missing evidence

- The link is unproven: it could not be shown that pl\_salkorlur\_s9dv affected pl\_milro\_8a4p. No cited record connects them; look for a log entry or run of pl\_milro\_8a4p that names what changed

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

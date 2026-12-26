# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_zantorphoqpn7, revision 1
- Package hash (sha256): `db177900624d2e3137fa884e0210b8e814b6f024ba472c3266ec22ad09bf6956`

The package follows as it was written, before any decision.

---

# Approval package: inc\_zantorphoqpn7

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_tormilpho\_z2z9
- Run: inc\_zantorphoqpn7-20261226T172017642Z-242bd7
- Revision: 1
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `db177900624d2e3137fa884e0210b8e814b6f024ba472c3266ec22ad09bf6956`

## Incident summary

Alert on pl\_tormilpho\_z2z9 (source: data\_quality, onset: 2026-03-18T06:20:00Z). Triage verdict: incident; severity: sev3. Asserted root cause: An upstream partial shard delivery for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pl\_tormilpho\_z2z9 to process fewer rows and write truncated output Confidence 0.95 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: Row count for ds\_nyxtorzan\_ewaq.tayqui\_f5uw dropped sharply
- entity: pl\_tormilpho\_z2z9
- onset: 2026-03-18T06:20:00Z
- severity: HIGH
- source: data\_quality

## Affected components and dependencies

- Alerting component: pl\_tormilpho\_z2z9
- Upstream: ds\_nyxtorzan\_ewaq.lurphotor\_dxxt (depth 1, reads)
- Downstream: ds\_nyxtorzan\_ewaq.tayqui\_f5uw (depth 1, writes), dash\_lurex\_cxgv (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-03-09T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 585, "pipeline": "pl\_tormilpho\_z2z9", "rows": 273269, "run\_id": "r009", "start\_ts": "2026-03-09T05:20:00Z", "status": "success"} |
| 2026-03-10T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 597, "pipeline": "pl\_tormilpho\_z2z9", "rows": 272022, "run\_id": "r008", "start\_ts": "2026-03-10T05:20:00Z", "status": "success"} |
| 2026-03-11T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 638, "pipeline": "pl\_tormilpho\_z2z9", "rows": 273496, "run\_id": "r007", "start\_ts": "2026-03-11T05:20:00Z", "status": "success"} |
| 2026-03-12T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 591, "pipeline": "pl\_tormilpho\_z2z9", "rows": 270934, "run\_id": "r006", "start\_ts": "2026-03-12T05:20:00Z", "status": "success"} |
| 2026-03-13T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 589, "pipeline": "pl\_tormilpho\_z2z9", "rows": 271596, "run\_id": "r005", "start\_ts": "2026-03-13T05:20:00Z", "status": "success"} |
| 2026-03-14T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 621, "pipeline": "pl\_tormilpho\_z2z9", "rows": 272131, "run\_id": "r004", "start\_ts": "2026-03-14T05:20:00Z", "status": "success"} |
| 2026-03-15T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 629, "pipeline": "pl\_tormilpho\_z2z9", "rows": 271991, "run\_id": "r003", "start\_ts": "2026-03-15T05:20:00Z", "status": "success"} |
| 2026-03-16T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 634, "pipeline": "pl\_tormilpho\_z2z9", "rows": 269407, "run\_id": "r002", "start\_ts": "2026-03-16T05:20:00Z", "status": "success"} |
| 2026-03-16T14:20:00Z | E-0006 | {"author": "Dev «EMAIL\_528498»", "files": \[{"path": "config/retries.yaml", "status": "modified"}\], "message": "Bump retry budget", "sha": "92e5f711c022", "ts": "2026-03-16T14:20:00Z"} |
| 2026-03-17T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 595, "pipeline": "pl\_tormilpho\_z2z9", "rows": 271740, "run\_id": "r001", "start\_ts": "2026-03-17T05:20:00Z", "status": "success"} |
| 2026-03-17T10:20:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_528498»", "resource": "ds\_nyxtorzan\_ewaq.scratch", "ts": "2026-03-17T10:20:00Z"} |
| 2026-03-17T21:20:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-qpn7", "ts": "2026-03-17T21:20:00Z"} |
| 2026-03-18T06:00:00Z | E-0004 | {"baseline\_count": 0, "count": 3, "example": "partial batch: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt", "first\_seen": "2026-03-18T06:00:00Z", "last\_seen": "2026-03-18T06:01:00Z", "… |
| 2026-03-18T06:08:00Z | E-0001 | {"bytes": 9955896, "duration\_s": 240, "pipeline": "pl\_tormilpho\_z2z9", "rows": 84372, "run\_id": "r000", "start\_ts": "2026-03-18T06:08:00Z", "status": "success"} |
| 2026-03-18T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | data\_quality | Upstream partial shard batch delivery caused incomplete data loading into the downstream dataset. | 0.51 | 0.85 | 1 (E-0004, E-0012) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-6 | unknown | Catch-all unknown failure mode causing unexplained data volume reduction. | 0.14 | 0.05 | 1 (E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The alert is a benign monitoring artifact or temporary reporting glitch with no actual data loss. | 0.12 | 0.04 | 1 (E-0011) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | Job configuration or partition filter defect caused pl\_tormilpho\_z2z9 to process a partial scan. | 0.08 | 0.02 | 1 (E-0011) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | schema\_contract | Upstream schema alteration caused pipeline to drop unparseable rows. | 0.08 | 0.02 | 1 (E-0011) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | infra\_config\_change | Infrastructure changes or service account modifications restricted pipeline execution capacity. | 0.08 | 0.02 | 1 (E-0008) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:20:17.674129+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:20:17.690918+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:20:17.702136+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:20:17.732251+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-26T17:20:17.734271+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-26T17:20:17.761209+00:00 | baseline | related\_components | ran | E-0009, E-0010, E-0011, E-0012 | {"entity": "pl\_tormilpho\_z2z9"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:20:17.663276+00:00 | run\_start |  |
| 2026-12-26T17:20:17.765256+00:00 | suspect\_tests | 4 possible causes tested by code |
| 2026-12-26T17:20:23.198311+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-26T17:20:29.456821+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:20:31.875285+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T17:20:36.736675+00:00 | diagnosis | round 1: 4 claims |
| 2026-12-26T17:20:36.739777+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:20:41.030167+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:20:41.034620+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:20:41.035682+00:00 | calibration | confidence 0.9546 (high) |
| 2026-12-26T17:20:55.380940+00:00 | remediation |  |
| 2026-12-26T17:20:55.381939+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests: it is not one of the listed changes, but a record about the failure names it, and it is dated no later than the first bad run
- The problem began at 2026-03-18T06:08:00Z, 0.2 h before the alert; last normal at 2026-03-17T05:20:00Z
- Sign: bytes of pl\_tormilpho\_z2z9 is unusual: 9955896, usually 32116060
- Sign: duration\_s of pl\_tormilpho\_z2z9 is unusual: 240, usually 621
- Sign: rows of pl\_tormilpho\_z2z9 is unusual: 84372, usually 272006.5
- Sign: rows\_loaded of ds\_nyxtorzan\_ewaq.tayqui\_f5uw is unusual: 84372, usually 270972.5
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | shards\_received of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt is unusual: 4, usually 12 (since 2026-03-18T06:15:00Z) | 2026-03-18T06:15:00Z | timing: passed (it came before the first bad run or measurement (2026-03-18T06:08:00Z) and after the last good one (2026-03-17T05:20:00Z)); reach: passed (pl\_tormilpho\_z2z9 depends on ds\_nyxtorzan\_ewaq.lurphotor\_dxxt); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0012 |
| S-2 | google.iam.admin.v1.CreateServiceAccount on p-qpn7 | 2026-03-17T21:20:00Z | timing: passed (it came before the first bad run or measurement (2026-03-18T06:08:00Z) and after the last good one (2026-03-17T05:20:00Z)); reach: unclear (no record connects p-qpn7 to pl\_tormilpho\_z2z9); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-3 | jobservice.insert on ds\_nyxtorzan\_ewaq.scratch | 2026-03-17T10:20:00Z | timing: passed (it came before the first bad run or measurement (2026-03-18T06:08:00Z) and after the last good one (2026-03-17T05:20:00Z)); reach: unclear (no record connects ds\_nyxtorzan\_ewaq.scratch to pl\_tormilpho\_z2z9); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-4 | commit 92e5f711c022 to config/retries.yaml | 2026-03-16T14:20:00Z | timing: unclear (at least 1 healthy run(s) of pl\_tormilpho\_z2z9 came after it and before the problem began at 2026-03-18T06:08:00Z, so it did not act at once); reach: unclear (no record shows that pl\_tormilpho\_z2z9 uses these files); version in use: could not be tested (no record says which version pl\_tormilpho\_z2z9 ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |

## Diagnosis

- Root cause: An upstream partial shard delivery for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pl\_tormilpho\_z2z9 to process fewer rows and write truncated output (C-004)
- Is incident: yes
- Severity: sev3
- Failure class: data\_quality
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. Upstream dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt received a partial batch of shards
2. Pipeline pl\_tormilpho\_z2z9 processed fewer rows and bytes during its run
3. Upstream partial shard batch delivery caused pl\_tormilpho\_z2z9 to process fewer rows and truncated output bytes

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Escalate to the upstream provider regarding the partial shard delivery for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt, and monitor pipeline pl\_tormilpho\_z2z9 for subsequent runs.

- Strategy: escalate
- Addresses: C-004
- Risk: low
- Data loss possible: yes
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: data is missing: Pipeline pl\_tormilpho\_z2z9 processed fewer rows (84,372 instead of ~270k) and wrote truncated output bytes (9,955,896 instead of 32,116,060) during run r000 on 2026-03-18. \[E-0001, E-0004\]
- Not repaired by the change: Truncated output bytes and missing rows from run r000 are not automatically backfilled by monitoring or upstream fixes without a manual re-run or backfill.
- Recovery: UNKNOWN: It is not known whether intact upstream data for the missing shards is still retained for backfilling.
- Recovery deadline: none shown by the evidence

### Step 1 (immediate): Ask the upstream provider to investigate why only 4 of 12 shards were delivered for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt as seen in the partial batch warning on 2026-03-18.

- Component: ds\_nyxtorzan\_ewaq.lurphotor\_dxxt (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Who must act: the provider of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
- What to ask for: Please investigate why only 4 of 12 shards were delivered for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt on 2026-03-18 (first seen 2026-03-18T06:00:00Z, count: 3).
- Justification: Upstream partial shard delivery caused pl\_tormilpho\_z2z9 to process fewer rows and write truncated output.
- Based on: C-004, E-0001, E-0004
- Rollback: not needed, it changes nothing
- Validation: After the upstream provider confirms resolution, check that subsequent shard deliveries contain all 12 shards.

Check:

```text
No change on our side. Veritas contacts nobody: a person sends the request.
```

### Step 2 (recovery): Find out how much data is affected and whether it can be recovered

- Component: ds\_nyxtorzan\_ewaq.lurphotor\_dxxt (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Stopping the fault does not repair data that is already missing
- Based on: C-004, E-0001, E-0004
- Rollback: not needed, it changes nothing
- Validation: Confirm that there is a list of the affected period, and for each part of it a source that still holds the data or a note that there is none

Check:

```text
No change. List the days or partitions affected since 2026-03-18T06:08:00Z, and check whether the source, a copy or a backup still holds that data and how long it is kept
```

### Step 3 (durable): Monitor the next scheduled runs of pipeline pl\_tormilpho\_z2z9 to ensure row counts and output bytes return to normal levels once upstream delivers complete shards.

- Component: pl\_tormilpho\_z2z9 (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Pipeline pl\_tormilpho\_z2z9 processed fewer rows and bytes due to upstream partial shard delivery.
- Based on: C-002, C-004, E-0001, E-0004
- Rollback: not needed, it changes nothing
- Validation: Check the run history after the next scheduled execution to verify rows and bytes match historical baselines.

Check:

```text
No change: monitor run history and logs
```

### Risks

- Downstream consumers may use incomplete data from run r000 until a backfill or re-run is performed.

### Confirm first

- Confirm with downstream consumers that the truncated output from run r000 requires remediation.

### Alternatives considered

- Triggering an immediate re-run of pl\_tormilpho\_z2z9 without confirming upstream shard availability, which would result in another truncated run.

### Information the evidence lacks

None listed.

### Changes made by code

None.

### Components affected

| Component | How |
|---|---|
| pl\_tormilpho\_z2z9 | raised the alert |
| ds\_nyxtorzan\_ewaq.tayqui\_f5uw | downstream of the alerting component; may see the effect |
| dash\_lurex\_cxgv | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Upstream dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt received a partial batch of shards

Evidence: E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"…"resources": ["pl_tormilpho_z2z9"]…"severity": "WARNING"
```

### C-002 (observation, validator: valid)

Pipeline pl\_tormilpho\_z2z9 processed fewer rows and bytes during its run

Evidence: E-0001

E-0001 (supports):

```text
"bytes": 9955896…"pipeline": "pl_tormilpho_z2z9"…"rows": 84372…"run_id": "r000"…"start_ts": "2026-03-18T06:08:00Z"…"status": "success"
```

### C-003 (causal_link, validator: valid)

Upstream partial shard batch delivery caused pl\_tormilpho\_z2z9 to process fewer rows and truncated output bytes

Evidence: E-0001, E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"
```

E-0001 (supports):

```text
"bytes": 9955896…"rows": 84372…"run_id": "r000"…"start_ts": "2026-03-18T06:08:00Z"
```

### C-004 (root_cause, validator: valid)

An upstream partial shard delivery for dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pl\_tormilpho\_z2z9 to process fewer rows and write truncated output

Evidence: E-0001, E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"
```

E-0001 (supports):

```text
"bytes": 9955896…"rows": 84372…"run_id": "r000"…"start_ts": "2026-03-18T06:08:00Z"
```

## Missing evidence

- Upstream producer logs explaining why only 4 of 12 shards were sent for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"bytes": 32116060, "duration_s": 585, "pipeline": "pl_tormilpho_z2z9", "rows": 273269, "run_id": "r009", "start_ts": "2026-03-09T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 597, "pipeline": "pl_tormilpho_z2z9", "rows": 272022, "run_id": "r008", "start_ts": "2026-03-10T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 638, "pipeline": "pl_tormilpho_z2z9", "rows": 273496, "run_id": "r007", "start_ts": "2026-03-11T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 591, "pipeline": "pl_tormilpho_z2z9", "rows": 270934, "run_id": "r006", "start_ts": "2026-03-12T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 589, "pipeline": "pl_tormilpho_z2z9", "rows": 271596, "run_id": "r005", "start_ts": "2026-03-13T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 621, "pipeline": "pl_tormilpho_z2z9", "rows": 272131, "run_id": "r004", "start_ts": "2026-03-14T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 629, "pipeline": "pl_tormilpho_z2z9", "rows": 271991, "run_id": "r003", "start_ts": "2026-03-15T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 634, "pipeline": "pl_tormilpho_z2z9", "rows": 269407, "run_id": "r002", "start_ts": "2026-03-16T05:20:00Z", "status": "success"}
{"bytes": 32116060, "duration_s": 595, "pipeline": "pl_tormilpho_z2z9", "rows": 271740, "run_id": "r001", "start_ts": "2026-03-17T05:20:00Z", "status": "success"}
{"bytes": 9955896, "duration_s": 240, "pipeline": "pl_tormilpho_z2z9", "rows": 84372, "run_id": "r000", "start_ts": "2026-03-18T06:08:00Z", "status": "success"}
summary: {"failed": 0, "first_failed_start_ts": null, "last_success_start_ts": "2026-03-18T06:08:00Z", "median_duration_s": 596.0, "runs": 10}
```

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-03-17T06:20:00Z..2026-03-18T07:20:00Z severity>=WARNING
{"baseline_count": 0, "count": 3, "example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt", "first_seen": "2026-03-18T06:00:00Z", "last_seen": "2026-03-18T06:01:00Z", "new_vs_baseline": true, "resources": ["pl_tormilpho_z2z9"], "severity": "WARNING", "template": "partial batch: received <N> of <N> shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"}
```

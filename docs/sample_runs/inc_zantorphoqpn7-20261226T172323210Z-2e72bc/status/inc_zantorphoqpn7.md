# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_zantorphoqpn7, revision 1
- Package hash (sha256): `240d800e30d85cf8cb841eb2214114594e81104878b021d1fba17d452c368512`

The package follows as it was written, before any decision.

---

# Approval package: inc\_zantorphoqpn7

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_tormilpho\_z2z9
- Run: inc\_zantorphoqpn7-20261226T172323210Z-2e72bc
- Revision: 1
- Confidence: 0.99 (high), computed by code, not calibrated
- Content hash (sha256): `240d800e30d85cf8cb841eb2214114594e81104878b021d1fba17d452c368512`

## Incident summary

Alert on pl\_tormilpho\_z2z9 (source: data\_quality, onset: 2026-03-18T06:20:00Z). Triage verdict: incident; severity: sev3. Asserted root cause: Upstream partial batch delivery of shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer rows, leading to a sharp drop in row count for ds\_nyxtorzan\_ewaq.tayqui\_f5uw Confidence 0.99 (high), not calibrated.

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
| 2026-03-16T14:20:00Z | E-0006 | {"author": "Dev «EMAIL\_9e3a45»", "files": \[{"path": "config/retries.yaml", "status": "modified"}\], "message": "Bump retry budget", "sha": "92e5f711c022", "ts": "2026-03-16T14:20:00Z"} |
| 2026-03-17T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 595, "pipeline": "pl\_tormilpho\_z2z9", "rows": 271740, "run\_id": "r001", "start\_ts": "2026-03-17T05:20:00Z", "status": "success"} |
| 2026-03-17T10:20:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_9e3a45»", "resource": "ds\_nyxtorzan\_ewaq.scratch", "ts": "2026-03-17T10:20:00Z"} |
| 2026-03-17T21:20:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-qpn7", "ts": "2026-03-17T21:20:00Z"} |
| 2026-03-18T06:00:00Z | E-0004 | {"baseline\_count": 0, "count": 3, "example": "partial batch: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt", "first\_seen": "2026-03-18T06:00:00Z", "last\_seen": "2026-03-18T06:01:00Z", "… |
| 2026-03-18T06:08:00Z | E-0001 | {"bytes": 9955896, "duration\_s": 240, "pipeline": "pl\_tormilpho\_z2z9", "rows": 84372, "run\_id": "r000", "start\_ts": "2026-03-18T06:08:00Z", "status": "success"} |
| 2026-03-18T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | data\_quality | Upstream partial batch drop in source shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt causes pl\_tormilpho\_z2z9 to process fewer rows. | 0.45 | 0.85 | 1 (E-0004, E-0012) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | Pipeline pl\_tormilpho\_z2z9 logic or execution parameters changed to truncate reads prematurely. | 0.20 | 0.05 | 1 (E-0004) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | infra\_config\_change | Configuration change to retry budgets or timeout limits caused the pipeline to abort shard reading early. | 0.10 | 0.03 | 1 (E-0006) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | Unidentified upstream dependency failure or platform degradation caused incomplete data materialization. | 0.05 | 0.03 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | auth\_permissions\_connectivity | IAM service account creation or permission change restricted read access to part of the upstream data shards. | 0.10 | 0.02 | 1 (E-0008) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown (benign) | The volume drop is a measurement artifact or false alarm from the monitoring layer while actual data was processed normally. | 0.10 | 0.02 | 1 (E-0012) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:23:23.238729+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:23:23.241388+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:23:23.244518+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:23:23.249347+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-26T17:23:23.250898+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-26T17:23:23.267931+00:00 | baseline | related\_components | ran | E-0009, E-0010, E-0011, E-0012 | {"entity": "pl\_tormilpho\_z2z9"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:23:23.232604+00:00 | run\_start |  |
| 2026-12-26T17:23:23.273038+00:00 | suspect\_tests | 4 possible causes tested by code |
| 2026-12-26T17:23:27.830603+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-26T17:23:46.486638+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:23:51.680855+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T17:23:56.574549+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:23:56.577946+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:23:59.397890+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:23:59.402989+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:23:59.404799+00:00 | calibration | confidence 0.9917 (high) |
| 2026-12-26T17:24:10.166840+00:00 | remediation |  |
| 2026-12-26T17:24:10.169317+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-1): timing: it came before the first bad run or measurement (2026-03-18T06:08:00Z) and after the last good one (2026-03-17T05:20:00Z); reach: pl\_tormilpho\_z2z9 depends on ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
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

- Root cause: Upstream partial batch delivery of shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer rows, leading to a sharp drop in row count for ds\_nyxtorzan\_ewaq.tayqui\_f5uw (C-005)
- Is incident: yes
- Severity: sev3
- Failure class: data\_quality
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. Partial batch received: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
2. Pipeline pl\_tormilpho\_z2z9 ran successfully with fewer rows and bytes
3. The upstream partial batch drop in shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer records and load fewer rows into ds\_nyxtorzan\_ewaq.tayqui\_f5uw

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Ask the provider of the dataset why only 4 of 12 shards were delivered in the run at 2026-03-18T06:00:00Z and request redelivery of the missing shards. Monitor pipeline execution logs and shard metrics for pl\_tormilpho\_z2z9 to ensure future batches arrive completely. This stops the fault. It does not repair data that is already affected.

- Strategy: escalate
- Addresses: C-005
- Risk: low
- Data loss possible: yes
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: data is missing: Dataset ds\_nyxtorzan\_ewaq.tayqui\_f5uw received only 84,372 rows instead of the usual ~270,972 rows during the run at 2026-03-18T06:15:00Z due to missing upstream shards. \[E-0004, E-0012\]
- Not repaired by the change: Historical loaded row counts for the affected run window unless an upstream backfill or replay is performed.
- Recovery: UNKNOWN: the cited evidence does not show whether the source, a copy or a backup still holds the data that a recovery would need
- Recovery deadline: none shown by the evidence

### Step 1 (immediate): Ask the provider of the dataset why only 4 of 12 shards were delivered in the run at 2026-03-18T06:00:00Z and request redelivery of the missing shards.

- Component: ds\_nyxtorzan\_ewaq.lurphotor\_dxxt (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Who must act: the provider of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
- What to ask for: Please investigate why only 4 of 12 shards were received for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt starting at 2026-03-18T06:00:00Z, and provide the remaining 8 shards.
- Justification: Upstream partial batch delivery caused the pipeline to process fewer rows and load fewer rows into ds\_nyxtorzan\_ewaq.tayqui\_f5uw.
- Based on: C-001, C-002, C-004, C-005, E-0001, E-0004, E-0012
- Rollback: not needed, it changes nothing
- Validation: Check whether the missing shards are redelivered and the shards\_received metric returns to 12.

Check:

```text
No change on our side. Veritas contacts nobody: a person sends the request.
```

### Step 2 (recovery): No change: check dataset load logs and row counts after upstream redelivery

- Component: ds\_nyxtorzan\_ewaq.tayqui\_f5uw (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Dataset ds\_nyxtorzan\_ewaq.tayqui\_f5uw suffered a sharp drop in row count due to the partial upstream batch.
- Based on: C-002, C-005, E-0004, E-0012
- Rollback: not needed, it changes nothing
- Validation: Check that subsequent runs load the usual row count levels (~270,972 rows).

Check:

```text
No change: check dataset load logs and row counts after upstream redelivery
```

### Step 3 (durable): Monitor pipeline execution logs and shard metrics for pl\_tormilpho\_z2z9 to ensure future batches arrive completely.

- Component: pl\_tormilpho\_z2z9 (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Pipeline pl\_tormilpho\_z2z9 processed fewer records due to the upstream partial batch drop.
- Based on: C-001, C-003, C-004, E-0001, E-0004, E-0012
- Rollback: not needed, it changes nothing
- Validation: Check that subsequent scheduled runs process the expected number of rows and bytes without partial batch warnings.

Check:

```text
No change: monitor subsequent runs of pipeline pl_tormilpho_z2z9
```

### Risks

- Downstream consumers may read incomplete data until upstream shards are redelivered and backfilled.

### Confirm first

- Confirm contact details for the provider of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt.

### Alternatives considered

- Rerunning pipeline pl\_tormilpho\_z2z9 locally without upstream redelivery: this would not recover the missing source shards or rows.

### Information the evidence lacks

None listed.

### Changes made by code

- code removed from the summary that this change repairs data, or a time limit that no record shows

### Components affected

| Component | How |
|---|---|
| pl\_tormilpho\_z2z9 | raised the alert |
| ds\_nyxtorzan\_ewaq.tayqui\_f5uw | downstream of the alerting component; may see the effect |
| dash\_lurex\_cxgv | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Partial batch received: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt

Evidence: E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"…"resources": ["pl_tormilpho_z2z9"]…"severity": "WARNING"
```

### C-002 (observation, validator: valid)

Dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt shards\_received dropped to 4

Evidence: E-0012

E-0012 (supports):

```text
"component": "ds_nyxtorzan_ewaq.lurphotor_dxxt"…"measure": "shards_received"…"newest": 4…"newest_ts": "2026-03-18T06:15:00Z"
```

### C-003 (observation, validator: valid)

Pipeline pl\_tormilpho\_z2z9 ran successfully with fewer rows and bytes

Evidence: E-0001

E-0001 (supports):

```text
"bytes": 9955896…"pipeline": "pl_tormilpho_z2z9"…"rows": 84372…"run_id": "r000"…"start_ts": "2026-03-18T06:08:00Z"…"status": "success"
```

### C-004 (causal_link, validator: valid)

The upstream partial batch drop in shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer records and load fewer rows into ds\_nyxtorzan\_ewaq.tayqui\_f5uw

Evidence: E-0001, E-0004, E-0012

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"…"resources": ["pl_tormilpho_z2z9"]
```

E-0012 (supports):

```text
"component": "ds_nyxtorzan_ewaq.lurphotor_dxxt"…"newest": 4
```

E-0001 (supports):

```text
"bytes": 9955896…"pipeline": "pl_tormilpho_z2z9"…"rows": 84372…"start_ts": "2026-03-18T06:08:00Z"
```

### C-005 (root_cause, validator: valid)

Upstream partial batch delivery of shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer rows, leading to a sharp drop in row count for ds\_nyxtorzan\_ewaq.tayqui\_f5uw

Evidence: E-0004, E-0012

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"
```

E-0012 (supports):

```text
"component": "ds_nyxtorzan_ewaq.lurphotor_dxxt"…"newest": 4
```

## Missing evidence

- Upstream ingestion logs for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt to determine why only 4 of 12 shards arrived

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

### E-0012 (related\_components@1, found)

```text
{"component": "ds_nyxtorzan_ewaq.lurphotor_dxxt", "direction": "down", "first_unusual_ts": "2026-03-18T06:15:00Z", "last_usual_ts": "2026-03-17T05:20:00Z", "measure": "shards_received", "newest": 4, "newest_ts": "2026-03-18T06:15:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-13T05:20:00Z", 12], ["2026-03-14T05:20:00Z", 12], ["2026-03-15T05:20:00Z", 12], ["2026-03-16T05:20:00Z", 12], ["2026-03-17T05:20:00Z", 12], ["2026-03-18T06:15:00Z", 4]], "seen_before": [], "state": "unusual", "usual": 12}
{"component": "ds_nyxtorzan_ewaq.tayqui_f5uw", "direction": "down", "first_unusual_ts": "2026-03-18T06:15:00Z", "last_usual_ts": "2026-03-17T05:20:00Z", "measure": "rows_loaded", "newest": 84372, "newest_ts": "2026-03-18T06:15:00Z", "pattern": "step", "points": 15, "recent": [["2026-03-13T05:20:00Z", 266673], ["2026-03-14T05:20:00Z", 270297], ["2026-03-15T05:20:00Z", 274166], ["2026-03-16T05:20:00Z", 264594], ["2026-03-17T05:20:00Z", 270506], ["2026-03-18T06:15:00Z", 84372]], "seen_before": [], "state": "unusual", "usual": 270972.5}
```

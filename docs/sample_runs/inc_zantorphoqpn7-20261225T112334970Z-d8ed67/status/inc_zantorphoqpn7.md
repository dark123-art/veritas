# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_zantorphoqpn7, revision 1
- Package hash (sha256): `5b19b03d85204033c312d1edeadab5f9ddd5de5b829bbe707ecdbe7e4b883618`

The package follows as it was written, before any decision.

---

# Approval package: inc\_zantorphoqpn7

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_tormilpho\_z2z9
- Run: inc\_zantorphoqpn7-20261225T112334970Z-d8ed67
- Revision: 1
- Confidence: 0.99 (high), computed by code, not calibrated
- Content hash (sha256): `5b19b03d85204033c312d1edeadab5f9ddd5de5b829bbe707ecdbe7e4b883618`

## Incident summary

Alert on pl\_tormilpho\_z2z9 (source: data\_quality, onset: 2026-03-18T06:20:00Z). Triage verdict: incident; severity: sev3. Asserted root cause: Upstream partial batch of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to output significantly fewer rows Confidence 0.99 (high), not calibrated.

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
| 2026-03-17T05:20:00Z | E-0001 | {"bytes": 32116060, "duration\_s": 595, "pipeline": "pl\_tormilpho\_z2z9", "rows": 271740, "run\_id": "r001", "start\_ts": "2026-03-17T05:20:00Z", "status": "success"} |
| 2026-03-17T10:20:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_5ba01c»", "resource": "ds\_nyxtorzan\_ewaq.scratch", "ts": "2026-03-17T10:20:00Z"} |
| 2026-03-17T21:20:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:platform-bot", "resource": "projects/p-qpn7", "ts": "2026-03-17T21:20:00Z"} |
| 2026-03-18T06:00:00Z | E-0004 | {"baseline\_count": 0, "count": 3, "example": "partial batch: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt", "first\_seen": "2026-03-18T06:00:00Z", "last\_seen": "2026-03-18T06:01:00Z", "… |
| 2026-03-18T06:08:00Z | E-0001 | {"bytes": 9955896, "duration\_s": 240, "pipeline": "pl\_tormilpho\_z2z9", "rows": 84372, "run\_id": "r000", "start\_ts": "2026-03-18T06:08:00Z", "status": "success"} |
| 2026-03-18T06:20:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | data\_quality | Upstream data volume anomaly caused by incomplete shard generation for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt. | 0.40 | 0.85 | 1 (E-0004) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | Pipeline orchestration or execution logic defect truncated the job run prematurely. | 0.10 | 0.05 | 1 (E-0001) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | api\_rate\_limit\_dependency | External storage or API dependency failure caused incomplete data retrieval. | 0.10 | 0.04 | 1 (E-0004) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | Unknown or unclassified system failure mode causing the observed row count discrepancy. | 0.30 | 0.04 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | schema\_contract | Schema contract violation caused silent row dropping during transformation. | 0.05 | 0.01 | 1 (E-0006) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | Transient anomaly or benign variance that naturally resolved or was part of a planned partial schedule. | 0.05 | 0.01 | 1 (E-0001) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 6. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-25T11:23:34.994596+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-25T11:23:34.996736+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-25T11:23:34.999565+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-25T11:23:35.003961+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-25T11:23:35.006376+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_tormilpho\_z2z9"} |
| 2026-12-25T11:24:07.025980+00:00 | verifier | schema\_diff | ran | E-0009 | {"entity": "ds\_nyxtorzan\_ewaq.lurphotor\_dxxt", "last\_good": "2026-03-17T05:20:00Z", "window\_end": "2026-03-18T07:20:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-25T11:23:34.990502+00:00 | run\_start |  |
| 2026-12-25T11:23:37.988270+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-25T11:23:51.646720+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-25T11:23:57.508648+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-25T11:24:03.991649+00:00 | diagnosis | round 1: 4 claims |
| 2026-12-25T11:24:11.642811+00:00 | verifier | round 1: verdict upheld |
| 2026-12-25T11:24:11.644314+00:00 | calibration | confidence 0.9917 (high) |
| 2026-12-25T11:24:17.763948+00:00 | remediation |  |
| 2026-12-25T11:24:17.765254+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Diagnosis

- Root cause: Upstream partial batch of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to output significantly fewer rows (C-004)
- Is incident: yes
- Severity: sev3
- Failure class: data\_quality
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. A warning was logged indicating partial batch: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
2. Pipeline pl\_tormilpho\_z2z9 experienced a drop in row count during run\_id r000
3. The upstream partial batch of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer rows during run\_id r000

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Escalate the missing upstream shards issue to the owner of the upstream dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt and monitor subsequent pipeline runs.

- Strategy: escalate
- Addresses: C-004
- Risk: low
- Data loss possible: no
- Written by: a model, then checked by code

### Step 1 (immediate): Monitor the next scheduled runs of pipeline pl\_tormilpho\_z2z9 for row count recovery once the upstream shards are delivered.

- Component: pl\_tormilpho\_z2z9 (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Tracking subsequent runs confirms whether the upstream data quality issue has been resolved.
- Based on: C-001, C-003, C-004, E-0001, E-0002, E-0004
- Rollback: not needed, it changes nothing
- Validation: Verify that row counts return to the typical baseline of approximately 270,000 rows.

Check:

```text
No change: check the run_history metrics for row count and status on subsequent scheduled runs.
```

### Step 2 (immediate): Contact the owner of the upstream dataset to report missing shards and request investigation into why only 4 of 12 shards were received.

- Component: ds\_nyxtorzan\_ewaq.lurphotor\_dxxt (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Who must act: the owner of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt
- What to ask for: Investigate why ds\_nyxtorzan\_ewaq.lurphotor\_dxxt delivered only 4 of 12 shards starting at 2026-03-18T06:00:00Z, and ensure all 12 shards are delivered for future runs.
- Justification: Pipeline pl\_tormilpho\_z2z9 processed fewer rows because upstream dataset ds\_nyxtorzan\_ewaq.lurphotor\_dxxt delivered a partial batch of 4 of 12 shards.
- Based on: C-002, C-003, C-004, E-0001, E-0002, E-0004
- Rollback: not needed, it changes nothing
- Validation: Check if upstream shard generation is restored in subsequent log warnings for pl\_tormilpho\_z2z9.

Check:

```text
No change on our side. Veritas contacts nobody: a person sends the request.
```

### Risks

- Downstream consumers may temporarily read incomplete data until the upstream shards are reprocessed and the pipeline runs again.

### Confirm first

- Confirm that downstream consumers of pl\_tormilpho\_z2z9 are notified about the lower row count in run\_id r000.

### Alternatives considered

- Rerunning the pipeline immediately: not preferred because the upstream dependency still only has 4 of 12 shards available.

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

Pipeline pl\_tormilpho\_z2z9 experienced a drop in row count during run\_id r000

Evidence: E-0001

E-0001 (supports):

```text
{"bytes": 9955896, "duration_s": 240, "pipeline": "pl_tormilpho_z2z9", "rows": 84372, "run_id": "r000", "start_ts": "2026-03-18T06:08:00Z", "status": "success"}
```

### C-002 (observation, validator: valid)

A warning was logged indicating partial batch: received 4 of 12 shards for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt

Evidence: E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"…"last_seen": "2026-03-18T06:01:00Z"…"severity": "WARNING"
```

### C-003 (causal_link, validator: valid)

The upstream partial batch of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to process fewer rows during run\_id r000

Evidence: E-0001, E-0002, E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"
```

E-0001 (supports):

```text
{"bytes": 9955896, "duration_s": 240, "pipeline": "pl_tormilpho_z2z9", "rows": 84372, "run_id": "r000", "start_ts": "2026-03-18T06:08:00Z", "status": "success"}
```

E-0002 (supports):

```text
"entity": "ds_nyxtorzan_ewaq.lurphotor_dxxt"…"via": "pl_tormilpho_z2z9"
```

### C-004 (root_cause, validator: valid)

Upstream partial batch of ds\_nyxtorzan\_ewaq.lurphotor\_dxxt caused pipeline pl\_tormilpho\_z2z9 to output significantly fewer rows

Evidence: E-0001, E-0004

E-0004 (supports):

```text
"example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"…"first_seen": "2026-03-18T06:00:00Z"
```

E-0001 (supports):

```text
"rows": 84372…"run_id": "r000"…"start_ts": "2026-03-18T06:08:00Z"
```

## Missing evidence

- Upstream producer logs for ds\_nyxtorzan\_ewaq.lurphotor\_dxxt shards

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

### E-0002 (lineage@1, found)

```text
upstream of pl_tormilpho_z2z9:
{"depth": 1, "direction": "upstream", "entity": "ds_nyxtorzan_ewaq.lurphotor_dxxt", "kind": "reads", "via": "pl_tormilpho_z2z9"}
```

### E-0004 (error\_cluster@2, found)

```text
log clusters 2026-03-17T06:20:00Z..2026-03-18T07:20:00Z severity>=WARNING
{"baseline_count": 0, "count": 3, "example": "partial batch: received 4 of 12 shards for ds_nyxtorzan_ewaq.lurphotor_dxxt", "first_seen": "2026-03-18T06:00:00Z", "last_seen": "2026-03-18T06:01:00Z", "new_vs_baseline": true, "resources": ["pl_tormilpho_z2z9"], "severity": "WARNING", "template": "partial batch: received <N> of <N> shards for ds_nyxtorzan_ewaq.lurphotor_dxxt"}
```

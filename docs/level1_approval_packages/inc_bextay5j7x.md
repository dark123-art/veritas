# Approval package: inc\_bextay5j7x

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_milrolur\_w7wu
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `acea0ea60af1fcdd1d56b79dff93b33e452fbee3e5d4e68b3afe55e176ba3afb`

## Incident summary

Alert on pl\_milrolur\_w7wu (source: pipeline\_failure, onset: 2026-03-02T06:10:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: An upstream schema change modifying amount\_cents from INT64 to STRING caused the row parsing failure in pipeline pl\_milrolur\_w7wu Confidence 0.60 (medium), not calibrated.

Source of the sections up to the diagnosis: rebuilt from the saved result, its trace and the incident's input files.

## Initial signal

- alert\_text: pl\_milrolur\_w7wu failed: load error into ds\_quiro\_zz8g.bexlur\_r772
- entity: pl\_milrolur\_w7wu
- onset: 2026-03-02T06:10:00Z
- severity: HIGH
- source: pipeline\_failure

## Affected components and dependencies

- Alerting component: pl\_milrolur\_w7wu
- Upstream: ds\_quiro\_zz8g.robexdre\_vqsq (depth 1, reads)
- Downstream: ds\_quiro\_zz8g.bexlur\_r772 (depth 1, writes), dash\_milbexvan\_4wyq (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from only the evidence referenced by a claim; the run's other evidence was not saved. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-02-21T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 624, "pipeline": "pl\_milrolur\_w7wu", "rows": 241142, "run\_id": "r009", "start\_ts": "2026-02-21T05:10:00Z", "status": "success"} |
| 2026-02-22T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 633, "pipeline": "pl\_milrolur\_w7wu", "rows": 241249, "run\_id": "r008", "start\_ts": "2026-02-22T05:10:00Z", "status": "success"} |
| 2026-02-23T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 624, "pipeline": "pl\_milrolur\_w7wu", "rows": 240786, "run\_id": "r007", "start\_ts": "2026-02-23T05:10:00Z", "status": "success"} |
| 2026-02-24T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 619, "pipeline": "pl\_milrolur\_w7wu", "rows": 240430, "run\_id": "r006", "start\_ts": "2026-02-24T05:10:00Z", "status": "success"} |
| 2026-02-25T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 605, "pipeline": "pl\_milrolur\_w7wu", "rows": 242111, "run\_id": "r005", "start\_ts": "2026-02-25T05:10:00Z", "status": "success"} |
| 2026-02-26T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 635, "pipeline": "pl\_milrolur\_w7wu", "rows": 236946, "run\_id": "r004", "start\_ts": "2026-02-26T05:10:00Z", "status": "success"} |
| 2026-02-27T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 583, "pipeline": "pl\_milrolur\_w7wu", "rows": 236834, "run\_id": "r003", "start\_ts": "2026-02-27T05:10:00Z", "status": "success"} |
| 2026-02-28T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 628, "pipeline": "pl\_milrolur\_w7wu", "rows": 242356, "run\_id": "r002", "start\_ts": "2026-02-28T05:10:00Z", "status": "success"} |
| 2026-03-01T05:10:00Z | E-0001 | {"bytes": 28273036, "duration\_s": 639, "pipeline": "pl\_milrolur\_w7wu", "rows": 241307, "run\_id": "r001", "start\_ts": "2026-03-01T05:10:00Z", "status": "success"} |
| 2026-03-02T03:10:00Z | E-0006 | {"diff": \[{"after": "STRING", "before": "INT64", "change": "changed", "path": "columns.amount\_cents.type"}\], "kind": "schema", "name": "ds\_quiro\_zz8g.robexdre\_vqsq", "previous\_ts": "2026-02-10T06:10:0… |
| 2026-03-02T05:58:00Z | E-0001 | {"bytes": 0, "duration\_s": 41, "error": "row parse failure", "pipeline": "pl\_milrolur\_w7wu", "rows": 0, "run\_id": "r000", "start\_ts": "2026-03-02T05:58:00Z", "status": "FAILED"} |
| 2026-03-02T05:59:00Z | E-0008 | {"baseline\_count": 0, "count": 30, "example": "Failed to parse column 'amount\_cents': expected INT64 got STRING at row 44043", "first\_seen": "2026-03-02T05:59:00Z", "last\_seen": "2026-03-02T06:02:23Z"… |
| 2026-03-02T06:10:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | schema\_contract | not available | 0.40 | 0.92 | 3 (E-0001, E-0006, E-0007, E-0008) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | data\_quality | not available | 0.15 | 0.02 | 3 (E-0001, E-0006, E-0008) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | sql\_transform | not available | 0.15 | 0.02 | 3 (E-0001, E-0006) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | pipeline | not available | 0.10 | 0.02 | 2 (E-0001, E-0008) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | not available | 0.10 | 0.01 | 2 (E-0001, E-0008) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown (benign) | not available | 0.10 | 0.01 | 3 (E-0001, E-0006) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 5. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-22T11:58:20.367244+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-22T11:58:20.371952+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-22T11:58:54.493009+00:00 | step 1 | change\_timeline | ran | E-0004, E-0005, E-0006 | {"entity": "pl\_milrolur\_w7wu", "window\_end": "2026-03-02T07:10:00Z", "window\_start": "2026-03-01T05:10:00Z"} |
| 2026-12-22T11:58:54.493009+00:00 | step 1 | schema\_diff | ran | E-0007 | {"entity": "ds\_quiro\_zz8g.robexdre\_vqsq", "last\_good": "2026-03-01T05:10:00Z", "window\_end": "2026-03-02T07:10:00Z", "window\_start": "2026-03-01T05:10:00Z"} |
| 2026-12-22T11:58:57.474603+00:00 | step 2 | error\_cluster | ran | E-0008 | {"baseline\_end": "2026-03-01T07:10:00Z", "baseline\_start": "2026-02-28T07:10:00Z", "entity": "pl\_milrolur\_w7wu", "min\_severity": "ERROR", "top": 5, "window\_end": "2026-03-02T07:10:00Z", "window\_start": "2026-03-01T06:10:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-22T11:58:20.359668+00:00 | run\_start |  |
| 2026-12-22T11:58:29.051698+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-22T11:58:41.969731+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-22T11:58:54.493009+00:00 | step | step 1: probe; 6 posterior updates accepted, 0 rejected |
| 2026-12-22T11:58:57.474603+00:00 | step | step 2: probe; 4 posterior updates accepted, 0 rejected |
| 2026-12-22T11:59:09.173010+00:00 | step | step 3: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-22T11:59:24.064476+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-22T11:59:29.914634+00:00 | verifier | round 1: verdict upheld |
| 2026-12-22T11:59:29.916346+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-22T11:59:29.917892+00:00 | missing\_evidence\_pruned |  |
| 2026-12-22T11:59:29.918443+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Diagnosis

- Root cause: An upstream schema change modifying amount\_cents from INT64 to STRING caused the row parsing failure in pipeline pl\_milrolur\_w7wu (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: schema\_contract
- Verifier verdict: upheld
- Confidence caps applied: temporal\_precedence\_not\_verified

Causal chain:

1. The schema type for columns.amount\_cents.type changed from INT64 to STRING
2. Pipeline pl\_milrolur\_w7wu failed with a row parse failure
3. Changing the schema of upstream dataset ds\_quiro\_zz8g.robexdre\_vqsq caused pipeline pl\_milrolur\_w7wu to encounter a row parse failure due to type mismatch

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

The schema type for columns.amount\_cents.type changed from INT64 to STRING

Evidence: E-0006

E-0006 (supports):

```text
schema
```

### C-002 (observation, validator: valid)

Pipeline pl\_milrolur\_w7wu failed with a row parse failure

Evidence: E-0001

E-0001 (supports):

```text
{"bytes": 0, "duration_s": 41, "error": "row parse failure", "pipeline": "pl_milrolur_w7wu", "rows": 0, "run_id": "r000", "start_ts": "2026-03-02T05:58:00Z", "status": "FAILED"}
```

### C-003 (observation, validator: valid)

Logs showed Failed to parse column amount\_cents: expected INT64 got STRING at row 44043

Evidence: E-0008

E-0008 (supports):

```text
Failed to parse column 'amount_cents': expected INT64 got STRING at row 44043
```

### C-004 (causal_link, validator: valid)

Changing the schema of upstream dataset ds\_quiro\_zz8g.robexdre\_vqsq caused pipeline pl\_milrolur\_w7wu to encounter a row parse failure due to type mismatch

Evidence: E-0006, E-0008

E-0006 (supports):

```text
columns.amount_cents.type
```

E-0008 (supports):

```text
Failed to parse column 'amount_cents': expected INT64 got STRING at row 44043
```

### C-005 (root_cause, validator: valid)

An upstream schema change modifying amount\_cents from INT64 to STRING caused the row parsing failure in pipeline pl\_milrolur\_w7wu

Evidence: E-0006, E-0008

E-0006 (supports):

```text
columns.amount_cents.type
```

E-0008 (supports):

```text
Failed to parse column 'amount_cents': expected INT64 got STRING at row 44043
```

## Missing evidence

None listed.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"bytes": 28273036, "duration_s": 624, "pipeline": "pl_milrolur_w7wu", "rows": 241142, "run_id": "r009", "start_ts": "2026-02-21T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 633, "pipeline": "pl_milrolur_w7wu", "rows": 241249, "run_id": "r008", "start_ts": "2026-02-22T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 624, "pipeline": "pl_milrolur_w7wu", "rows": 240786, "run_id": "r007", "start_ts": "2026-02-23T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 619, "pipeline": "pl_milrolur_w7wu", "rows": 240430, "run_id": "r006", "start_ts": "2026-02-24T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 605, "pipeline": "pl_milrolur_w7wu", "rows": 242111, "run_id": "r005", "start_ts": "2026-02-25T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 635, "pipeline": "pl_milrolur_w7wu", "rows": 236946, "run_id": "r004", "start_ts": "2026-02-26T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 583, "pipeline": "pl_milrolur_w7wu", "rows": 236834, "run_id": "r003", "start_ts": "2026-02-27T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 628, "pipeline": "pl_milrolur_w7wu", "rows": 242356, "run_id": "r002", "start_ts": "2026-02-28T05:10:00Z", "status": "success"}
{"bytes": 28273036, "duration_s": 639, "pipeline": "pl_milrolur_w7wu", "rows": 241307, "run_id": "r001", "start_ts": "2026-03-01T05:10:00Z", "status": "success"}
{"bytes": 0, "duration_s": 41, "error": "row parse failure", "pipeline": "pl_milrolur_w7wu", "rows": 0, "run_id": "r000", "start_ts": "2026-03-02T05:58:00Z", "status": "FAILED"}
summary: {"failed": 1, "first_failed_start_ts": "2026-03-02T05:58:00Z", "last_success_start_ts": "2026-03-01T05:10:00Z", "median_duration_s": 624.0, "runs": 10}
```

### E-0006 (change\_timeline@1, found)

```text
{"diff": [{"after": "STRING", "before": "INT64", "change": "changed", "path": "columns.amount_cents.type"}], "kind": "schema", "name": "ds_quiro_zz8g.robexdre_vqsq", "previous_ts": "2026-02-10T06:10:00Z", "ts": "2026-03-02T03:10:00Z"}
```

### E-0008 (error\_cluster@1, found)

```text
log clusters 2026-03-01T06:10:00Z..2026-03-02T07:10:00Z severity>=ERROR
{"baseline_count": 0, "count": 30, "example": "Failed to parse column 'amount_cents': expected INT64 got STRING at row 44043", "first_seen": "2026-03-02T05:59:00Z", "last_seen": "2026-03-02T06:02:23Z", "new_vs_baseline": true, "template": "Failed to parse column <S>: expected INT64 got STRING at row <N>"}
```

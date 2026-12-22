# Approval package: inc\_bextay5j7x

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_milrolur\_w7wu
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `ee7254c9d14766f4df0150ddfe24873f17f1bd38b3ed6eabd6f349e40b1e6601`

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

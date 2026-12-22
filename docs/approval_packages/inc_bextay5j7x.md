# Approval package: inc\_bextay5j7x

**Status: pending approval**

> No remediation is proposed or applied in Level 1.
> There is no approve command yet: this package cannot be approved or rejected through Veritas.

- Entity: pl\_milrolur\_w7wu
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `1bbd93f86d92b618401528efaf4e9ce7b451808b06e744524882d293f5aa1290`

## Diagnosis

- Root cause: An upstream schema change altering the amount\_cents column type caused pipeline pl\_milrolur\_w7wu to fail with a row parse failure (C-005)
- Is incident: yes
- Severity: sev3
- Failure class: schema\_contract
- Verifier verdict: upheld
- Confidence caps applied: temporal\_precedence\_not\_verified

Causal chain:

1. The schema of ds\_quiro\_zz8g.robexdre\_vqsq changed where columns.amount\_cents.type went from INT64 to STRING
2. Pipeline pl\_milrolur\_w7wu failed on 2026-03-02T05:58:00Z with a row parse failure
3. The type change of columns.amount\_cents in ds\_quiro\_zz8g.robexdre\_vqsq caused pipeline pl\_milrolur\_w7wu to encounter a row parse failure

## Claims

### C-001 (observation, validator: valid)

Pipeline pl\_milrolur\_w7wu failed on 2026-03-02T05:58:00Z with a row parse failure

Evidence: E-0001

Quotes were not recorded in this saved result.

### C-002 (observation, validator: valid)

The schema of ds\_quiro\_zz8g.robexdre\_vqsq changed where columns.amount\_cents.type went from INT64 to STRING

Evidence: E-0004

Quotes were not recorded in this saved result.

### C-003 (observation, validator: valid)

Table ds\_quiro\_zz8g.robexdre\_vqsq had its table patched at 2026-03-02T03:10:00Z

Evidence: E-0005

Quotes were not recorded in this saved result.

### C-004 (causal_link, validator: valid)

The type change of columns.amount\_cents in ds\_quiro\_zz8g.robexdre\_vqsq caused pipeline pl\_milrolur\_w7wu to encounter a row parse failure

Evidence: E-0001, E-0004

Quotes were not recorded in this saved result.

### C-005 (root_cause, validator: valid)

An upstream schema change altering the amount\_cents column type caused pipeline pl\_milrolur\_w7wu to fail with a row parse failure

Evidence: E-0001, E-0004

Quotes were not recorded in this saved result.

## Missing evidence

None listed.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001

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

### E-0004

```text
schema_diff ds_quiro_zz8g.robexdre_vqsq last_good=2026-03-01T05:10:00Z now=2026-03-02T07:10:00Z
snapshots: before=2026-02-10T06:10:00Z after=2026-03-02T03:10:00Z
columns.amount_cents.type: INT64 -> STRING (changed)
```

Evidence text not recorded in this saved result: E-0005

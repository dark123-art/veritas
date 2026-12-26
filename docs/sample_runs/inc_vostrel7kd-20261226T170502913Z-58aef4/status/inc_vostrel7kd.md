# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_vostrel7kd, revision 1
- Package hash (sha256): `250f961651a54ca8059342fd80b8f3ccdbde26e90afe43d02a5a0799fc9e913f`

The package follows as it was written, before any decision.

---

# Approval package: inc\_vostrel7kd

**Status: no action needed**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_chubdorn\_w2xs
- Run: inc\_vostrel7kd-20261226T170502913Z-58aef4
- Revision: 1
- Confidence: 1.00 (high), computed by code, not calibrated
- Content hash (sha256): `250f961651a54ca8059342fd80b8f3ccdbde26e90afe43d02a5a0799fc9e913f`

## Incident summary

Alert on pl\_chubdorn\_w2xs (source: data\_quality, onset: 2026-06-11T05:10:00Z). Triage verdict: not\_incident; severity: none. A benign explanation was cited and upheld by the verifier; no action needed. Confidence 1.00 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: ds\_frelgat\_5ymc.lindwex\_t4ka received only 17% of its usual number of rows
- entity: pl\_chubdorn\_w2xs
- onset: 2026-06-11T05:10:00Z
- severity: HIGH
- source: data\_quality

## Affected components and dependencies

- Alerting component: pl\_chubdorn\_w2xs
- Upstream: ds\_frelgat\_5ymc.mopstrig\_h7ne (depth 1, reads), ref\_trunvel\_6rjd (depth 2, describes)
- Downstream: ds\_frelgat\_5ymc.lindwex\_t4ka (depth 1, writes), dash\_borsquel\_8ugp (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-01-12T09:00:00Z | E-0011 | {"data": {"always\_open": \["s04"\], "closed\_dates": \["2026-06-10", "2026-10-07"\], "closed\_weekdays": \["SUN"\], "sites": \["s01", "s02", "s03", "s04", "s05", "s06"\]}, "kind": "config", "name": "ref\_trunvel… |
| 2026-05-19T11:20:00Z | E-0006 | {"author": "Omar «EMAIL\_cccebe»", "files": \[{"path": "transforms/pl\_chubdorn\_w2xs.sql", "status": "modified"}\], "message": "Write load date as DATE", "sha": "b94dce0acf25", "ts": "2026-05-19T11:20:00Z… |
| 2026-06-02T05:00:00Z | E-0001 | {"duration\_s": 409, "pipeline": "pl\_chubdorn\_w2xs", "rows": 239757, "run\_id": "x006", "start\_ts": "2026-06-02T05:00:00Z", "status": "success"} |
| 2026-06-03T05:00:00Z | E-0001 | {"duration\_s": 415, "pipeline": "pl\_chubdorn\_w2xs", "rows": 237036, "run\_id": "x007", "start\_ts": "2026-06-03T05:00:00Z", "status": "success"} |
| 2026-06-04T05:00:00Z | E-0001 | {"duration\_s": 413, "pipeline": "pl\_chubdorn\_w2xs", "rows": 239788, "run\_id": "x008", "start\_ts": "2026-06-04T05:00:00Z", "status": "success"} |
| 2026-06-04T10:36:00Z | E-0006 | {"author": "Omar «EMAIL\_cccebe»", "files": \[{"path": "lib/util\_dates.py", "status": "modified"}\], "message": "Fix spelling in comments", "sha": "5777c2c92ba2", "ts": "2026-06-04T10:36:00Z"} |
| 2026-06-05T05:00:00Z | E-0001 | {"duration\_s": 445, "pipeline": "pl\_chubdorn\_w2xs", "rows": 241406, "run\_id": "x009", "start\_ts": "2026-06-05T05:00:00Z", "status": "success"} |
| 2026-06-05T07:58:00Z | E-0005 | {"delta": \[{"action": "ADD", "member": "group:finance", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_cccebe»", "resource": "datasets/ds\_wickham\_3f", "ts":… |
| 2026-06-06T05:00:00Z | E-0001 | {"duration\_s": 412, "pipeline": "pl\_chubdorn\_w2xs", "rows": 237932, "run\_id": "x010", "start\_ts": "2026-06-06T05:00:00Z", "status": "success"} |
| 2026-06-07T05:00:00Z | E-0001 | {"duration\_s": 425, "pipeline": "pl\_chubdorn\_w2xs", "rows": 237413, "run\_id": "x011", "start\_ts": "2026-06-07T05:00:00Z", "status": "success"} |
| 2026-06-08T05:00:00Z | E-0001 | {"duration\_s": 177, "pipeline": "pl\_chubdorn\_w2xs", "rows": 41036, "run\_id": "x012", "start\_ts": "2026-06-08T05:00:00Z", "status": "success"} |
| 2026-06-09T05:00:00Z | E-0001 | {"duration\_s": 450, "pipeline": "pl\_chubdorn\_w2xs", "rows": 238931, "run\_id": "x013", "start\_ts": "2026-06-09T05:00:00Z", "status": "success"} |
| 2026-06-10T05:00:00Z | E-0001 | {"duration\_s": 432, "pipeline": "pl\_chubdorn\_w2xs", "rows": 240834, "run\_id": "x014", "start\_ts": "2026-06-10T05:00:00Z", "status": "success"} |
| 2026-06-10T13:31:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_bb440c»", "resource": "ds\_frelgat\_5ymc.tmp\_try", "ts": "2026-06-10T13:31:00Z"} |
| 2026-06-10T14:05:00Z | E-0006 | {"author": "Lena «EMAIL\_bb440c»", "files": \[{"path": "transforms/pl\_chubdorn\_w2xs.sql", "status": "modified"}\], "message": "Skip rows without a terminal number", "patch": " FROM staged\\n+ WHERE term… |
| 2026-06-10T16:20:00Z | E-0005 | {"delta": \[\], "method": "jobs.update", "principal": "user:deploy-bot", "resource": "pl\_chubdorn\_w2xs", "ts": "2026-06-10T16:20:00Z"} |
| 2026-06-10T16:20:00Z | E-0007 | {"diff": \[{"after": "6b1e22852d63", "before": "b94dce0acf25", "change": "changed", "path": "source\_revision"}\], "kind": "config", "name": "pl\_chubdorn\_w2xs", "previous\_ts": "2026-05-19T13:00:00Z", "ts… |
| 2026-06-10T16:20:00Z | E-0011 | {"data": {"loads": "files of the previous day", "schedule": "0 5 \* \* \*", "source\_revision": "6b1e22852d63", "workers": 3}, "kind": "config", "name": "pl\_chubdorn\_w2xs", "ts": "2026-06-10T16:20:00Z"} |
| 2026-06-11T05:00:00Z | E-0001 | {"duration\_s": 177, "pipeline": "pl\_chubdorn\_w2xs", "rows": 39644, "run\_id": "x015", "start\_ts": "2026-06-11T05:00:00Z", "status": "success"} |
| 2026-06-11T05:00:09Z | E-0004 | {"baseline\_count": 1, "count": 1, "example": "no file for 2026-06-10 from s01, s02, s03, s05, s06", "first\_seen": "2026-06-11T05:00:09Z", "last\_seen": "2026-06-11T05:00:09Z", "new\_vs\_baseline": false,… |
| 2026-06-11T05:10:00Z | E-0000 | alert onset |

## Hypotheses evaluated

not available

## Investigation activities

Tool calls (probes executed): 7. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:05:02.947615+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:05:02.965087+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:05:02.987154+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:05:03.025408+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_chubdorn\_w2xs"} |
| 2026-12-26T17:05:03.027947+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_chubdorn\_w2xs"} |
| 2026-12-26T17:05:03.031225+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_chubdorn\_w2xs"} |
| 2026-12-26T17:05:03.062600+00:00 | baseline | related\_components | ran | E-0010, E-0011, E-0012, E-0013 | {"entity": "pl\_chubdorn\_w2xs"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:05:02.935676+00:00 | run\_start |  |
| 2026-12-26T17:05:03.068564+00:00 | suspect\_tests | 8 possible causes tested by code |
| 2026-12-26T17:05:05.900045+00:00 | triage | verdict not\_incident, severity none |
| 2026-12-26T17:05:08.460524+00:00 | benign\_verified | verdict upheld |
| 2026-12-26T17:05:08.461678+00:00 | run\_end | outcome NO\_ACTION\_NEEDED |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The problem began at 2026-06-11T05:00:00Z, 0.2 h before the alert; last normal at 2026-06-10T05:07:12Z
- Sign: duration\_s of pl\_chubdorn\_w2xs is unusual: 177, usually 420
- Sign: rows of pl\_chubdorn\_w2xs is unusual: 39644, usually 239016
- Sign: rows\_loaded of ds\_frelgat\_5ymc.lindwex\_t4ka is unusual: 39644, usually 239016
- The same deviation came and went before, on 2026-06-01T05:00:00Z, 2026-06-08T05:00:00Z
- Related jobs: none recorded

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | the setting closed\_dates of ref\_trunvel\_6rjd names 2026-06-10 | 2026-06-10T00:00:00Z | timing: passed (it falls between the last good run or measurement (2026-06-10T05:07:12Z) and the first bad one (2026-06-11T05:00:00Z)); reach: passed (ref\_trunvel\_6rjd is pl\_chubdorn\_w2xs itself or connected to it); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0011 |
| S-2 | rows\_available of ds\_frelgat\_5ymc.mopstrig\_h7ne is unusual: 39644, usually 239016 (since 2026-06-11T04:30:00Z); sites\_reporting of ds\_frelgat\_5ymc.mopstrig\_h7ne is unusual: 1, usually 6 (since 2026-06-11T04:30:00Z) | 2026-06-11T04:30:00Z | timing: passed (it came before the first bad run or measurement (2026-06-11T05:00:00Z) and after the last good one (2026-06-10T05:07:12Z)); reach: passed (pl\_chubdorn\_w2xs depends on ds\_frelgat\_5ymc.mopstrig\_h7ne); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with); seen before: unclear (the same deviation of pl\_chubdorn\_w2xs also happened on 2026-06-01T05:00:00Z, 2026-06-08T05:00:00Z and went away by itself: it may be a regular, expected event) | open | E-0013 |
| S-3 | commit 5777c2c92ba2 to lib/util\_dates.py | 2026-06-04T10:36:00Z | timing: unclear (at least 6 healthy run(s) of pl\_chubdorn\_w2xs came after it and before the problem began at 2026-06-11T05:00:00Z, so it did not act at once); reach: passed (pl\_chubdorn\_w2xs got a new version after it; a record about the failure names what changed, or the change is to the job itself); version in use: passed (pl\_chubdorn\_w2xs ran version 6b1e22852d63, which includes this commit); seen before: unclear (the same deviation already happened before it, on 2026-06-01T05:00:00Z, and went away); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |
| S-4 | commit b94dce0acf25 to transforms/pl\_chubdorn\_w2xs.sql | 2026-05-19T11:20:00Z | timing: unclear (at least 9 healthy run(s) of pl\_chubdorn\_w2xs came after it and before the problem began at 2026-06-11T05:00:00Z, so it did not act at once); reach: passed (pl\_chubdorn\_w2xs is pl\_chubdorn\_w2xs itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: passed (pl\_chubdorn\_w2xs ran version 6b1e22852d63, which includes this commit); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |
| S-5 | SetIamPolicy on ds\_wickham\_3f: \[{"action": "ADD", "member": "group:finance", "role": "roles/bigquery.dataViewer"}\] | 2026-06-05T07:58:00Z | timing: unclear (at least 5 healthy run(s) of pl\_chubdorn\_w2xs came after it and before the problem began at 2026-06-11T05:00:00Z, so it did not act at once); reach: unclear (no record connects ds\_wickham\_3f to pl\_chubdorn\_w2xs); seen before: unclear (the same deviation already happened before it, on 2026-06-01T05:00:00Z, and went away); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-6 | config of pl\_chubdorn\_w2xs: source\_revision "b94dce0acf25" -&gt; "6b1e22852d63" | 2026-06-10T16:20:00Z | timing: passed (it came before the first bad run or measurement (2026-06-11T05:00:00Z) and after the last good one (2026-06-10T05:07:12Z)); reach: passed (pl\_chubdorn\_w2xs is pl\_chubdorn\_w2xs itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); seen before: FAILED (the same deviation already happened before it, on 2026-06-01T05:00:00Z, 2026-06-08T05:00:00Z, and went away); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0005, E-0007 |
| S-7 | commit 6b1e22852d63 to transforms/pl\_chubdorn\_w2xs.sql | 2026-06-10T14:05:00Z | timing: passed (it came before the first bad run or measurement (2026-06-11T05:00:00Z) and after the last good one (2026-06-10T05:07:12Z)); reach: passed (pl\_chubdorn\_w2xs is pl\_chubdorn\_w2xs itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: passed (pl\_chubdorn\_w2xs ran version 6b1e22852d63, which includes this commit); seen before: FAILED (the same deviation already happened before it, on 2026-06-01T05:00:00Z, 2026-06-08T05:00:00Z, and went away); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0006 |
| S-8 | jobservice.insert on ds\_frelgat\_5ymc.tmp\_try | 2026-06-10T13:31:00Z | timing: passed (it came before the first bad run or measurement (2026-06-11T05:00:00Z) and after the last good one (2026-06-10T05:07:12Z)); reach: unclear (no record connects ds\_frelgat\_5ymc.tmp\_try to pl\_chubdorn\_w2xs); seen before: FAILED (the same deviation already happened before it, on 2026-06-01T05:00:00Z, 2026-06-08T05:00:00Z, and went away); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | ruled out | E-0005 |

## Diagnosis

A benign explanation was cited and upheld by the verifier. See the claims below.

- Root cause: none asserted
- Is incident: no
- Severity: none
- Failure class: unknown
- Verifier verdict: upheld
- What limits the confidence: nothing

## Recommended remediation

None. No action is needed.

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Regular seasonality / planned recurring event: The same drop in row count and sites reporting occurred previously on 2026-06-01 and 2026-06-08 (which were Mondays/Sundays matching the closed\_dates/closed\_weekdays configuration for upstream ref\_trunvel\_6rjd).

Evidence: E-0011, E-0012, E-0013

E-0011 (supports):

```text
"data": {"always_open": ["s04"], "closed_dates": ["2026-06-10", "2026-10-07"], "closed_weekdays": ["SUN"], "sites": ["s01", "s02", "s03", "s04", "s05", "s06"]}…"ts": "2026-01-12T09:00:00Z"
```

E-0012 (supports):

```text
"recent": [["2026-06-06T05:00:00Z", 237932], ["2026-06-07T05:00:00Z", 237413], ["2026-06-08T05:00:00Z", 41036], ["2026-06-09T05:00:00Z", 238931], ["2026-06-10T05:00:00Z", 240834], ["2026-06-11T05:00:00Z", 39644]]…"seen_before": ["2026-06-01T05:00:00Z", "2026-06-08T05:00:00Z"]
```

E-0013 (supports):

```text
"recent": [["2026-06-06T04:30:00Z", 237932], ["2026-06-07T04:30:00Z", 237413], ["2026-06-08T04:30:00Z", 41036], ["2026-06-09T04:30:00Z", 238931], ["2026-06-10T04:30:00Z", 240834], ["2026-06-11T04:30:00Z", 39644]]…"seen_before": ["2026-06-01T04:30:00Z", "2026-06-08T04:30:00Z"]
```

## Missing evidence

None listed.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0011 (related\_components@1, found)

```text
{"data": {"loads": "files of the previous day", "schedule": "0 5 * * *", "source_revision": "6b1e22852d63", "workers": 3}, "kind": "config", "name": "pl_chubdorn_w2xs", "ts": "2026-06-10T16:20:00Z"}
{"data": {"always_open": ["s04"], "closed_dates": ["2026-06-10", "2026-10-07"], "closed_weekdays": ["SUN"], "sites": ["s01", "s02", "s03", "s04", "s05", "s06"]}, "kind": "config", "name": "ref_trunvel_6rjd", "ts": "2026-01-12T09:00:00Z"}
```

### E-0012 (related\_components@1, found)

```text
{"component": "pl_chubdorn_w2xs", "measure": "status", "newest": "success", "newest_end_ts": "2026-06-11T05:02:57Z", "newest_ts": "2026-06-11T05:00:00Z", "points": 15, "state": "usual"}
{"component": "pl_chubdorn_w2xs", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-06-11T05:00:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_chubdorn_w2xs", "direction": "down", "first_unusual_ts": "2026-06-11T05:00:00Z", "last_usual_ts": "2026-06-10T05:00:00Z", "measure": "duration_s", "newest": 177, "newest_ts": "2026-06-11T05:00:00Z", "pattern": "step", "points": 15, "recent": [["2026-06-06T05:00:00Z", 412], ["2026-06-07T05:00:00Z", 425], ["2026-06-08T05:00:00Z", 177], ["2026-06-09T05:00:00Z", 450], ["2026-06-10T05:00:00Z", 432], ["2026-06-11T05:00:00Z", 177]], "seen_before": ["2026-06-01T05:00:00Z", "2026-06-08T05:00:00Z"], "state": "unusual", "usual": 420}
{"component": "pl_chubdorn_w2xs", "direction": "down", "first_unusual_ts": "2026-06-11T05:00:00Z", "last_usual_ts": "2026-06-10T05:00:00Z", "measure": "rows", "newest": 39644, "newest_ts": "2026-06-11T05:00:00Z", "pattern": "step", "points": 15, "recent": [["2026-06-06T05:00:00Z", 237932], ["2026-06-07T05:00:00Z", 237413], ["2026-06-08T05:00:00Z", 41036], ["2026-06-09T05:00:00Z", 238931], ["2026-06-10T05:00:00Z", 240834], ["2026-06-11T05:00:00Z", 39644]], "seen_before": ["2026-06-01T05:00:00Z", "2026-06-08T05:00:00Z"], "state": "unusual", "usual": 239016}
```

### E-0013 (related\_components@1, found)

```text
{"component": "ds_frelgat_5ymc.mopstrig_h7ne", "direction": "down", "first_unusual_ts": "2026-06-11T04:30:00Z", "last_usual_ts": "2026-06-10T04:30:00Z", "measure": "rows_available", "newest": 39644, "newest_ts": "2026-06-11T04:30:00Z", "pattern": "step", "points": 15, "recent": [["2026-06-06T04:30:00Z", 237932], ["2026-06-07T04:30:00Z", 237413], ["2026-06-08T04:30:00Z", 41036], ["2026-06-09T04:30:00Z", 238931], ["2026-06-10T04:30:00Z", 240834], ["2026-06-11T04:30:00Z", 39644]], "seen_before": ["2026-06-01T04:30:00Z", "2026-06-08T04:30:00Z"], "state": "unusual", "usual": 239016}
{"component": "ds_frelgat_5ymc.mopstrig_h7ne", "direction": "down", "first_unusual_ts": "2026-06-11T04:30:00Z", "last_usual_ts": "2026-06-10T04:30:00Z", "measure": "sites_reporting", "newest": 1, "newest_ts": "2026-06-11T04:30:00Z", "pattern": "step", "points": 15, "recent": [["2026-06-06T04:30:00Z", 6], ["2026-06-07T04:30:00Z", 6], ["2026-06-08T04:30:00Z", 1], ["2026-06-09T04:30:00Z", 6], ["2026-06-10T04:30:00Z", 6], ["2026-06-11T04:30:00Z", 1]], "seen_before": ["2026-06-01T04:30:00Z", "2026-06-08T04:30:00Z"], "state": "unusual", "usual": 6}
{"component": "ds_frelgat_5ymc.lindwex_t4ka", "direction": "down", "first_unusual_ts": "2026-06-11T05:02:57Z", "last_usual_ts": "2026-06-10T05:07:12Z", "measure": "rows_loaded", "newest": 39644, "newest_ts": "2026-06-11T05:02:57Z", "pattern": "step", "points": 15, "recent": [["2026-06-06T05:06:52Z", 237932], ["2026-06-07T05:07:05Z", 237413], ["2026-06-08T05:02:57Z", 41036], ["2026-06-09T05:07:30Z", 238931], ["2026-06-10T05:07:12Z", 240834], ["2026-06-11T05:02:57Z", 39644]], "seen_before": ["2026-06-01T05:03:04Z", "2026-06-08T05:02:57Z"], "state": "unusual", "usual": 239016}
```

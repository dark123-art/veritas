# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_wicket7r2m, revision 1
- Package hash (sha256): `2a0a618b44f5a6abbd8b1eb851ea3cc326f020fd01231f5874107e7a46bcc781`

The package follows as it was written, before any decision.

---

# Approval package: inc\_wicket7r2m

**Status: abstained**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_saltmarsh\_d6vx
- Run: inc\_wicket7r2m-20261226T165931432Z-d56780
- Revision: 1
- Confidence: 0.00 (abstain), computed by code, not calibrated
- Content hash (sha256): `2a0a618b44f5a6abbd8b1eb851ea3cc326f020fd01231f5874107e7a46bcc781`

## Incident summary

Alert on pl\_saltmarsh\_d6vx (source: freshness\_check, onset: 2026-03-30T06:30:00Z). Triage verdict: incident; severity: sev3. Veritas abstained: the evidence does not support a specific root cause. Confidence 0.00 (abstain), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: Monday check of ds\_thicket\_kt2d.exposure\_827a: the newest business date is 2026-03-28, expected 2026-03-29. The last run of pl\_saltmarsh\_d6vx ended with status success.
- entity: pl\_saltmarsh\_d6vx
- onset: 2026-03-30T06:30:00Z
- severity: high
- source: freshness\_check

## Affected components and dependencies

- Alerting component: pl\_saltmarsh\_d6vx
- Upstream: ds\_pumice\_mgc4.balances\_hh4j (depth 1, reads), sched\_tumbler\_p9mq (depth 1, triggers), wh\_cobalt\_psj7 (depth 1, runs), pl\_corduroy\_xa79 (depth 2, writes), svc\_ferrous\_ht36 (depth 3, extract)
- Downstream: ds\_thicket\_kt2d.exposure\_827a (depth 1, writes)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-03-15T00:05:00Z | E-0014 | {"data": {"input": "ds\_pumice\_mgc4.balances\_hh4j", "input\_rule": "newest published partition", "owner": "collections", "retries": 2, "schedule": "45 7 \* \* \*", "timezone": "Europe/Amsterdam"}, "kind": … |
| 2026-03-15T00:05:00Z | E-0014 | {"data": {"input": "ds\_pumice\_mgc4.balances\_hh4j", "input\_rule": "newest published partition", "owner": "finance-control", "retries": 2, "schedule": "20 4 \* \* \*", "timezone": "UTC"}, "kind": "config",… |
| 2026-03-16T08:21:00Z | E-0005 | {"actor": "p.vermeer", "method": "dashboards.update", "resource": "dash\_wicket", "ts": "2026-03-16T08:21:00Z"} |
| 2026-03-17T13:05:00Z | E-0006 | {"author": "t.okonjo", "files": \[{"path": "pl\_saltmarsh\_d6vx/sql/export\_view.sql"}\], "message": "Round exposure to two decimals in the export view", "patch": "- exposure\\n+ ROUND(exposure, 2) AS exp… |
| 2026-03-19T10:39:00Z | E-0005 | {"actor": "platform-ops", "detail": "auto\_suspend\_min 10 to 15", "method": "warehouses.update", "resource": "wh\_cobalt\_psj7", "ts": "2026-03-19T10:39:00Z"} |
| 2026-03-19T10:40:00Z | E-0007 | {"diff": \[{"after": 15, "before": 10, "change": "changed", "path": "auto\_suspend\_min"}\], "kind": "config", "name": "wh\_cobalt\_psj7", "previous\_ts": "2026-03-15T00:05:00Z", "ts": "2026-03-19T10:40:00Z"… |
| 2026-03-20T09:48:00Z | E-0006 | {"author": "m.lindqvist", "files": \[{"path": "pl\_corduroy\_xa79/tests/test\_currency.py"}\], "message": "Add a unit test for currency mapping", "patch": "+def test\_unknown\_currency\_is\_kept():\\n+ asser… |
| 2026-03-21T04:00:04Z | E-0001 | {"duration\_s": 831, "end\_ts": "2026-03-21T04:13:55Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r88754454", "start\_ts": "2026-03-21T04:00:04Z", "status": "success"} |
| 2026-03-22T04:00:01Z | E-0001 | {"duration\_s": 798, "end\_ts": "2026-03-22T04:13:19Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "rb87f6b38", "start\_ts": "2026-03-22T04:00:01Z", "status": "success"} |
| 2026-03-23T04:00:06Z | E-0001 | {"duration\_s": 889, "end\_ts": "2026-03-23T04:14:55Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r5b2695c7", "start\_ts": "2026-03-23T04:00:06Z", "status": "success"} |
| 2026-03-23T12:02:00Z | E-0005 | {"actor": "platform-ops", "delta": \[{"action": "ADD", "member": "group:audit-readers", "role": "viewer"}\], "method": "iam.setPolicy", "resource": "ds\_thicket\_kt2d.exposure\_827a", "ts": "2026-03-23T12:… |
| 2026-03-24T04:00:08Z | E-0001 | {"duration\_s": 893, "end\_ts": "2026-03-24T04:15:01Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r372f10f5", "start\_ts": "2026-03-24T04:00:08Z", "status": "success"} |
| 2026-03-24T09:11:00Z | E-0005 | {"actor": "t.okonjo", "detail": "retries 2 to 3", "method": "pipelines.update", "resource": "pl\_saltmarsh\_d6vx", "ts": "2026-03-24T09:11:00Z"} |
| 2026-03-24T09:12:00Z | E-0007 | {"diff": \[{"after": 3, "before": 2, "change": "changed", "path": "retries"}\], "kind": "config", "name": "pl\_saltmarsh\_d6vx", "previous\_ts": "2026-03-15T00:05:00Z", "ts": "2026-03-24T09:12:00Z"} |
| 2026-03-24T09:12:00Z | E-0014 | {"data": {"input": "ds\_pumice\_mgc4.balances\_hh4j", "input\_rule": "newest published partition", "owner": "risk-reporting", "retries": 3, "schedule": "0 5 \* \* \*", "timezone": "Europe/Amsterdam"}, "kind"… |
| 2026-03-24T09:12:00Z | E-0014 | {"data": {"owner": "core-data", "retries": 1, "schedule": "10 3 \* \* \*", "timezone": "UTC"}, "kind": "config", "name": "pl\_corduroy\_xa79", "ts": "2026-03-24T09:12:00Z"} |
| 2026-03-25T04:00:03Z | E-0001 | {"duration\_s": 842, "end\_ts": "2026-03-25T04:14:05Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r460b1f93", "start\_ts": "2026-03-25T04:00:03Z", "status": "success"} |
| 2026-03-25T14:31:00Z | E-0006 | {"author": "j.abara", "files": \[{"path": "pl\_gantry\_9tvz/sql/recon.sql"}\], "message": "Sort columns in the recon output", "patch": "-SELECT balance, account\_ref, business\_date\\n+SELECT business\_date, … |
| 2026-03-26T03:10:07Z | E-0017 | {"duration\_s": 1719, "end\_ts": "2026-03-26T03:38:46Z", "pipeline": "pl\_corduroy\_xa79", "run\_id": "rfc06cdab", "start\_ts": "2026-03-26T03:10:07Z", "status": "success"} |
| 2026-03-26T04:00:02Z | E-0001 | {"duration\_s": 833, "end\_ts": "2026-03-26T04:13:55Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "rcbd10869", "start\_ts": "2026-03-26T04:00:02Z", "status": "success"} |
| 2026-03-27T03:10:03Z | E-0017 | {"duration\_s": 1595, "end\_ts": "2026-03-27T03:36:38Z", "pipeline": "pl\_corduroy\_xa79", "run\_id": "r97ce1484", "start\_ts": "2026-03-27T03:10:03Z", "status": "success"} |
| 2026-03-27T04:00:04Z | E-0001 | {"duration\_s": 773, "end\_ts": "2026-03-27T04:12:57Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r301ddf91", "start\_ts": "2026-03-27T04:00:04Z", "status": "success"} |
| 2026-03-28T03:10:01Z | E-0017 | {"duration\_s": 1794, "end\_ts": "2026-03-28T03:39:55Z", "pipeline": "pl\_corduroy\_xa79", "run\_id": "ra79231b5", "start\_ts": "2026-03-28T03:10:01Z", "status": "success"} |
| 2026-03-28T04:00:03Z | E-0001 | {"duration\_s": 796, "end\_ts": "2026-03-28T04:13:19Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "re1b7e14f", "start\_ts": "2026-03-28T04:00:03Z", "status": "success"} |
| 2026-03-29T03:00:04Z | E-0001 | {"duration\_s": 886, "end\_ts": "2026-03-29T03:14:50Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r81f3290f", "start\_ts": "2026-03-29T03:00:04Z", "status": "success"} |
| 2026-03-29T03:10:04Z | E-0017 | {"duration\_s": 1826, "end\_ts": "2026-03-29T03:40:30Z", "pipeline": "pl\_corduroy\_xa79", "run\_id": "r4a2544a6", "start\_ts": "2026-03-29T03:10:04Z", "status": "success"} |
| 2026-03-29T10:58:00Z | E-0005 | {"actor": "platform-ops", "detail": "engine\_version 11.6.3 to 11.7.0, maintenance window", "method": "warehouses.update", "resource": "wh\_cobalt\_psj7", "ts": "2026-03-29T10:58:00Z"} |
| 2026-03-29T11:00:00Z | E-0007 | {"diff": \[{"after": "11.7.0", "before": "11.6.3", "change": "changed", "path": "engine\_version"}\], "kind": "config", "name": "wh\_cobalt\_psj7", "previous\_ts": "2026-03-19T10:40:00Z", "ts": "2026-03-29T… |
| 2026-03-29T11:00:00Z | E-0014 | {"data": {"auto\_suspend\_min": 15, "engine\_version": "11.7.0", "nodes": 6, "result\_cache": true}, "kind": "config", "name": "wh\_cobalt\_psj7", "ts": "2026-03-29T11:00:00Z"} |
| 2026-03-29T13:20:00Z | E-0006 | {"author": "t.okonjo", "files": \[{"path": "pl\_saltmarsh\_d6vx/job/read.py"}, {"path": "pl\_saltmarsh\_d6vx/job/partitions.py"}\], "message": "Pick the input partition through a helper instead of an inline… |
| 2026-03-29T15:55:56Z | E-0004 | {"baseline\_count": 4, "count": 1, "example": "trace exporter queue is full, 2656 spans dropped", "first\_seen": "2026-03-29T15:55:56Z", "last\_seen": "2026-03-29T15:55:56Z", "new\_vs\_baseline": false, "r… |
| 2026-03-30T03:00:05Z | E-0001 | {"duration\_s": 856, "end\_ts": "2026-03-30T03:14:21Z", "pipeline": "pl\_saltmarsh\_d6vx", "run\_id": "r4ad7fa2f", "start\_ts": "2026-03-30T03:00:05Z", "status": "success"} |
| 2026-03-30T03:10:02Z | E-0017 | {"duration\_s": 2616, "end\_ts": "2026-03-30T03:53:38Z", "pipeline": "pl\_corduroy\_xa79", "run\_id": "r22b253f6", "start\_ts": "2026-03-30T03:10:02Z", "status": "success"} |
| 2026-03-30T03:21:14Z | E-0004 | {"baseline\_count": 0, "count": 1, "example": "statement 4 of 9 is slower than its 14-day median (612 s, median 208 s)", "first\_seen": "2026-03-30T03:21:14Z", "last\_seen": "2026-03-30T03:21:14Z", "new\_… |
| 2026-03-30T03:33:40Z | E-0004 | {"baseline\_count": 0, "count": 1, "example": "plan cache is cold, 71 statements compiled", "first\_seen": "2026-03-30T03:33:40Z", "last\_seen": "2026-03-30T03:33:40Z", "new\_vs\_baseline": true, "resource… |
| 2026-03-30T04:33:09Z | E-0004 | {"baseline\_count": 3, "count": 1, "example": "worker 27 replaced after preemption, task restarted", "first\_seen": "2026-03-30T04:33:09Z", "last\_seen": "2026-03-30T04:33:09Z", "new\_vs\_baseline": false,… |
| 2026-03-30T06:30:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | sql\_transform | An upstream schema or transform logic defect in pl\_corduroy\_xa79 introduced a delay or partition naming discrepancy that caused downstream consumers to miss the business date. | 0.35 | 0.82 | 3 (E-0015, E-0016, E-0017, E-0018) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | framework\_app\_code\_defect | A code defect in the partition helper introduced via commit 1145c813b0 or previous changes incorrectly evaluates the newest partition function. | 0.25 | 0.08 | 2 (E-0006, E-0018) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | data\_quality | An upstream data volume anomaly or delayed ingestion from svc\_ferrous\_ht36 caused incomplete data loading into the initial staging tables. | 0.15 | 0.04 | 3 (E-0016, E-0018) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | infra\_config\_change | Warehouse configuration changes or engine version upgrades on wh\_cobalt\_psj7 affected query planning and execution for dependent pipelines. | 0.15 | 0.03 | 3 (E-0007, E-0011, E-0018) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The freshness alert is a false positive caused by a temporary monitoring lag while the pipeline was successfully completing its deferred execution run. | 0.05 | 0.02 | 3 (E-0015, E-0016, E-0018) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | An unclassified systemic disturbance or transient platform failure interfered with the execution chain across multiple dependencies. | 0.05 | 0.01 | 3 (E-0004, E-0018) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 12. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T16:59:31.478407+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T16:59:31.484146+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T16:59:31.512026+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T16:59:31.531598+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_saltmarsh\_d6vx"} |
| 2026-12-26T16:59:31.534111+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_saltmarsh\_d6vx"} |
| 2026-12-26T16:59:31.538069+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_saltmarsh\_d6vx"} |
| 2026-12-26T16:59:31.541413+00:00 | baseline | schema\_diff | ran | E-0010 | {"entity": "ds\_pumice\_mgc4.balances\_hh4j"} |
| 2026-12-26T16:59:31.545652+00:00 | baseline | schema\_diff | ran | E-0011 | {"entity": "wh\_cobalt\_psj7"} |
| 2026-12-26T16:59:31.549495+00:00 | baseline | schema\_diff | ran | E-0012 | {"entity": "ds\_thicket\_kt2d.exposure\_827a"} |
| 2026-12-26T16:59:31.668470+00:00 | baseline | related\_components | ran | E-0013, E-0014, E-0015, E-0016 | {"entity": "pl\_saltmarsh\_d6vx"} |
| 2026-12-26T16:59:45.362641+00:00 | step 1 | run\_history | ran | E-0017 | {"entity": "pl\_corduroy\_xa79", "limit": 5, "window\_end": "2026-03-30T07:30:00Z", "window\_start": "2026-03-29T06:30:00Z"} |
| 2026-12-26T16:59:48.116010+00:00 | step 2 | volume\_vs\_baseline | ran | E-0018 | {"baseline\_end": "2026-03-29T06:30:00Z", "baseline\_start": "2026-03-22T06:30:00Z", "entity": "ds\_pumice\_mgc4.balances\_hh4j", "metric": "rows\_loaded", "window\_end": "2026-03-30T07:30:00Z", "window\_start": "2026-03-29T06:30:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T16:59:31.456297+00:00 | run\_start |  |
| 2026-12-26T16:59:31.675117+00:00 | suspect\_tests | 10 possible causes tested by code |
| 2026-12-26T16:59:33.660504+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-26T16:59:42.644558+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T16:59:45.362641+00:00 | step | step 1: probe; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T16:59:48.116010+00:00 | step | step 2: probe; 5 posterior updates accepted, 1 rejected |
| 2026-12-26T16:59:50.276870+00:00 | step | step 3: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T16:59:52.030877+00:00 | diagnosis | round 1: 0 claims |
| 2026-12-26T16:59:52.037175+00:00 | calibration | confidence 0.0 (abstain) |
| 2026-12-26T16:59:52.039159+00:00 | remediation |  |
| 2026-12-26T16:59:52.039847+00:00 | run\_end | outcome ABSTAINED |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The problem began at 2026-03-29T03:14:50Z, 27.3 h before the alert; last normal at 2026-03-28T04:13:19Z
- Sign: newest\_business\_date\_age\_days of ds\_thicket\_kt2d.exposure\_827a is unusual: 2, usually 1
- Related jobs: pl\_bellows\_m58p: healthy; pl\_gantry\_9tvz: healthy

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | config of pl\_saltmarsh\_d6vx: retries 2 -&gt; 3 | 2026-03-24T09:12:00Z | timing: unclear (at least 5 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: passed (pl\_saltmarsh\_d6vx is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz does not, and stayed healthy) | open | E-0005, E-0007 |
| S-2 | iam.setPolicy on ds\_thicket\_kt2d.exposure\_827a: \[{"action": "ADD", "member": "group:audit-readers", "role": "viewer"}\] | 2026-03-23T12:02:00Z | timing: unclear (at least 6 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: passed (ds\_thicket\_kt2d.exposure\_827a is pl\_saltmarsh\_d6vx itself, or something it depends on or writes); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz does not, and stayed healthy) | open | E-0005 |
| S-3 | commit c1d413f689 to pl\_corduroy\_xa79/tests/test\_currency.py | 2026-03-20T09:48:00Z | timing: unclear (at least 9 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: passed (pl\_corduroy\_xa79 is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_saltmarsh\_d6vx ran); path: unclear (no measurement of pl\_corduroy\_xa79 moved after it); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz does not, and stayed healthy) | open | E-0006 |
| S-4 | config of wh\_cobalt\_psj7: auto\_suspend\_min 10 -&gt; 15 | 2026-03-19T10:40:00Z | timing: unclear (at least 9 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: passed (wh\_cobalt\_psj7 is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz also uses wh\_cobalt\_psj7 and stayed healthy) | open | E-0005, E-0007 |
| S-5 | commit 853a5994c4 to pl\_saltmarsh\_d6vx/sql/export\_view.sql | 2026-03-17T13:05:00Z | timing: unclear (at least 9 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: passed (pl\_saltmarsh\_d6vx is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_saltmarsh\_d6vx ran); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz does not, and stayed healthy) | open | E-0006 |
| S-6 | commit 96c45dc450 to pl\_gantry\_9tvz/sql/recon.sql | 2026-03-25T14:31:00Z | timing: unclear (at least 4 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: unclear (no record connects pl\_gantry\_9tvz to pl\_saltmarsh\_d6vx); version in use: could not be tested (no record says which version pl\_saltmarsh\_d6vx ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0006 |
| S-7 | dashboards.update on dash\_wicket | 2026-03-16T08:21:00Z | timing: unclear (at least 9 healthy run(s) of pl\_saltmarsh\_d6vx came after it and before the problem began at 2026-03-29T03:14:50Z, so it did not act at once); reach: unclear (no record connects dash\_wicket to pl\_saltmarsh\_d6vx); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-8 | config of wh\_cobalt\_psj7: engine\_version "11.6.3" -&gt; "11.7.0" | 2026-03-29T11:00:00Z | timing: FAILED (it is dated 2026-03-29T11:00:00Z, after the problem had begun at 2026-03-29T03:14:50Z); reach: passed (wh\_cobalt\_psj7 is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz also uses wh\_cobalt\_psj7 and stayed healthy) | ruled out | E-0005, E-0007 |
| S-9 | commit 1145c813b0 to pl\_saltmarsh\_d6vx/job/read.py, pl\_saltmarsh\_d6vx/job/partitions.py | 2026-03-29T13:20:00Z | timing: FAILED (it is dated 2026-03-29T13:20:00Z, after the problem had begun at 2026-03-29T03:14:50Z); reach: passed (pl\_saltmarsh\_d6vx is pl\_saltmarsh\_d6vx itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_saltmarsh\_d6vx ran); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz does not, and stayed healthy) | ruled out | E-0006 |
| S-10 | duration\_s of pl\_corduroy\_xa79 is unusual: 2616, usually 1717 (since 2026-03-30T03:10:02Z); duration\_min of pl\_corduroy\_xa79 is unusual: 43.6, usually 28.62 (since 2026-03-30T03:53:38Z) | 2026-03-30T03:10:02Z | timing: FAILED (it is dated 2026-03-30T03:10:02Z, after the problem had begun at 2026-03-29T03:14:50Z); reach: passed (pl\_saltmarsh\_d6vx depends on pl\_corduroy\_xa79); related jobs: unclear (pl\_bellows\_m58p, pl\_gantry\_9tvz also uses pl\_corduroy\_xa79 and stayed healthy) | ruled out | E-0015, E-0016 |

## Abstention

Veritas abstained: the evidence does not support a specific root cause

- Root cause: none asserted
- Is incident: yes
- Severity: sev3
- Failure class: unknown
- Verifier verdict: none recorded
- What limits the confidence: the evidence does not support a specific root cause

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

No change is recommended. Gather the missing evidence, then investigate again.

- Strategy: investigate further
- Addresses: no root cause is asserted
- Risk: low
- Data loss possible: no
- Written by: code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Look for the missing evidence

- Component: pl\_saltmarsh\_d6vx (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: see the missing evidence
- Based on: no claim
- Rollback: not needed, it changes nothing
- Validation: Confirm that the evidence is available, so that a new investigation can cite it

Check:

```text
No change. Still missing: Evidence connecting the duration increase of pl_corduroy_xa79 to the freshness lag of pl_saltmarsh_d6vx when pl_saltmarsh_d6vx runs successfully and reads the newest published partition
```

### Risks

- The cause may still be active while it is being investigated

### Confirm first

None stated.

### Alternatives considered

None stated.

### Information the evidence lacks

None listed.

### Changes made by code

- no root cause is asserted, so no change is proposed

### Components affected

| Component | How |
|---|---|
| pl\_saltmarsh\_d6vx | raised the alert |
| ds\_thicket\_kt2d.exposure\_827a | downstream of the alerting component; may see the effect |

## Claims

No claims were recorded.

## Missing evidence

- Evidence connecting the duration increase of pl\_corduroy\_xa79 to the freshness lag of pl\_saltmarsh\_d6vx when pl\_saltmarsh\_d6vx runs successfully and reads the newest published partition

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

No evidence is referenced by a claim.

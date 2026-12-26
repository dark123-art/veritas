# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_dormer8h5q, revision 1
- Package hash (sha256): `c2c9f1e17a34a6e4b24736646b60c151f2aedbd61f0fb9401104a3bf0de8bedb`

The package follows as it was written, before any decision.

---

# Approval package: inc\_dormer8h5q

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_cistern\_3gdb
- Run: inc\_dormer8h5q-20261226T165952109Z-8230ea
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `c2c9f1e17a34a6e4b24736646b60c151f2aedbd61f0fb9401104a3bf0de8bedb`

## Incident summary

Alert on pl\_cistern\_3gdb (source: quality\_monitor, onset: 2026-02-17T02:10:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: The hardware model and serial configuration update on hub\_dapple\_h3rx led to an abnormal temperature increase, resulting in the critical quality monitor alert for ds\_larkspur\_gs2m.daily\_5dsg. Confidence 0.60 (medium), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: ds\_larkspur\_gs2m.daily\_5dsg: 11.5 % of the frozen-storage readings of 2026-02-16 are warmer than -15, normally less than 2 %. The run of pl\_cistern\_3gdb ended with status success.
- entity: pl\_cistern\_3gdb
- onset: 2026-02-17T02:10:00Z
- severity: critical
- source: quality\_monitor

## Affected components and dependencies

- Alerting component: pl\_cistern\_3gdb
- Upstream: ds\_gimlet\_bt6r.readings\_2ttm (depth 1, reads), pl\_wharf\_khh7 (depth 2, writes), hub\_anvil\_3f7s (depth 3, sends), hub\_bracken\_w8j9 (depth 3, sends), hub\_cobble\_7sf8 (depth 3, sends), hub\_dapple\_h3rx (depth 3, sends), hub\_ember\_j4j8 (depth 3, sends)
- Downstream: ds\_larkspur\_gs2m.daily\_5dsg (depth 1, writes)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-02-02T00:02:00Z | E-0012 | {"data": {"accept": "all numeric values", "retries": 2, "schedule": "5 \* \* \* \*"}, "kind": "config", "name": "pl\_wharf\_khh7", "ts": "2026-02-02T00:02:00Z"} |
| 2026-02-02T00:02:00Z | E-0012 | {"data": {"firmware": "5.2.1", "model": "NX-40E", "probes": 48, "report\_every\_s": 60, "serial": "NX40E-118204", "site": "ctl\_fennel\_b5aw"}, "kind": "config", "name": "hub\_anvil\_3f7s", "ts": "2026-02-0… |
| 2026-02-02T00:02:00Z | E-0012 | {"data": {"firmware": "5.2.1", "model": "NX-40E", "probes": 48, "report\_every\_s": 60, "serial": "NX40E-119020", "site": "ctl\_hazel\_48xz"}, "kind": "config", "name": "hub\_cobble\_7sf8", "ts": "2026-02-0… |
| 2026-02-02T00:02:00Z | E-0012 | {"data": {"firmware": "5.2.1", "model": "NX-40E", "probes": 40, "report\_every\_s": 60, "serial": "NX40E-120446", "site": "ctl\_jasper\_2wnc"}, "kind": "config", "name": "hub\_ember\_j4j8", "ts": "2026-02-0… |
| 2026-02-02T00:02:00Z | E-0012 | {"data": {"input": "ds\_gimlet\_bt6r.readings\_2ttm", "retries": 1, "schedule": "15 \* \* \* \*"}, "kind": "config", "name": "pl\_tamarisk\_ds8j", "ts": "2026-02-02T00:02:00Z"} |
| 2026-02-04T10:18:00Z | E-0006 | {"author": "o.brennan", "files": \[{"path": "pl\_cistern\_3gdb/sql/daily.sql"}\], "message": "Use the short site name in the daily table", "patch": "- site\_long\_name\\n+ site\_name", "sha": "5f5cab27df", … |
| 2026-02-05T08:50:00Z | E-0005 | {"actor": "platform-ops", "delta": \[{"action": "ADD", "member": "group:quality-team", "role": "viewer"}\], "method": "iam.setPolicy", "resource": "ds\_larkspur\_gs2m.daily\_5dsg", "ts": "2026-02-05T08:50:… |
| 2026-02-08T01:30:08Z | E-0001 | {"duration\_s": 451, "end\_ts": "2026-02-08T01:37:39Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r5876f179", "start\_ts": "2026-02-08T01:30:08Z", "status": "success"} |
| 2026-02-09T01:30:03Z | E-0001 | {"duration\_s": 399, "end\_ts": "2026-02-09T01:36:42Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "re5378f2f", "start\_ts": "2026-02-09T01:30:03Z", "status": "success"} |
| 2026-02-09T09:40:00Z | E-0005 | {"actor": "field-service", "detail": "work order 5512 closed", "method": "devices.update", "resource": "hub\_bracken\_w8j9", "ts": "2026-02-09T09:40:00Z"} |
| 2026-02-09T09:44:00Z | E-0007 | {"diff": \[{"after": "NX40E-131562", "before": "NX40E-118377", "change": "changed", "path": "serial"}\], "kind": "config", "name": "hub\_bracken\_w8j9", "previous\_ts": "2026-02-02T00:02:00Z", "ts": "2026-… |
| 2026-02-09T09:44:00Z | E-0012 | {"data": {"firmware": "5.2.1", "model": "NX-40E", "probes": 40, "report\_every\_s": 60, "serial": "NX40E-131562", "site": "ctl\_gusset\_y54y"}, "kind": "config", "name": "hub\_bracken\_w8j9", "ts": "2026-02… |
| 2026-02-10T01:30:02Z | E-0001 | {"duration\_s": 381, "end\_ts": "2026-02-10T01:36:23Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r1a2036dd", "start\_ts": "2026-02-10T01:30:02Z", "status": "success"} |
| 2026-02-10T13:40:00Z | E-0006 | {"author": "y.tanaka", "files": \[{"path": "pl\_wharf\_khh7/load.py"}\], "message": "Log the number of hubs per load", "patch": "+ log.debug(\\"hubs in this load: %d\\", len(hubs))", "sha": "f8c8017c03",… |
| 2026-02-11T01:30:06Z | E-0001 | {"duration\_s": 406, "end\_ts": "2026-02-11T01:36:52Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r38c7f13d", "start\_ts": "2026-02-11T01:30:06Z", "status": "success"} |
| 2026-02-12T01:30:09Z | E-0001 | {"duration\_s": 445, "end\_ts": "2026-02-12T01:37:34Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "rdb203c42", "start\_ts": "2026-02-12T01:30:09Z", "status": "success"} |
| 2026-02-13T01:30:09Z | E-0001 | {"duration\_s": 421, "end\_ts": "2026-02-13T01:37:10Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r65a7f9c3", "start\_ts": "2026-02-13T01:30:09Z", "status": "success"} |
| 2026-02-13T09:05:00Z | E-0006 | {"author": "y.tanaka", "files": \[{"path": "pl\_tamarisk\_ds8j/view.yaml"}\], "message": "Fix a typo in the dashboard title", "patch": "-title: Rom temperatures\\n+title: Room temperatures", "sha": "99c40b… |
| 2026-02-14T01:30:06Z | E-0001 | {"duration\_s": 404, "end\_ts": "2026-02-14T01:36:50Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r331ce993", "start\_ts": "2026-02-14T01:30:06Z", "status": "success"} |
| 2026-02-15T01:30:07Z | E-0001 | {"duration\_s": 444, "end\_ts": "2026-02-15T01:37:31Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r98bda3a1", "start\_ts": "2026-02-15T01:30:07Z", "status": "success"} |
| 2026-02-16T01:30:08Z | E-0001 | {"duration\_s": 383, "end\_ts": "2026-02-16T01:36:31Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r3d79f96c", "start\_ts": "2026-02-16T01:30:08Z", "status": "success"} |
| 2026-02-16T06:21:40Z | E-0004 | {"baseline\_count": 5, "count": 2, "example": "worker 7 replaced after preemption, task restarted", "first\_seen": "2026-02-16T06:21:40Z", "last\_seen": "2026-02-16T18:45:38Z", "new\_vs\_baseline": false, … |
| 2026-02-16T11:31:00Z | E-0005 | {"actor": "field-service", "detail": "work order 5561: replace door seal in room 7, routine visit", "method": "workorders.start", "resource": "ctl\_indigo\_tav8", "ts": "2026-02-16T11:31:00Z"} |
| 2026-02-16T11:36:10Z | E-0004 | {"baseline\_count": 1, "count": 1, "example": "door of room 7 open for more than 10 min", "first\_seen": "2026-02-16T11:36:10Z", "last\_seen": "2026-02-16T11:36:10Z", "new\_vs\_baseline": false, "resources… |
| 2026-02-16T11:51:00Z | E-0004 | {"baseline\_count": 1, "count": 1, "example": "connection closed", "first\_seen": "2026-02-16T11:51:00Z", "last\_seen": "2026-02-16T11:51:00Z", "new\_vs\_baseline": false, "resources": \["hub\_dapple\_h3rx"\],… |
| 2026-02-16T11:59:00Z | E-0005 | {"actor": "field-service", "detail": "work order 5561", "method": "devices.update", "resource": "hub\_dapple\_h3rx", "ts": "2026-02-16T11:59:00Z"} |
| 2026-02-16T12:00:00Z | E-0007 | {"diff": \[{"after": "NX-40U", "before": "NX-40E", "change": "changed", "path": "model"}, {"after": "NX40U-300917", "before": "NX40E-118951", "change": "changed", "path": "serial"}\], "kind": "config", … |
| 2026-02-16T12:00:00Z | E-0012 | {"data": {"firmware": "5.2.1", "model": "NX-40U", "probes": 48, "report\_every\_s": 60, "serial": "NX40U-300917", "site": "ctl\_indigo\_tav8"}, "kind": "config", "name": "hub\_dapple\_h3rx", "ts": "2026-02-… |
| 2026-02-16T12:24:00Z | E-0005 | {"actor": "field-service", "detail": "work order 5561 closed", "method": "workorders.close", "resource": "ctl\_indigo\_tav8", "ts": "2026-02-16T12:24:00Z"} |
| 2026-02-16T17:45:00Z | E-0006 | {"author": "o.brennan", "files": \[{"path": "pl\_cistern\_3gdb/sql/daily.sql"}\], "message": "Average over readings instead of over rooms", "patch": "-SELECT site\_name, AVG(room\_avg) AS temp\_avg\\n-FROM (S… |
| 2026-02-16T17:57:00Z | E-0005 | {"actor": "o.brennan", "detail": "average set to per\_reading", "method": "pipelines.update", "resource": "pl\_cistern\_3gdb", "ts": "2026-02-16T17:57:00Z"} |
| 2026-02-16T17:58:00Z | E-0007 | {"diff": \[{"after": "per\_reading", "before": "per\_room", "change": "changed", "path": "average"}\], "kind": "config", "name": "pl\_cistern\_3gdb", "previous\_ts": "2026-02-02T00:02:00Z", "ts": "2026-02-16… |
| 2026-02-16T17:58:00Z | E-0012 | {"data": {"average": "per\_reading", "limit\_c": -15, "retries": 1, "schedule": "30 1 \* \* \*"}, "kind": "config", "name": "pl\_cistern\_3gdb", "ts": "2026-02-16T17:58:00Z"} |
| 2026-02-16T19:10:45Z | E-0004 | {"baseline\_count": 5, "count": 1, "example": "scratch disk 63% used on worker 40", "first\_seen": "2026-02-16T19:10:45Z", "last\_seen": "2026-02-16T19:10:45Z", "new\_vs\_baseline": false, "resources": \["c… |
| 2026-02-16T20:41:35Z | E-0004 | {"baseline\_count": 4, "count": 2, "example": "listing of temporary files took 9 s", "first\_seen": "2026-02-16T20:41:35Z", "last\_seen": "2026-02-17T01:44:13Z", "new\_vs\_baseline": false, "resources": \["… |
| 2026-02-16T23:30:12Z | E-0004 | {"baseline\_count": 4, "count": 1, "example": "config option 'legacy\_labels' is deprecated and will be ignored in a later release", "first\_seen": "2026-02-16T23:30:12Z", "last\_seen": "2026-02-16T23:30:… |
| 2026-02-17T01:30:07Z | E-0001 | {"duration\_s": 422, "end\_ts": "2026-02-17T01:37:09Z", "pipeline": "pl\_cistern\_3gdb", "run\_id": "r2ad2b3b2", "start\_ts": "2026-02-17T01:30:07Z", "status": "success"} |
| 2026-02-17T01:34:20Z | E-0004 | {"baseline\_count": 0, "count": 1, "example": "48 of 224 rooms have a warmest reading above limit\_c for more than 4 h, all at ctl\_indigo\_tav8", "first\_seen": "2026-02-17T01:34:20Z", "last\_seen": "2026-… |
| 2026-02-17T02:10:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | infra\_config\_change | Hardware/firmware configuration change on hub\_dapple\_h3rx caused temperature monitoring failure | 0.40 | 0.71 | 1 (E-0007, E-0014) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-4 | framework\_app\_code\_defect | Application code defect in pipeline task execution logic causes misinterpretation of payload arrays | 0.10 | 0.08 | 0 (none) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | Unidentified system or environmental anomaly causing unexpected metric deviations | 0.10 | 0.08 | 0 (none) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-2 | sql\_transform | Pipeline transformation logic change for averaging readings introduced calculation errors | 0.15 | 0.04 | 1 (E-0014) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | Upstream data quality degradation in raw readings from hub storage units | 0.20 | 0.04 | 1 (E-0014) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The alert is a false positive due to transient calibration adjustments that left no lasting storage damage | 0.05 | 0.04 | 0 (none) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 9. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T16:59:52.135183+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T16:59:52.138476+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T16:59:52.157854+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T16:59:52.169393+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_cistern\_3gdb"} |
| 2026-12-26T16:59:52.171009+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_cistern\_3gdb"} |
| 2026-12-26T16:59:52.173232+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_cistern\_3gdb"} |
| 2026-12-26T16:59:52.175627+00:00 | baseline | schema\_diff | ran | E-0010 | {"entity": "ds\_gimlet\_bt6r.readings\_2ttm"} |
| 2026-12-26T16:59:59.970566+00:00 | baseline | related\_components | ran | E-0011, E-0012, E-0013, E-0014 | {"entity": "pl\_cistern\_3gdb"} |
| 2026-12-26T17:00:33.303262+00:00 | verifier | schema\_diff | ran | E-0015 | {"entity": "pl\_cistern\_3gdb", "last\_good": "2026-02-16T01:36:31Z", "window\_end": "2026-02-17T03:10:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T16:59:52.129078+00:00 | run\_start |  |
| 2026-12-26T16:59:59.979932+00:00 | suspect\_tests | 11 possible causes tested by code |
| 2026-12-26T17:00:02.590635+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:00:14.833084+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:00:22.654904+00:00 | step | step 1: stop; 3 posterior updates accepted, 0 rejected |
| 2026-12-26T17:00:28.772479+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:00:28.778665+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:00:36.714324+00:00 | verifier | round 1: verdict weakened |
| 2026-12-26T17:00:36.722855+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:00:36.724906+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-26T17:00:39.466791+00:00 | remediation |  |
| 2026-12-26T17:00:39.467546+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-2): reach: hub\_dapple\_h3rx is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself; path: after it, temp\_avg of hub\_dapple\_h3rx is unusual: -1.07, usually -18.41; temp\_max of hub\_dapple\_h3rx is unusual: 6.5, usually -14.14; temp\_min of hub\_dapple\_h3rx is unusual: -6.55, usually -21.71
- The problem began at 2026-02-17T01:37:09Z, 0.5 h before the alert; last normal at 2026-02-16T01:36:31Z
- Sign: share\_warmer\_than\_minus\_15 of ds\_larkspur\_gs2m.daily\_5dsg is unusual: 0.115, usually 0.009
- Related jobs: pl\_tamarisk\_ds8j: unknown

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | temp\_avg of hub\_dapple\_h3rx is unusual: -1.07, usually -18.41 (since 2026-02-16T16:00:00Z); temp\_max of hub\_dapple\_h3rx is unusual: 6.5, usually -14.14 (since 2026-02-16T16:00:00Z); temp\_min of hub\_dapple\_h3rx is unusual: -6.55, usually -21.71 (since 2026-02-16T16:00:00Z); temp\_stdev of hub\_dapple\_h3rx is unusual: 2.16, usually 1.17 (since 2026-02-16T16:00:00Z) | 2026-02-16T16:00:00Z | timing: passed (it came before the first bad run or measurement (2026-02-17T01:37:09Z) and after the last good one (2026-02-16T01:36:31Z)); reach: passed (pl\_cistern\_3gdb depends on hub\_dapple\_h3rx); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0014 |
| S-2 | config of hub\_dapple\_h3rx: model "NX-40E" -&gt; "NX-40U"; serial "NX40E-118951" -&gt; "NX40U-300917" | 2026-02-16T12:00:00Z | timing: unclear (at least 1 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (hub\_dapple\_h3rx is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); path: passed (after it, temp\_avg of hub\_dapple\_h3rx is unusual: -1.07, usually -18.41; temp\_max of hub\_dapple\_h3rx is unusual: 6.5, usually -14.14; temp\_min of hub\_dapple\_h3rx is unusual: -6.55, usually -21.71); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | supported | E-0005, E-0007 |
| S-3 | config of pl\_cistern\_3gdb: average "per\_room" -&gt; "per\_reading" | 2026-02-16T17:58:00Z | timing: unclear (at least 1 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (pl\_cistern\_3gdb is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005, E-0007 |
| S-4 | commit ce858afd8b to pl\_cistern\_3gdb/sql/daily.sql | 2026-02-16T17:45:00Z | timing: unclear (at least 1 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (pl\_cistern\_3gdb is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_cistern\_3gdb ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |
| S-5 | commit f8c8017c03 to pl\_wharf\_khh7/load.py | 2026-02-10T13:40:00Z | timing: unclear (at least 7 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (pl\_wharf\_khh7 is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_cistern\_3gdb ran); path: unclear (no measurement of pl\_wharf\_khh7 moved after it); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |
| S-6 | config of hub\_bracken\_w8j9: serial "NX40E-118377" -&gt; "NX40E-131562" | 2026-02-09T09:44:00Z | timing: unclear (at least 8 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (hub\_bracken\_w8j9 is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); path: unclear (no measurement of hub\_bracken\_w8j9 moved after it); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005, E-0007 |
| S-7 | iam.setPolicy on ds\_larkspur\_gs2m.daily\_5dsg: \[{"action": "ADD", "member": "group:quality-team", "role": "viewer"}\] | 2026-02-05T08:50:00Z | timing: unclear (at least 10 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (ds\_larkspur\_gs2m.daily\_5dsg is pl\_cistern\_3gdb itself, or something it depends on or writes); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0005 |
| S-8 | commit 5f5cab27df to pl\_cistern\_3gdb/sql/daily.sql | 2026-02-04T10:18:00Z | timing: unclear (at least 10 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: passed (pl\_cistern\_3gdb is pl\_cistern\_3gdb itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_cistern\_3gdb ran); related jobs: could not be tested (no related job with runs since the onset is recorded, so there is nothing to compare with) | open | E-0006 |
| S-9 | workorders.close on ctl\_indigo\_tav8 | 2026-02-16T12:24:00Z | timing: unclear (at least 1 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: unclear (no record connects ctl\_indigo\_tav8 to pl\_cistern\_3gdb); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-10 | workorders.start on ctl\_indigo\_tav8 | 2026-02-16T11:31:00Z | timing: unclear (at least 1 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: unclear (no record connects ctl\_indigo\_tav8 to pl\_cistern\_3gdb); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-11 | commit 99c40bee3a to pl\_tamarisk\_ds8j/view.yaml | 2026-02-13T09:05:00Z | timing: unclear (at least 4 healthy run(s) of pl\_cistern\_3gdb came after it and before the problem began at 2026-02-17T01:37:09Z, so it did not act at once); reach: unclear (no record connects pl\_tamarisk\_ds8j to pl\_cistern\_3gdb); version in use: could not be tested (no record says which version pl\_cistern\_3gdb ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0006 |

## Diagnosis

- Root cause: The hardware model and serial configuration update on hub\_dapple\_h3rx led to an abnormal temperature increase, resulting in the critical quality monitor alert for ds\_larkspur\_gs2m.daily\_5dsg. (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: infra\_config\_change
- Verifier verdict: weakened
- What limits the confidence: the verifier found a gap in the diagnosis

Causal chain:

1. The model and serial of hub\_dapple\_h3rx were updated.
2. Temperature metrics for hub\_dapple\_h3rx became unusual.
3. The configuration update on hub\_dapple\_h3rx caused an elevation in its temperature measurements, which propagated through the pipeline to increase the warmer-than-minus-15 share in the daily summary.

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Roll back the model and serial configuration change on hub\_dapple\_h3rx to restore normal temperature measurements.

- Strategy: rollback
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Revert the hardware model and serial configuration on hub\_dapple\_h3rx to the previous values.

- Component: hub\_dapple\_h3rx (infrastructure)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: The configuration update on hub\_dapple\_h3rx caused an elevation in its temperature measurements, leading to downstream quality alerts.
- Based on: C-001, C-002, C-003, C-004, C-005, E-0000, E-0007, E-0014
- Rollback: model: NX-40E -&gt; NX-40U, serial: NX40E-118951 -&gt; NX40U-300917
- Validation: After the next scheduled collection run, check the temp\_avg and temp\_max metrics for hub\_dapple\_h3rx to confirm they return to usual levels.

Proposed change (not applied):

```text
model: NX-40U -> NX-40E, serial: NX40U-300917 -> NX40E-118951
```

### Risks

- Reverting the configuration might affect any systems or logs dependent on the newer NX-40U model identification.

### Confirm first

- Confirm that hub\_dapple\_h3rx can safely operate under the NX-40E model configuration.

### Alternatives considered

- Investigating further without rolling back, which would leave the elevated temperature readings and downstream data quality alerts unaddressed.

### Information the evidence lacks

None listed.

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| hub\_dapple\_h3rx | would be changed by step 1 |
| pl\_cistern\_3gdb | raised the alert |
| ds\_larkspur\_gs2m.daily\_5dsg | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

The model and serial of hub\_dapple\_h3rx were updated.

Evidence: E-0007

E-0007 (supports):

```text
"diff": [{"after": "NX-40U", "before": "NX-40E", "change": "changed", "path": "model"}, {"after": "NX40U-300917", "before": "NX40E-118951", "change": "changed", "path": "serial"}]…"kind": "config"…"name": "hub_dapple_h3rx"…"previous_ts": "2026-02-02T00:02:00Z"…"ts": "2026-02-16T12:00:00Z"
```

### C-002 (observation, validator: valid)

Temperature metrics for hub\_dapple\_h3rx became unusual.

Evidence: E-0014

E-0014 (supports):

```text
"component": "hub_dapple_h3rx"…"direction": "up"…"first_unusual_ts": "2026-02-16T16:00:00Z"…"last_usual_ts": "2026-02-16T12:00:00Z"…"measure": "temp_avg"…"newest": -1.07…"newest_ts": "2026-02-17T00:00:00Z"…"pattern": "step"…"points": 90…"seen_before": []…"state": "unusual"…"usual": -18.41
```

### C-003 (observation, validator: valid)

The share of readings warmer than -15 in ds\_larkspur\_gs2m.daily\_5dsg became unusual.

Evidence: E-0014

E-0014 (supports):

```text
"component": "ds_larkspur_gs2m.daily_5dsg"…"direction": "up"…"first_unusual_ts": "2026-02-17T01:37:09Z"…"last_usual_ts": "2026-02-16T01:36:31Z"…"measure": "share_warmer_than_minus_15"…"newest": 0.115…"newest_ts": "2026-02-17T01:37:09Z"…"pattern": "step"…"points": 16…"seen_before": []…"state": "unusual"…"usual": 0.009
```

### C-004 (causal_link, validator: valid)

The configuration update on hub\_dapple\_h3rx caused an elevation in its temperature measurements, which propagated through the pipeline to increase the warmer-than-minus-15 share in the daily summary.

Evidence: E-0007, E-0014

E-0007 (supports):

```text
"diff": [{"after": "NX-40U", "before": "NX-40E", "change": "changed", "path": "model"}, {"after": "NX40U-300917", "before": "NX40E-118951", "change": "changed", "path": "serial"}]…"kind": "config"…"name": "hub_dapple_h3rx"…"ts": "2026-02-16T12:00:00Z"
```

E-0014 (supports):

```text
"component": "hub_dapple_h3rx"…"direction": "up"…"first_unusual_ts": "2026-02-16T16:00:00Z"…"last_usual_ts": "2026-02-16T12:00:00Z"…"measure": "temp_avg"…"newest": -1.07…"newest_ts": "2026-02-17T00:00:00Z"…"pattern": "step"…"points": 90…"seen_before": []…"state": "unusual"…"usual": -18.41
```

### C-005 (root_cause, validator: valid)

The hardware model and serial configuration update on hub\_dapple\_h3rx led to an abnormal temperature increase, resulting in the critical quality monitor alert for ds\_larkspur\_gs2m.daily\_5dsg.

Evidence: E-0000, E-0007

E-0007 (supports):

```text
"diff": [{"after": "NX-40U", "before": "NX-40E", "change": "changed", "path": "model"}, {"after": "NX40U-300917", "before": "NX40E-118951", "change": "changed", "path": "serial"}]…"kind": "config"…"name": "hub_dapple_h3rx"…"ts": "2026-02-16T12:00:00Z"
```

E-0000 (supports):

```text
"alert_text": "ds_larkspur_gs2m.daily_5dsg: 11.5 % of the frozen-storage readings of 2026-02-16 are warmer than -15, normally less than 2 %. The run of pl_cistern_3gdb ended with status success."…"entity": "pl_cistern_3gdb"…"onset": "2026-02-17T02:10:00Z"…"severity": "critical"…"source": "quality_monitor"
```

## Missing evidence

- Comparison of pipeline output using pre-change vs post-change SQL logic on the same raw data.
- evidence that confirms or rules out this alternative: Upstream data quality degradation in raw readings from hub storage units
- Review of downstream dashboard/alerting expectations vs new pipeline output schema.

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0000 (ingress@1, found)

```text
{
 "alert_text": "ds_larkspur_gs2m.daily_5dsg: 11.5 % of the frozen-storage readings of 2026-02-16 are warmer than -15, normally less than 2 %. The run of pl_cistern_3gdb ended with status success.",
 "entity": "pl_cistern_3gdb",
 "onset": "2026-02-17T02:10:00Z",
 "severity": "critical",
 "source": "quality_monitor"
}
```

### E-0007 (change\_timeline@1, found)

```text
{"diff": [{"after": "NX40E-131562", "before": "NX40E-118377", "change": "changed", "path": "serial"}], "kind": "config", "name": "hub_bracken_w8j9", "previous_ts": "2026-02-02T00:02:00Z", "ts": "2026-02-09T09:44:00Z"}
{"diff": [{"after": "NX-40U", "before": "NX-40E", "change": "changed", "path": "model"}, {"after": "NX40U-300917", "before": "NX40E-118951", "change": "changed", "path": "serial"}], "kind": "config", "name": "hub_dapple_h3rx", "previous_ts": "2026-02-02T00:02:00Z", "ts": "2026-02-16T12:00:00Z"}
{"diff": [{"after": "per_reading", "before": "per_room", "change": "changed", "path": "average"}], "kind": "config", "name": "pl_cistern_3gdb", "previous_ts": "2026-02-02T00:02:00Z", "ts": "2026-02-16T17:58:00Z"}
```

### E-0014 (related\_components@1, found)

```text
{"component": "pl_cistern_3gdb", "measure": "duration_min", "newest": 7.03, "newest_ts": "2026-02-17T01:37:09Z", "points": 16, "state": "usual", "usual": 6.78}
{"component": "ds_gimlet_bt6r.readings_2ttm", "measure": "rows_loaded", "newest": 13397, "newest_ts": "2026-02-17T02:07:32Z", "points": 363, "state": "usual", "usual": 13411}
{"component": "pl_wharf_khh7", "measure": "duration_min", "newest": 2.52, "newest_ts": "2026-02-17T02:07:32Z", "points": 363, "state": "usual", "usual": 2.83}
{"component": "hub_anvil_3f7s", "measure": "readings", "newest": 11511, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 11508}
{"component": "hub_anvil_3f7s", "measure": "temp_avg", "newest": -20.51, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -20.27}
{"component": "hub_anvil_3f7s", "measure": "temp_max", "newest": -16.27, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -15.92}
{"component": "hub_anvil_3f7s", "measure": "temp_min", "newest": -23.8, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -23.45}
{"component": "hub_anvil_3f7s", "measure": "temp_stdev", "newest": 1.15, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 1.18}
{"component": "hub_bracken_w8j9", "measure": "readings", "newest": 9588, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 9586}
{"component": "hub_bracken_w8j9", "measure": "temp_avg", "newest": -19.44, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -19}
{"component": "hub_bracken_w8j9", "measure": "temp_max", "newest": -15.07, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -14.43}
{"component": "hub_bracken_w8j9", "measure": "temp_min", "newest": -22.69, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -22.19}
{"component": "hub_bracken_w8j9", "measure": "temp_stdev", "newest": 1.12, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 1.17}
{"component": "hub_cobble_7sf8", "measure": "readings", "newest": 11517, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 11510}
{"component": "hub_cobble_7sf8", "measure": "temp_avg", "newest": -21.27, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -21.04}
{"component": "hub_cobble_7sf8", "measure": "temp_max", "newest": -17, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -16.69}
{"component": "hub_cobble_7sf8", "measure": "temp_min", "newest": -24.04, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -24.16}
{"component": "hub_cobble_7sf8", "measure": "temp_stdev", "newest": 1.07, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 1.15}
{"component": "hub_dapple_h3rx", "measure": "readings", "newest": 11508, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 11508}
{"component": "hub_dapple_h3rx", "direction": "up", "first_unusual_ts": "2026-02-16T16:00:00Z", "last_usual_ts": "2026-02-16T12:00:00Z", "measure": "temp_avg", "newest": -1.07, "newest_ts": "2026-02-17T00:00:00Z", "pattern": "step", "points": 90, "recent": [["2026-02-16T04:00:00Z", -18.31], ["2026-02-16T08:00:00Z", -18.72], ["2026-02-16T12:00:00Z", -18.28], ["2026-02-16T16:00:00Z", -0.42], ["2026-02-16T20:00:00Z", -1.4], ["2026-02-17T00:00:00Z", -1.07]], "seen_before": [], "state": "unusual", "usual": -18.41}
{"component": "hub_dapple_h3rx", "direction": "up", "first_unusual_ts": "2026-02-16T16:00:00Z", "last_usual_ts": "2026-02-16T12:00:00Z", "measure": "temp_max", "newest": 6.5, "newest_ts": "2026-02-17T00:00:00Z", "pattern": "step", "points": 90, "recent": [["2026-02-16T04:00:00Z", -13.85], ["2026-02-16T08:00:00Z", -13.68], ["2026-02-16T12:00:00Z", -14.32], ["2026-02-16T16:00:00Z", 6.85], ["2026-02-16T20:00:00Z", 7.47], ["2026-02-17T00:00:00Z", 6.5]], "seen_before": [], "state": "unusual", "usual": -14.14}
{"component": "hub_dapple_h3rx", "direction": "up", "first_unusual_ts": "2026-02-16T16:00:00Z", "last_usual_ts": "2026-02-16T12:00:00Z", "measure": "temp_min", "newest": -6.55, "newest_ts": "2026-02-17T00:00:00Z", "pattern": "step", "points": 90, "recent": [["2026-02-16T04:00:00Z", -21.83], ["2026-02-16T08:00:00Z", -22.38], ["2026-02-16T12:00:00Z", -21.06], ["2026-02-16T16:00:00Z", -5.96], ["2026-02-16T20:00:00Z", -7.34], ["2026-02-17T00:00:00Z", -6.55]], "seen_before": [], "state": "unusual", "usual": -21.71}
{"component": "hub_dapple_h3rx", "direction": "up", "first_unusual_ts": "2026-02-16T16:00:00Z", "last_usual_ts": "2026-02-16T12:00:00Z", "measure": "temp_stdev", "newest": 2.16, "newest_ts": "2026-02-17T00:00:00Z", "pattern": "step", "points": 90, "recent": [["2026-02-16T04:00:00Z", 1.24], ["2026-02-16T08:00:00Z", 1.26], ["2026-02-16T12:00:00Z", 1.06], ["2026-02-16T16:00:00Z", 2.07], ["2026-02-16T20:00:00Z", 2.33], ["2026-02-17T00:00:00Z", 2.16]], "seen_before": [], "state": "unusual", "usual": 1.17}
{"component": "hub_ember_j4j8", "measure": "readings", "newest": 9586, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 9591}
{"component": "hub_ember_j4j8", "measure": "temp_avg", "newest": -19.87, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -19.91}
{"component": "hub_ember_j4j8", "measure": "temp_max", "newest": -16.1, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -15.52}
{"component": "hub_ember_j4j8", "measure": "temp_min", "newest": -22.78, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": -23.18}
{"component": "hub_ember_j4j8", "measure": "temp_stdev", "newest": 1.1, "newest_ts": "2026-02-17T00:00:00Z", "points": 90, "state": "usual", "usual": 1.17}
{"component": "ds_larkspur_gs2m.daily_5dsg", "measure": "rows_loaded", "newest": 224, "newest_ts": "2026-02-17T01:37:09Z", "points": 16, "state": "usual", "usual": 224}
{"component": "ds_larkspur_gs2m.daily_5dsg", "direction": "up", "first_unusual_ts": "2026-02-17T01:37:09Z", "last_usual_ts": "2026-02-16T01:36:31Z", "measure": "share_warmer_than_minus_15", "newest": 0.115, "newest_ts": "2026-02-17T01:37:09Z", "pattern": "step", "points": 16, "recent": [["2026-02-12T01:37:34Z", 0.01], ["2026-02-13T01:37:10Z", 0.009], ["2026-02-14T01:36:50Z", 0.009], ["2026-02-15T01:37:31Z", 0.009], ["2026-02-16T01:36:31Z", 0.009], ["2026-02-17T01:37:09Z", 0.115]], "seen_before": [], "state": "unusual", "usual": 0.009}
{"component": "pl_tamarisk_ds8j", "measure": "duration_min", "newest": 1.22, "newest_ts": "2026-02-17T01:16:14Z", "points": 362, "state": "usual", "usual": 1.35}
{"component": "pl_tamarisk_ds8j", "direction": "missing", "first_unusual_ts": "2026-02-17T02:16:14Z", "last_usual_ts": "2026-02-17T01:16:14Z", "measure": "next_duration_min", "newest": null, "newest_ts": "2026-02-17T03:10:00Z", "pattern": "step", "points": 362, "seen_before": [], "state": "unusual"}
{"component": "ds_pewter_cj22.rooms_nj5d", "measure": "rows_loaded", "newest": 224, "newest_ts": "2026-02-17T01:16:14Z", "points": 362, "state": "usual", "usual": 224}
{"component": "ds_pewter_cj22.rooms_nj5d", "direction": "missing", "first_unusual_ts": "2026-02-17T02:16:14Z", "last_usual_ts": "2026-02-17T01:16:14Z", "measure": "next_rows_loaded", "newest": null, "newest_ts": "2026-02-17T03:10:00Z", "pattern": "step", "points": 362, "seen_before": [], "state": "unusual"}
```

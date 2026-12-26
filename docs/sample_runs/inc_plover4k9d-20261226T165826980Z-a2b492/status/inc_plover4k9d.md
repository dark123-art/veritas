# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_plover4k9d, revision 1
- Package hash (sha256): `42671ab6a9dd52993f2bc1c86fe7d0f078c1cd46a448dda835a3283ef3827945`

The package follows as it was written, before any decision.

---

# Approval package: inc\_plover4k9d

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_juniper\_6sn4
- Run: inc\_plover4k9d-20261226T165826980Z-a2b492
- Revision: 1
- Confidence: 0.55 (low), computed by code, not calibrated
- Content hash (sha256): `42671ab6a9dd52993f2bc1c86fe7d0f078c1cd46a448dda835a3283ef3827945`

## Incident summary

Alert on pl\_juniper\_6sn4 (source: volume\_monitor, onset: 2026-05-20T03:15:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: The configuration option drop\_test\_tenants was set to true for pl\_juniper\_6sn4, which filtered out records and caused a drop in rows loaded into ds\_velvet\_w78a.actions\_a2tt Confidence 0.55 (low), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: ds\_velvet\_w78a.actions\_a2tt received fewer than 1.9 million rows in the load of 2026-05-20, about 40 % less than on a normal Wednesday. The run of pl\_juniper\_6sn4 ended with status success.
- entity: pl\_juniper\_6sn4
- onset: 2026-05-20T03:15:00Z
- severity: high
- source: volume\_monitor

## Affected components and dependencies

- Alerting component: pl\_juniper\_6sn4
- Upstream: topic\_driftwood\_3y77 (depth 1, reads), svc\_kestrel\_8xp8 (depth 2, publishes)
- Downstream: ds\_velvet\_w78a.actions\_a2tt (depth 1, writes), pl\_origami\_975d (depth 2, reads), ds\_sextant\_qcz3.funnel\_32as (depth 3, writes)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-05-05T00:04:00Z | E-0012 | {"data": {"engine": "streaming export", "format": "parquet", "schedule": "10 1 \* \* \*", "source": "topic\_driftwood\_3y77"}, "kind": "config", "name": "pl\_ratchet\_day8", "ts": "2026-05-05T00:04:00Z"} |
| 2026-05-06T09:14:00Z | E-0005 | {"actor": "l.moreau", "method": "dashboards.create", "resource": "dash\_weekly\_actions", "ts": "2026-05-06T09:14:00Z"} |
| 2026-05-07T11:26:00Z | E-0006 | {"author": "d.nakagawa", "files": \[{"path": "shared/loaderlib/fresh.py"}, {"path": "shared/loaderlib/tests/test\_fresh.py"}\], "message": "Filter batches with numpy instead of a Python loop, loads take … |
| 2026-05-11T02:30:06Z | E-0001 | {"duration\_s": 1502, "end\_ts": "2026-05-11T02:55:08Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r3a327f0a", "start\_ts": "2026-05-11T02:30:06Z", "status": "success"} |
| 2026-05-11T08:54:00Z | E-0006 | {"author": "e.sorensen", "files": \[{"path": "pl\_juniper\_6sn4/README.md"}\], "message": "Link the runbook in the README", "patch": "+See the runbook for reruns.", "sha": "e2aa002d5e", "ts": "2026-05-11T… |
| 2026-05-12T02:30:02Z | E-0001 | {"duration\_s": 1408, "end\_ts": "2026-05-12T02:53:30Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r8f52dd7c", "start\_ts": "2026-05-12T02:30:02Z", "status": "success"} |
| 2026-05-12T07:45:00Z | E-0005 | {"actor": "platform-ops", "delta": \[{"action": "ADD", "member": "group:research", "role": "viewer"}\], "method": "iam.setPolicy", "resource": "ds\_quarry\_c4qr.archive\_vtc6", "ts": "2026-05-12T07:45:00Z"… |
| 2026-05-13T02:30:06Z | E-0001 | {"duration\_s": 1364, "end\_ts": "2026-05-13T02:52:50Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "redd86ea3", "start\_ts": "2026-05-13T02:30:06Z", "status": "success"} |
| 2026-05-13T09:29:00Z | E-0005 | {"actor": "k.farouk", "detail": "replicas 6 to 8", "method": "services.scale", "resource": "svc\_kestrel\_8xp8", "ts": "2026-05-13T09:29:00Z"} |
| 2026-05-13T09:30:00Z | E-0007 | {"diff": \[{"after": 8, "before": 6, "change": "changed", "path": "replicas"}\], "kind": "config", "name": "svc\_kestrel\_8xp8", "previous\_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-13T09:30:00Z"} |
| 2026-05-14T02:30:05Z | E-0001 | {"duration\_s": 1400, "end\_ts": "2026-05-14T02:53:25Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r00e18c4e", "start\_ts": "2026-05-14T02:30:05Z", "status": "success"} |
| 2026-05-14T15:37:00Z | E-0006 | {"author": "d.nakagawa", "files": \[{"path": "shared/loaderlib/writer.py"}\], "message": "Name the threads of the writer pool", "patch": "- pool = ThreadPoolExecutor(8)\\n+ pool = ThreadPoolExecuto… |
| 2026-05-15T02:30:04Z | E-0001 | {"duration\_s": 1417, "end\_ts": "2026-05-15T02:53:41Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r9ce81c40", "start\_ts": "2026-05-15T02:30:04Z", "status": "success"} |
| 2026-05-16T02:30:07Z | E-0001 | {"duration\_s": 1472, "end\_ts": "2026-05-16T02:54:39Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "rd0876097", "start\_ts": "2026-05-16T02:30:07Z", "status": "success"} |
| 2026-05-17T02:30:04Z | E-0001 | {"duration\_s": 1415, "end\_ts": "2026-05-17T02:53:39Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r251ad0b7", "start\_ts": "2026-05-17T02:30:04Z", "status": "success"} |
| 2026-05-18T02:30:05Z | E-0001 | {"duration\_s": 1486, "end\_ts": "2026-05-18T02:54:51Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "rf5920d51", "start\_ts": "2026-05-18T02:30:05Z", "status": "success"} |
| 2026-05-19T02:30:07Z | E-0001 | {"duration\_s": 1363, "end\_ts": "2026-05-19T02:52:50Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r10a4547c", "start\_ts": "2026-05-19T02:30:07Z", "status": "success"} |
| 2026-05-19T09:50:00Z | E-0006 | {"author": "e.sorensen", "files": \[{"path": "shared/loaderlib/tenants.py"}\], "message": "Leave out events of test tenants when drop\_test\_tenants is set", "patch": "+def drop\_test(batch, test\_tenants):… |
| 2026-05-19T10:04:00Z | E-0005 | {"actor": "e.sorensen", "detail": "drop\_test\_tenants set to true", "method": "pipelines.update", "resource": "pl\_juniper\_6sn4", "ts": "2026-05-19T10:04:00Z"} |
| 2026-05-19T10:05:00Z | E-0005 | {"actor": "e.sorensen", "detail": "drop\_test\_tenants set to true", "method": "pipelines.update", "resource": "pl\_mosaic\_89p8", "ts": "2026-05-19T10:05:00Z"} |
| 2026-05-19T10:05:00Z | E-0007 | {"diff": \[{"after": true, "before": false, "change": "changed", "path": "drop\_test\_tenants"}\], "kind": "config", "name": "pl\_juniper\_6sn4", "previous\_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-19T10:… |
| 2026-05-19T10:05:00Z | E-0007 | {"diff": \[{"after": true, "before": false, "change": "changed", "path": "drop\_test\_tenants"}\], "kind": "config", "name": "pl\_mosaic\_89p8", "previous\_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-19T10:0… |
| 2026-05-19T10:05:00Z | E-0012 | {"data": {"batch\_rows": 50000, "drop\_test\_tenants": true, "schedule": "30 2 \* \* \*", "source": "topic\_driftwood\_3y77", "watermark": "highest seq already in target", "window": "previous UTC day"}, "kind… |
| 2026-05-19T10:05:00Z | E-0012 | {"data": {"batch\_rows": 50000, "drop\_test\_tenants": true, "schedule": "0 2 \* \* \*", "source": "topic\_parsnip\_j5wv", "watermark": "highest seq already in target", "window": "previous UTC day"}, "kind": … |
| 2026-05-19T15:20:00Z | E-0006 | {"author": "k.farouk", "files": \[{"path": "svc\_kestrel\_8xp8/publisher.go"}\], "message": "8.2.0: publish events in groups of up to 100", "patch": "-\\tfor \_, e := range evs { p.Send(e) }\\n+\\tfor \_, g :=… |
| 2026-05-19T15:31:17Z | E-0004 | {"baseline\_count": 6, "count": 2, "example": "trace exporter queue is full, 640 spans dropped", "first\_seen": "2026-05-19T15:31:17Z", "last\_seen": "2026-05-19T17:59:47Z", "new\_vs\_baseline": false, "re… |
| 2026-05-19T16:01:00Z | E-0005 | {"actor": "k.farouk", "detail": "8.1.4 to 8.2.0", "method": "services.deploy", "resource": "svc\_kestrel\_8xp8", "ts": "2026-05-19T16:01:00Z"} |
| 2026-05-19T16:02:00Z | E-0007 | {"diff": \[{"after": "batched", "before": "single", "change": "changed", "path": "publish\_mode"}, {"after": "8.2.0", "before": "8.1.4", "change": "changed", "path": "version"}\], "kind": "config", "name… |
| 2026-05-19T16:02:00Z | E-0012 | {"data": {"publish\_mode": "batched", "replicas": 8, "version": "8.2.0"}, "kind": "config", "name": "svc\_kestrel\_8xp8", "ts": "2026-05-19T16:02:00Z"} |
| 2026-05-19T16:09:02Z | E-0004 | {"baseline\_count": 0, "count": 2, "example": "publish group closed early with 37 events after 200 ms", "first\_seen": "2026-05-19T16:09:02Z", "last\_seen": "2026-05-19T22:41:33Z", "new\_vs\_baseline": tru… |
| 2026-05-20T01:14:25Z | E-0004 | {"baseline\_count": 2, "count": 1, "example": "listing of temporary files took 13 s", "first\_seen": "2026-05-20T01:14:25Z", "last\_seen": "2026-05-20T01:14:25Z", "new\_vs\_baseline": false, "resources": \[… |
| 2026-05-20T02:30:04Z | E-0001 | {"duration\_s": 1425, "end\_ts": "2026-05-20T02:53:49Z", "pipeline": "pl\_juniper\_6sn4", "run\_id": "r3babe41f", "start\_ts": "2026-05-20T02:30:04Z", "status": "success"} |
| 2026-05-20T03:15:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | pipeline | The pipeline pl\_juniper\_6sn4 dropped approximately 40% of its rows because the configuration option 'drop\_test\_tenants' was enabled, filtering out test tenant records that normally account for ~40% of the volume. | 0.35 | 0.85 | 1 (E-0005, E-0006, E-0007, E-0012) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | data\_quality | Upstream service svc\_kestrel\_8xp8 published fewer events or encountered publisher grouping issues, resulting in insufficient data volume supplied to topic\_driftwood\_3y77. | 0.25 | 0.05 | 1 (E-0014) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown (benign) | The volume drop is a benign anomaly or measurement artifact, and the table's own history shows normal cyclical fluctuations or self-correcting behavior on subsequent loads. | 0.10 | 0.04 | 1 (E-0014) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | framework\_app\_code\_defect | A defect in the shared loader library batch filtering logic introduced via numpy array conversion caused rows to be incorrectly filtered out during load processing. | 0.15 | 0.03 | 1 (E-0006) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | An undetermined systemic platform or infrastructure failure occurred during the execution window of pl\_juniper\_6sn4, causing incomplete data ingestion despite a success status. | 0.15 | 0.03 | 1 (E-0000) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 8. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T16:58:27.018552+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T16:58:27.023279+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T16:58:27.042959+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T16:58:27.060411+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_juniper\_6sn4"} |
| 2026-12-26T16:58:27.062605+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_juniper\_6sn4"} |
| 2026-12-26T16:58:27.065681+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_juniper\_6sn4"} |
| 2026-12-26T16:58:27.068526+00:00 | baseline | schema\_diff | ran | E-0010 | {"entity": "ds\_velvet\_w78a.actions\_a2tt"} |
| 2026-12-26T16:58:27.145002+00:00 | baseline | related\_components | ran | E-0011, E-0012, E-0013, E-0014 | {"entity": "pl\_juniper\_6sn4"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T16:58:27.004506+00:00 | run\_start |  |
| 2026-12-26T16:58:27.152280+00:00 | suspect\_tests | 11 possible causes tested by code |
| 2026-12-26T16:58:32.066466+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T16:58:40.983917+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-26T16:58:44.496082+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-26T16:58:52.884357+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T16:58:52.887862+00:00 | suspect\_verdict | the cause named by the diagnosis: untested |
| 2026-12-26T16:58:59.759488+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T16:58:59.766969+00:00 | suspect\_verdict | the cause named by the diagnosis: untested |
| 2026-12-26T16:58:59.769199+00:00 | calibration | confidence 0.55 (low) |
| 2026-12-26T16:58:59.772171+00:00 | remediation |  |
| 2026-12-26T16:58:59.773163+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause could not be tested (S-3): pl\_juniper\_6sn4: at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once; pl\_juniper\_6sn4: pl\_mosaic\_89p8 also has this change and stayed healthy; pl\_ratchet\_day8 does not, and stayed healthy
- The problem began at 2026-05-20T02:53:49Z, 0.4 h before the alert; last normal at 2026-05-19T02:52:50Z
- Sign: rows\_loaded of ds\_velvet\_w78a.actions\_a2tt is unusual: 1879241, usually 3072718
- Related jobs: pl\_ratchet\_day8: healthy; pl\_mosaic\_89p8: healthy

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | config of svc\_kestrel\_8xp8: publish\_mode "single" -&gt; "batched"; version "8.1.4" -&gt; "8.2.0" | 2026-05-19T16:02:00Z | timing: unclear (at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: passed (svc\_kestrel\_8xp8 is pl\_juniper\_6sn4 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_ratchet\_day8 also uses svc\_kestrel\_8xp8 and stayed healthy; pl\_mosaic\_89p8 does not, and stayed healthy) | open | E-0005, E-0007 |
| S-2 | commit 5378a8c863 to svc\_kestrel\_8xp8/publisher.go | 2026-05-19T15:20:00Z | timing: unclear (at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: passed (svc\_kestrel\_8xp8 is pl\_juniper\_6sn4 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_juniper\_6sn4 ran); related jobs: unclear (pl\_ratchet\_day8, pl\_mosaic\_89p8 does not, and stayed healthy) | open | E-0006 |
| S-3 | config of pl\_juniper\_6sn4: drop\_test\_tenants false -&gt; true | 2026-05-19T10:05:00Z | timing: unclear (at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: passed (pl\_juniper\_6sn4 is pl\_juniper\_6sn4 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_mosaic\_89p8 also has this change and stayed healthy; pl\_ratchet\_day8 does not, and stayed healthy) | open | E-0005, E-0007 |
| S-4 | config of svc\_kestrel\_8xp8: replicas 6 -&gt; 8 | 2026-05-13T09:30:00Z | timing: unclear (at least 7 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: passed (svc\_kestrel\_8xp8 is pl\_juniper\_6sn4 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: unclear (pl\_ratchet\_day8 also uses svc\_kestrel\_8xp8 and stayed healthy; pl\_mosaic\_89p8 does not, and stayed healthy) | open | E-0005, E-0007 |
| S-5 | commit e2aa002d5e to pl\_juniper\_6sn4/README.md | 2026-05-11T08:54:00Z | timing: unclear (at least 9 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: passed (pl\_juniper\_6sn4 is pl\_juniper\_6sn4 itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_juniper\_6sn4 ran); related jobs: unclear (pl\_ratchet\_day8, pl\_mosaic\_89p8 does not, and stayed healthy) | open | E-0006 |
| S-6 | config of pl\_mosaic\_89p8: drop\_test\_tenants false -&gt; true | 2026-05-19T10:05:00Z | timing: unclear (at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record connects pl\_mosaic\_89p8 to pl\_juniper\_6sn4); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005, E-0007 |
| S-7 | commit e8c9a8ae44 to shared/loaderlib/tenants.py | 2026-05-19T09:50:00Z | timing: unclear (at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record shows that pl\_juniper\_6sn4 uses these files); version in use: could not be tested (no record says which version pl\_juniper\_6sn4 ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0006 |
| S-8 | commit b10aae91bb to shared/loaderlib/writer.py | 2026-05-14T15:37:00Z | timing: unclear (at least 6 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record shows that pl\_juniper\_6sn4 uses these files); version in use: could not be tested (no record says which version pl\_juniper\_6sn4 ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0006 |
| S-9 | iam.setPolicy on ds\_quarry\_c4qr.archive\_vtc6: \[{"action": "ADD", "member": "group:research", "role": "viewer"}\] | 2026-05-12T07:45:00Z | timing: unclear (at least 8 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record connects ds\_quarry\_c4qr.archive\_vtc6 to pl\_juniper\_6sn4); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-10 | commit ccdf631096 to shared/loaderlib/fresh.py, shared/loaderlib/tests/test\_fresh.py | 2026-05-07T11:26:00Z | timing: unclear (at least 10 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record shows that pl\_juniper\_6sn4 uses these files); version in use: could not be tested (no record says which version pl\_juniper\_6sn4 ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0006 |
| S-11 | dashboards.create on dash\_weekly\_actions | 2026-05-06T09:14:00Z | timing: unclear (at least 10 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once); reach: unclear (no record connects dash\_weekly\_actions to pl\_juniper\_6sn4); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |

## Diagnosis

- Root cause: The configuration option drop\_test\_tenants was set to true for pl\_juniper\_6sn4, which filtered out records and caused a drop in rows loaded into ds\_velvet\_w78a.actions\_a2tt (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: pipeline
- Verifier verdict: upheld
- What limits the confidence: the suspected cause could not be tested against the recorded data

Causal chain:

1. The configuration of pl\_juniper\_6sn4 had drop\_test\_tenants changed
2. The metric rows\_loaded of ds\_velvet\_w78a.actions\_a2tt was unusual
3. Enabling drop\_test\_tenants caused pl\_juniper\_6sn4 to filter out records, resulting in fewer rows loaded into ds\_velvet\_w78a.actions\_a2tt

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

A cause is suspected but not proven. No change is recommended. Make the checks below, then investigate again.

- Strategy: investigate further
- Addresses: C-005
- Risk: low
- Data loss possible: no
- Written by: code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: data is missing: Enabling drop\_test\_tenants caused pl\_juniper\_6sn4 to filter out records, resulting in fewer rows loaded into ds\_velvet\_w78a.actions\_a2tt \[E-0007, E-0014\]
- Not repaired by the change: No change is recommended yet. Even after the fault is stopped, data already written since 2026-05-20T02:53:49Z may remain missing.
- Recovery: UNKNOWN: the cited evidence does not show whether the source, a copy or a backup still holds the data that a recovery would need
- Recovery deadline: none shown by the evidence

### Step 1 (immediate): Look for the missing evidence

- Component: pl\_juniper\_6sn4 (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: see the missing evidence
- Based on: no claim
- Rollback: not needed, it changes nothing
- Validation: Confirm that the evidence is available, so that a new investigation can cite it

Check:

```text
No change. Still missing: The suspected cause could not be tested: pl_juniper_6sn4: at least 1 healthy run(s) of pl_juniper_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once; pl_juniper_6sn4: pl_mosaic_89p8 also has this change and stayed healthy; pl_ratchet_day8 does not, and stayed healthy. A run or measurement that differs only in this point, or a record about pl_juniper_6sn4 that names it, would settle it
```

### Step 2 (recovery): Find out how much data is affected and whether it can be recovered

- Component: pl\_juniper\_6sn4 (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Stopping the fault does not repair data that is already missing
- Based on: C-004, E-0007, E-0014
- Rollback: not needed, it changes nothing
- Validation: Confirm that there is a list of the affected period, and for each part of it a source that still holds the data or a note that there is none

Check:

```text
No change. List the days or partitions affected since 2026-05-20T02:53:49Z, and check whether the source, a copy or a backup still holds that data and how long it is kept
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

- the suspected cause did not pass the tests against the recorded data, so only read-only checks are recommended

### Components affected

| Component | How |
|---|---|
| pl\_juniper\_6sn4 | raised the alert |
| ds\_velvet\_w78a.actions\_a2tt | downstream of the alerting component; may see the effect |
| pl\_origami\_975d | downstream of the alerting component; may see the effect |
| ds\_sextant\_qcz3.funnel\_32as | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

The configuration of pl\_juniper\_6sn4 had drop\_test\_tenants changed

Evidence: E-0007

E-0007 (supports):

```text
"diff": [{"after": true, "before": false, "change": "changed", "path": "drop_test_tenants"}]…"kind": "config"…"name": "pl_juniper_6sn4"…"ts": "2026-05-19T10:05:00Z"
```

### C-002 (observation, validator: valid)

The pipeline finished with status success

Evidence: E-0001

E-0001 (supports):

```text
"end_ts": "2026-05-20T02:53:49Z"…"pipeline": "pl_juniper_6sn4"…"run_id": "r3babe41f"…"start_ts": "2026-05-20T02:30:04Z"…"status": "success"
```

### C-003 (observation, validator: valid)

The metric rows\_loaded of ds\_velvet\_w78a.actions\_a2tt was unusual

Evidence: E-0014

E-0014 (supports):

```text
"component": "ds_velvet_w78a.actions_a2tt"…"measure": "rows_loaded"…"newest": 1879241…"state": "unusual"
```

### C-004 (causal_link, validator: valid)

Enabling drop\_test\_tenants caused pl\_juniper\_6sn4 to filter out records, resulting in fewer rows loaded into ds\_velvet\_w78a.actions\_a2tt

Evidence: E-0007, E-0014

E-0007 (supports):

```text
"diff": [{"after": true, "before": false, "change": "changed", "path": "drop_test_tenants"}]…"name": "pl_juniper_6sn4"…"ts": "2026-05-19T10:05:00Z"
```

E-0014 (supports):

```text
"component": "ds_velvet_w78a.actions_a2tt"…"measure": "rows_loaded"…"newest": 1879241
```

### C-005 (root_cause, validator: valid)

The configuration option drop\_test\_tenants was set to true for pl\_juniper\_6sn4, which filtered out records and caused a drop in rows loaded into ds\_velvet\_w78a.actions\_a2tt

Evidence: E-0007, E-0014

E-0007 (supports):

```text
"diff": [{"after": true, "before": false, "change": "changed", "path": "drop_test_tenants"}]…"name": "pl_juniper_6sn4"…"ts": "2026-05-19T10:05:00Z"
```

E-0014 (supports):

```text
"component": "ds_velvet_w78a.actions_a2tt"…"newest": 1879241
```

## Missing evidence

- The suspected cause could not be tested: pl\_juniper\_6sn4: at least 1 healthy run(s) of pl\_juniper\_6sn4 came after it and before the problem began at 2026-05-20T02:53:49Z, so it did not act at once; pl\_juniper\_6sn4: pl\_mosaic\_89p8 also has this change and stayed healthy; pl\_ratchet\_day8 does not, and stayed healthy. A run or measurement that differs only in this point, or a record about pl\_juniper\_6sn4 that names it, would settle it

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"duration_s": 1502, "end_ts": "2026-05-11T02:55:08Z", "pipeline": "pl_juniper_6sn4", "run_id": "r3a327f0a", "start_ts": "2026-05-11T02:30:06Z", "status": "success"}
{"duration_s": 1408, "end_ts": "2026-05-12T02:53:30Z", "pipeline": "pl_juniper_6sn4", "run_id": "r8f52dd7c", "start_ts": "2026-05-12T02:30:02Z", "status": "success"}
{"duration_s": 1364, "end_ts": "2026-05-13T02:52:50Z", "pipeline": "pl_juniper_6sn4", "run_id": "redd86ea3", "start_ts": "2026-05-13T02:30:06Z", "status": "success"}
{"duration_s": 1400, "end_ts": "2026-05-14T02:53:25Z", "pipeline": "pl_juniper_6sn4", "run_id": "r00e18c4e", "start_ts": "2026-05-14T02:30:05Z", "status": "success"}
{"duration_s": 1417, "end_ts": "2026-05-15T02:53:41Z", "pipeline": "pl_juniper_6sn4", "run_id": "r9ce81c40", "start_ts": "2026-05-15T02:30:04Z", "status": "success"}
{"duration_s": 1472, "end_ts": "2026-05-16T02:54:39Z", "pipeline": "pl_juniper_6sn4", "run_id": "rd0876097", "start_ts": "2026-05-16T02:30:07Z", "status": "success"}
{"duration_s": 1415, "end_ts": "2026-05-17T02:53:39Z", "pipeline": "pl_juniper_6sn4", "run_id": "r251ad0b7", "start_ts": "2026-05-17T02:30:04Z", "status": "success"}
{"duration_s": 1486, "end_ts": "2026-05-18T02:54:51Z", "pipeline": "pl_juniper_6sn4", "run_id": "rf5920d51", "start_ts": "2026-05-18T02:30:05Z", "status": "success"}
{"duration_s": 1363, "end_ts": "2026-05-19T02:52:50Z", "pipeline": "pl_juniper_6sn4", "run_id": "r10a4547c", "start_ts": "2026-05-19T02:30:07Z", "status": "success"}
{"duration_s": 1425, "end_ts": "2026-05-20T02:53:49Z", "pipeline": "pl_juniper_6sn4", "run_id": "r3babe41f", "start_ts": "2026-05-20T02:30:04Z", "status": "success"}
summary: {"failed": 0, "first_failed_start_ts": null, "last_success_start_ts": "2026-05-20T02:30:04Z", "median_duration_s": 1416.0, "runs": 10}
```

### E-0007 (change\_timeline@1, found)

```text
{"diff": [{"after": true, "before": false, "change": "changed", "path": "drop_test_tenants"}], "kind": "config", "name": "pl_juniper_6sn4", "previous_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-19T10:05:00Z"}
{"diff": [{"after": true, "before": false, "change": "changed", "path": "drop_test_tenants"}], "kind": "config", "name": "pl_mosaic_89p8", "previous_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-19T10:05:00Z"}
{"diff": [{"after": 8, "before": 6, "change": "changed", "path": "replicas"}], "kind": "config", "name": "svc_kestrel_8xp8", "previous_ts": "2026-05-05T00:04:00Z", "ts": "2026-05-13T09:30:00Z"}
{"diff": [{"after": "batched", "before": "single", "change": "changed", "path": "publish_mode"}, {"after": "8.2.0", "before": "8.1.4", "change": "changed", "path": "version"}], "kind": "config", "name": "svc_kestrel_8xp8", "previous_ts": "2026-05-13T09:30:00Z", "ts": "2026-05-19T16:02:00Z"}
```

### E-0014 (related\_components@1, found)

```text
{"component": "pl_juniper_6sn4", "measure": "duration_min", "newest": 23.75, "newest_ts": "2026-05-20T02:53:49Z", "points": 16, "state": "usual", "usual": 24.18}
{"component": "topic_driftwood_3y77", "measure": "events_published", "newest": 3141226, "newest_ts": "2026-05-20T00:00:00Z", "points": 16, "state": "usual", "usual": 3072718}
{"component": "topic_driftwood_3y77", "measure": "last_seq", "newest": 2148740660, "newest_ts": "2026-05-20T00:00:00Z", "points": 17, "state": "usual", "usual": 2123734219}
{"component": "ds_velvet_w78a.actions_a2tt", "direction": "down", "first_unusual_ts": "2026-05-20T02:53:49Z", "last_usual_ts": "2026-05-19T02:52:50Z", "measure": "rows_loaded", "newest": 1879241, "newest_ts": "2026-05-20T02:53:49Z", "pattern": "step", "points": 16, "recent": [["2026-05-15T02:53:41Z", 3084644], ["2026-05-16T02:54:39Z", 3072718], ["2026-05-17T02:53:39Z", 2485378], ["2026-05-18T02:54:51Z", 2468471], ["2026-05-19T02:52:50Z", 3041629], ["2026-05-20T02:53:49Z", 1879241]], "seen_before": [], "state": "unusual", "usual": 3072718}
{"component": "pl_ratchet_day8", "measure": "duration_min", "newest": 30.95, "newest_ts": "2026-05-20T01:41:02Z", "points": 16, "state": "usual", "usual": 32.68}
{"component": "ds_quarry_c4qr.archive_vtc6", "measure": "rows_loaded", "newest": 3141226, "newest_ts": "2026-05-20T01:41:02Z", "points": 16, "state": "usual", "usual": 3072718}
{"component": "pl_mosaic_89p8", "measure": "duration_min", "newest": 3.83, "newest_ts": "2026-05-20T02:03:53Z", "points": 16, "state": "usual", "usual": 4.17}
{"component": "ds_walnut_6c5j.claims_5fp4", "measure": "rows_loaded", "newest": 192105, "newest_ts": "2026-05-20T02:03:53Z", "points": 16, "state": "usual", "usual": 189472}
```

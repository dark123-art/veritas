# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_quasdrip82, revision 1
- Package hash (sha256): `edc7040cabe455db13e42994b6aa2b4aed21ced532b0c2f532e8b1d307611b87`

The package follows as it was written, before any decision.

---

# Approval package: inc\_quasdrip82

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_ulbrost\_6kda
- Run: inc\_quasdrip82-20261226T170647797Z-e01237
- Revision: 1
- Confidence: 0.60 (medium), computed by code, not calibrated
- Content hash (sha256): `edc7040cabe455db13e42994b6aa2b4aed21ced532b0c2f532e8b1d307611b87`

## Incident summary

Alert on pl\_ulbrost\_6kda (source: freshness, onset: 2026-08-20T05:25:00Z). Triage verdict: incident; severity: sev2. Asserted root cause: Upstream pipeline execution time growth caused pl\_ulbrost\_6kda to execute before upstream completion, leading to stale data emission and freshness limit violations. Confidence 0.60 (medium), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: ds\_gimwolt\_r9cs.skelmup\_d2ya is out of date: its newest data is older than the limit of 24 hours
- entity: pl\_ulbrost\_6kda
- onset: 2026-08-20T05:25:00Z
- severity: HIGH
- source: freshness

## Affected components and dependencies

- Alerting component: pl\_ulbrost\_6kda
- Upstream: ds\_gimwolt\_r9cs.brodnik\_8wfe (depth 1, reads), pl\_zufjeck\_n3we (depth 2, writes), ds\_gimwolt\_r9cs.hesplin\_q5vt (depth 3, reads)
- Downstream: ds\_gimwolt\_r9cs.skelmup\_d2ya (depth 1, writes), dash\_mastplim\_5vhc (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-07-30T11:00:00Z | E-0011 | {"data": {"depends\_on": \[\], "image": "worker:311", "trigger": {"cron": "45 3 \* \* \*"}, "workers": 6}, "kind": "config", "name": "pl\_zufjeck\_n3we", "ts": "2026-07-30T11:00:00Z"} |
| 2026-07-30T11:00:00Z | E-0011 | {"data": {"depends\_on": \[\], "freshness\_limit\_hours": 48, "image": "reader:118", "trigger": {"cron": "57 4 \* \* \*"}, "workers": 4}, "kind": "config", "name": "pl\_cogmast\_b4zu", "ts": "2026-07-30T11:00:0… |
| 2026-08-11T04:55:00Z | E-0001 | {"duration\_s": 450, "pipeline": "pl\_ulbrost\_6kda", "rows": 2590784, "run\_id": "x022", "start\_ts": "2026-08-11T04:55:00Z", "status": "success"} |
| 2026-08-11T10:15:00Z | E-0005 | {"delta": \[\], "method": "google.iam.admin.v1.CreateServiceAccount", "principal": "user:«EMAIL\_aa3f28»", "resource": "projects/p-lab-q2", "ts": "2026-08-11T10:15:00Z"} |
| 2026-08-12T04:55:00Z | E-0001 | {"duration\_s": 454, "pipeline": "pl\_ulbrost\_6kda", "rows": 2749024, "run\_id": "x026", "start\_ts": "2026-08-12T04:55:00Z", "status": "success"} |
| 2026-08-12T09:44:00Z | E-0006 | {"author": "Maren «EMAIL\_01ca68»", "files": \[{"path": "dashboards/weekly.json", "status": "modified"}\], "message": "Remove unused chart", "sha": "1b16612083df", "ts": "2026-08-12T09:44:00Z"} |
| 2026-08-13T04:55:00Z | E-0001 | {"duration\_s": 464, "pipeline": "pl\_ulbrost\_6kda", "rows": 2824778, "run\_id": "x030", "start\_ts": "2026-08-13T04:55:00Z", "status": "success"} |
| 2026-08-14T04:55:00Z | E-0001 | {"duration\_s": 501, "pipeline": "pl\_ulbrost\_6kda", "rows": 3040284, "run\_id": "x034", "start\_ts": "2026-08-14T04:55:00Z", "status": "success"} |
| 2026-08-15T04:55:00Z | E-0001 | {"duration\_s": 510, "pipeline": "pl\_ulbrost\_6kda", "rows": 3055495, "run\_id": "x038", "start\_ts": "2026-08-15T04:55:00Z", "status": "success"} |
| 2026-08-16T04:55:00Z | E-0001 | {"duration\_s": 528, "pipeline": "pl\_ulbrost\_6kda", "rows": 3215310, "run\_id": "x042", "start\_ts": "2026-08-16T04:55:00Z", "status": "success"} |
| 2026-08-17T04:55:00Z | E-0001 | {"duration\_s": 510, "pipeline": "pl\_ulbrost\_6kda", "rows": 3295732, "run\_id": "x046", "start\_ts": "2026-08-17T04:55:00Z", "status": "success"} |
| 2026-08-18T04:55:00Z | E-0001 | {"duration\_s": 538, "pipeline": "pl\_ulbrost\_6kda", "rows": 3369264, "run\_id": "x050", "start\_ts": "2026-08-18T04:55:00Z", "status": "success"} |
| 2026-08-18T14:25:00Z | E-0006 | {"author": "Maren «EMAIL\_01ca68»", "files": \[{"path": "tests/data/sample.csv", "status": "modified"}\], "message": "Update test fixtures", "sha": "abfb120614cd", "ts": "2026-08-18T14:25:00Z"} |
| 2026-08-19T04:55:00Z | E-0001 | {"duration\_s": 542, "pipeline": "pl\_ulbrost\_6kda", "rows": 3541489, "run\_id": "x054", "start\_ts": "2026-08-19T04:55:00Z", "status": "success"} |
| 2026-08-19T04:57:31Z | E-0014 | {"baseline\_count": 3, "count": 1, "example": "progress report not delivered (attempt 1 of 3), sent again after 4 s", "first\_seen": "2026-08-19T04:57:31Z", "last\_seen": "2026-08-19T04:57:31Z", "new\_vs\_… |
| 2026-08-19T04:58:44Z | E-0014 | {"baseline\_count": 10, "count": 2, "example": "lease renewal took 3 s, continuing", "first\_seen": "2026-08-19T04:58:44Z", "last\_seen": "2026-08-20T05:00:10Z", "new\_vs\_baseline": false, "resources": \["… |
| 2026-08-19T08:50:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_01ca68»", "resource": "ds\_gimwolt\_r9cs.tmp\_ab4", "ts": "2026-08-19T08:50:00Z"} |
| 2026-08-19T13:10:00Z | E-0006 | {"author": "Teo «EMAIL\_aa3f28»", "files": \[{"path": "lib/partition\_reader.py", "status": "modified"}\], "message": "Look up the newest input partition through the catalog client", "patch": "- part =… |
| 2026-08-19T15:30:00Z | E-0005 | {"delta": \[\], "method": "jobs.update", "principal": "user:deploy-bot", "resource": "pl\_ulbrost\_6kda", "ts": "2026-08-19T15:30:00Z"} |
| 2026-08-19T15:30:00Z | E-0005 | {"delta": \[\], "method": "jobs.update", "principal": "user:deploy-bot", "resource": "pl\_ynsverd\_t7ph", "ts": "2026-08-19T15:30:00Z"} |
| 2026-08-19T15:30:00Z | E-0007 | {"diff": \[{"after": "reader:119", "before": "reader:118", "change": "changed", "path": "image"}\], "kind": "config", "name": "pl\_ulbrost\_6kda", "previous\_ts": "2026-07-30T11:00:00Z", "ts": "2026-08-19T… |
| 2026-08-19T15:30:00Z | E-0007 | {"diff": \[{"after": "reader:119", "before": "reader:118", "change": "changed", "path": "image"}\], "kind": "config", "name": "pl\_ynsverd\_t7ph", "previous\_ts": "2026-07-30T11:00:00Z", "ts": "2026-08-19T… |
| 2026-08-19T15:30:00Z | E-0011 | {"data": {"depends\_on": \[\], "freshness\_limit\_hours": 24, "image": "reader:119", "trigger": {"cron": "55 4 \* \* \*"}, "workers": 4}, "kind": "config", "name": "pl\_ulbrost\_6kda", "ts": "2026-08-19T15:30:0… |
| 2026-08-19T15:30:00Z | E-0011 | {"data": {"depends\_on": \[\], "freshness\_limit\_hours": 24, "image": "reader:119", "trigger": {"cron": "15 5 \* \* \*"}, "workers": 4}, "kind": "config", "name": "pl\_ynsverd\_t7ph", "ts": "2026-08-19T15:30:0… |
| 2026-08-20T04:55:00Z | E-0001 | {"duration\_s": 552, "pipeline": "pl\_ulbrost\_6kda", "rows": 3541489, "run\_id": "x058", "start\_ts": "2026-08-20T04:55:00Z", "status": "success"} |
| 2026-08-20T05:00:10Z | E-0004 | {"baseline\_count": 9, "count": 1, "example": "lease renewal took 7 s, continuing", "first\_seen": "2026-08-20T05:00:10Z", "last\_seen": "2026-08-20T05:00:10Z", "new\_vs\_baseline": false, "resources": \["p… |
| 2026-08-20T05:25:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | pipeline | Pipeline pl\_ulbrost\_6kda executes before upstream pl\_zufjeck\_n3we completes due to increasing upstream execution time. | 0.45 | 0.85 | 1 (E-0012) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | framework\_app\_code\_defect | An upstream partition lookup bug causes reader jobs to fetch stale partitions when catalog lookups fail. | 0.15 | 0.05 | 1 (E-0006) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | infra\_config\_change | Worker container image upgrade introduces serialization bugs preventing proper row emission. | 0.15 | 0.05 | 1 (E-0007) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown | An undetermined systemic platform or resource contention issue caused job execution anomalies across multiple pipelines. | 0.15 | 0.03 | 1 (E-0012) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown (benign) | The freshness alert is a transient measurement artifact caused by a temporary reporting lag in dataset metadata. | 0.10 | 0.02 | 1 (E-0012) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 8. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:06:47.824755+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:06:47.827790+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:06:47.833434+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:06:47.842413+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_ulbrost\_6kda"} |
| 2026-12-26T17:06:47.844309+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_ulbrost\_6kda"} |
| 2026-12-26T17:06:47.847493+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_ulbrost\_6kda"} |
| 2026-12-26T17:06:47.918587+00:00 | baseline | related\_components | ran | E-0010, E-0011, E-0012, E-0013 | {"entity": "pl\_ulbrost\_6kda"} |
| 2026-12-26T17:09:29.098453+00:00 | verifier | error\_cluster | ran | E-0014 | {"entity": "pl\_zufjeck\_n3we", "window\_start": "2026-08-19T03:45:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:06:47.820366+00:00 | run\_start |  |
| 2026-12-26T17:06:47.925885+00:00 | suspect\_tests | 11 possible causes tested by code |
| 2026-12-26T17:06:50.195134+00:00 | triage | verdict incident, severity sev2 |
| 2026-12-26T17:07:08.614700+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-26T17:07:11.698178+00:00 | step | step 1: stop; 5 posterior updates accepted, 0 rejected |
| 2026-12-26T17:07:18.049254+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-26T17:07:18.055953+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:09:35.734457+00:00 | verifier | round 1: verdict weakened |
| 2026-12-26T17:09:35.744346+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:09:35.746955+00:00 | calibration | confidence 0.6 (medium) |
| 2026-12-26T17:09:40.531294+00:00 | remediation |  |
| 2026-12-26T17:09:40.532235+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-1): timing: it came before the first bad run or measurement (2026-08-20T04:55:00Z); reach: pl\_ulbrost\_6kda depends on pl\_zufjeck\_n3we; related\_jobs: pl\_cogmast\_b4zu also uses pl\_zufjeck\_n3we and shows the same problem; pl\_ynsverd\_t7ph also uses pl\_zufjeck\_n3we and stayed healthy
- The problem began at 2026-08-20T04:55:00Z, 0.5 h before the alert; last normal at 2026-08-19T05:04:02Z
- Sign: rows of pl\_ulbrost\_6kda is exactly the value of the run before (3541489)
- Sign: data\_age\_hours of ds\_gimwolt\_r9cs.skelmup\_d2ya is unusual: 29.1, usually 5
- Sign: rows\_loaded of ds\_gimwolt\_r9cs.skelmup\_d2ya is exactly the value of the run before (3541489)
- Related jobs: pl\_cogmast\_b4zu: affected; pl\_ynsverd\_t7ph: healthy

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | pl\_ulbrost\_6kda started before the latest run of pl\_zufjeck\_n3we had finished (since 2026-08-20T04:55:00Z); duration\_s of pl\_zufjeck\_n3we has moved gradually: 4466, usually 2598 (since 2026-08-10T03:45:00Z); rows of pl\_zufjeck\_n3we has moved gradually: 3875859, usually 2250048 (since 2026-08-10T03:45:00Z) | 2026-08-10T03:45:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z)); reach: passed (pl\_ulbrost\_6kda depends on pl\_zufjeck\_n3we); related jobs: passed (pl\_cogmast\_b4zu also uses pl\_zufjeck\_n3we and shows the same problem; pl\_ynsverd\_t7ph also uses pl\_zufjeck\_n3we and stayed healthy) | supported | E-0012 |
| S-2 | rows\_loaded of ds\_gimwolt\_r9cs.brodnik\_8wfe has moved gradually: 3875859, usually 2250048 (since 2026-08-10T04:31:54Z) | 2026-08-10T04:31:54Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z)); reach: passed (pl\_ulbrost\_6kda depends on ds\_gimwolt\_r9cs.brodnik\_8wfe); related jobs: passed (pl\_cogmast\_b4zu also uses ds\_gimwolt\_r9cs.brodnik\_8wfe and shows the same problem; pl\_ynsverd\_t7ph also uses ds\_gimwolt\_r9cs.brodnik\_8wfe and stayed healthy); turning point: unclear (it was already going on while pl\_ulbrost\_6kda was still fine (2026-08-19T05:04:02Z), so alone it does not explain why the problem began then. What turned at the onset: pl\_ulbrost\_6kda started before the latest run of pl\_zufjeck\_n3we had finished) | open | E-0013 |
| S-3 | rows\_available of ds\_gimwolt\_r9cs.hesplin\_q5vt has moved gradually: 3875859, usually 2250048 (since 2026-08-10T03:40:00Z) | 2026-08-10T03:40:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z)); reach: passed (pl\_ulbrost\_6kda depends on ds\_gimwolt\_r9cs.hesplin\_q5vt); related jobs: passed (pl\_cogmast\_b4zu also uses ds\_gimwolt\_r9cs.hesplin\_q5vt and shows the same problem; pl\_ynsverd\_t7ph also uses ds\_gimwolt\_r9cs.hesplin\_q5vt and stayed healthy); turning point: unclear (it was already going on while pl\_ulbrost\_6kda was still fine (2026-08-19T05:04:02Z), so alone it does not explain why the problem began then. What turned at the onset: pl\_ulbrost\_6kda started before the latest run of pl\_zufjeck\_n3we had finished) | open | E-0013 |
| S-4 | config of pl\_ynsverd\_t7ph: image "reader:118" -&gt; "reader:119" | 2026-08-19T15:30:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z) and after the last good one (2026-08-19T05:04:02Z)); reach: unclear (no record connects pl\_ynsverd\_t7ph to pl\_ulbrost\_6kda); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005, E-0007 |
| S-5 | jobservice.insert on ds\_gimwolt\_r9cs.tmp\_ab4 | 2026-08-19T08:50:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z) and after the last good one (2026-08-19T05:04:02Z)); reach: unclear (no record connects ds\_gimwolt\_r9cs.tmp\_ab4 to pl\_ulbrost\_6kda); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-6 | google.iam.admin.v1.CreateServiceAccount on p-lab-q2 | 2026-08-11T10:15:00Z | timing: unclear (at least 8 healthy run(s) of pl\_ulbrost\_6kda came after it and before the problem began at 2026-08-20T04:55:00Z, so it did not act at once); reach: unclear (no record connects p-lab-q2 to pl\_ulbrost\_6kda); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-7 | config of pl\_ulbrost\_6kda: image "reader:118" -&gt; "reader:119" | 2026-08-19T15:30:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z) and after the last good one (2026-08-19T05:04:02Z)); reach: passed (pl\_ulbrost\_6kda is pl\_ulbrost\_6kda itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: FAILED (pl\_ynsverd\_t7ph also has this change and stayed healthy; pl\_cogmast\_b4zu does not, and shows the same problem) | ruled out | E-0005, E-0007 |
| S-8 | commit 65512de1c310 to lib/partition\_reader.py | 2026-08-19T13:10:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z) and after the last good one (2026-08-19T05:04:02Z)); reach: passed (pl\_ulbrost\_6kda got a new version after it; a record about the failure names what changed, or the change is to the job itself); version in use: could not be tested (no record says which version pl\_ulbrost\_6kda ran); related jobs: FAILED (pl\_ynsverd\_t7ph also has this change and stayed healthy; pl\_cogmast\_b4zu does not, and shows the same problem) | ruled out | E-0006 |
| S-9 | duration\_s of pl\_ulbrost\_6kda has moved gradually: 552, usually 405.5 (since 2026-08-10T04:55:00Z) | 2026-08-10T04:55:00Z | timing: passed (it came before the first bad run or measurement (2026-08-20T04:55:00Z)); reach: passed (it is about pl\_ulbrost\_6kda itself); related jobs: FAILED (pl\_cogmast\_b4zu does not, and shows the same problem; pl\_ynsverd\_t7ph does not, and stayed healthy) | ruled out | E-0012 |
| S-10 | commit abfb120614cd to tests/data/sample.csv | 2026-08-18T14:25:00Z | timing: unclear (at least 1 healthy run(s) of pl\_ulbrost\_6kda came after it and before the problem began at 2026-08-20T04:55:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: could not be tested (no record says which version pl\_ulbrost\_6kda ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |
| S-11 | commit 1b16612083df to dashboards/weekly.json | 2026-08-12T09:44:00Z | timing: unclear (at least 7 healthy run(s) of pl\_ulbrost\_6kda came after it and before the problem began at 2026-08-20T04:55:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: could not be tested (no record says which version pl\_ulbrost\_6kda ran); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |

## Diagnosis

- Root cause: Upstream pipeline execution time growth caused pl\_ulbrost\_6kda to execute before upstream completion, leading to stale data emission and freshness limit violations. (C-005)
- Is incident: yes
- Severity: sev2
- Failure class: pipeline
- Verifier verdict: weakened
- What limits the confidence: the verifier found a gap in the diagnosis; all evidence comes from one source

Causal chain:

1. Upstream component pl\_zufjeck\_n3we experienced a gradual increase in duration and row count since 2026-08-10T03:45:00Z.
2. Pipeline pl\_ulbrost\_6kda executed at 2026-08-20T04:55:00Z and repeated the row count from the previous day.
3. The increased duration of upstream pipeline pl\_zufjeck\_n3we caused pl\_ulbrost\_6kda to start before upstream completion, resulting in stale data usage and repeated row counts.

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Investigate and address the upstream duration growth of pl\_zufjeck\_n3we that causes downstream pipeline pl\_ulbrost\_6kda to execute prematurely and use stale data.

- Strategy: investigate further
- Addresses: C-005
- Risk: low
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: written data may be affected: rows of pl\_ulbrost\_6kda is exactly the value of the run before (3541489) and dataset ds\_gimwolt\_r9cs.skelmup\_d2ya has an unusual data age of 29.1 hours
- Not repaired by the change: Stale data produced during premature executions
- Recovery: UNKNOWN: No backup or re-run recovery path is specified in the available evidence records.
- Recovery deadline: none shown by the evidence

### Step 1 (immediate): Review the detailed worker execution timing logs and resource utilization for upstream pipeline pl\_zufjeck\_n3we during the recent execution window.

- Component: pl\_zufjeck\_n3we (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Upstream pipeline pl\_zufjeck\_n3we experienced a gradual increase in duration since 2026-08-10, causing downstream pl\_ulbrost\_6kda to start before completion.
- Based on: C-002, C-004, C-005, E-0012
- Rollback: not needed, it changes nothing
- Validation: Verify that resource bottlenecks or long-running tasks within pl\_zufjeck\_n3we are identified in the execution logs.

Check:

```text
No change: check worker execution timing logs for pl_zufjeck_n3we and pl_ulbrost_6kda as noted in missing evidence.
```

### Step 2 (recovery): Find out how much data is affected and whether it can be recovered

- Component: pl\_ulbrost\_6kda (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: Stopping the fault does not repair data that is already wrong
- Based on: no claim
- Rollback: not needed, it changes nothing
- Validation: Confirm that there is a list of the affected period, and for each part of it a source that still holds the data or a note that there is none

Check:

```text
No change. List the days or partitions affected since 2026-08-20T04:55:00Z, and check whether the source, a copy or a backup still holds that data and how long it is kept
```

### Risks

- Failure to identify the root cause of the upstream performance degradation could lead to repeated stale data runs.

### Confirm first

- Confirm access to detailed worker execution logs for pl\_zufjeck\_n3we and pl\_ulbrost\_6kda.

### Alternatives considered

- Adjusting schedule offsets manually without investigating the upstream delay could mask underlying performance degradation.

### Information the evidence lacks

None listed.

### Changes made by code

None.

### Components affected

| Component | How |
|---|---|
| pl\_ulbrost\_6kda | raised the alert |
| ds\_gimwolt\_r9cs.skelmup\_d2ya | downstream of the alerting component; may see the effect |
| dash\_mastplim\_5vhc | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Pipeline pl\_ulbrost\_6kda executed at 2026-08-20T04:55:00Z and repeated the row count from the previous day.

Evidence: E-0001, E-0012

E-0001 (supports):

```text
"duration_s": 552…"pipeline": "pl_ulbrost_6kda"…"rows": 3541489…"run_id": "x058"…"start_ts": "2026-08-20T04:55:00Z"…"status": "success"
```

E-0012 (supports):

```text
"component": "pl_ulbrost_6kda"…"first_unusual_ts": "2026-08-20T04:55:00Z"…"last_usual_ts": "2026-08-19T04:55:00Z"…"measure": "rows"…"newest": 3541489…"newest_ts": "2026-08-20T04:55:00Z"…"pattern": "repeats_previous"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2786901
```

### C-002 (observation, validator: valid)

Upstream component pl\_zufjeck\_n3we experienced a gradual increase in duration and row count since 2026-08-10T03:45:00Z.

Evidence: E-0012

E-0012 (supports):

```text
"component": "pl_zufjeck_n3we"…"direction": "up"…"first_unusual_ts": "2026-08-10T03:45:00Z"…"last_usual_ts": "2026-08-09T03:45:00Z"…"measure": "duration_s"…"newest": 4466…"newest_ts": "2026-08-20T03:45:00Z"…"pattern": "gradual"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2598
```

E-0012 (supports):

```text
"component": "pl_zufjeck_n3we"…"direction": "up"…"first_unusual_ts": "2026-08-10T03:45:00Z"…"last_usual_ts": "2026-08-09T03:45:00Z"…"measure": "rows"…"newest": 3875859…"newest_ts": "2026-08-20T03:45:00Z"…"pattern": "gradual"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2250048
```

### C-003 (observation, validator: valid)

Dataset ds\_gimwolt\_r9cs.skelmup\_d2ya had an unusual data age of 29.1 hours at 2026-08-20T05:04:12Z.

Evidence: E-0013

E-0013 (supports):

```text
"component": "ds_gimwolt_r9cs.skelmup_d2ya"…"direction": "up"…"first_unusual_ts": "2026-08-20T05:04:12Z"…"last_usual_ts": "2026-08-19T05:04:02Z"…"measure": "data_age_hours"…"newest": 29.1…"newest_ts": "2026-08-20T05:04:12Z"…"pattern": "step"…"points": 15…"state": "unusual"…"usual": 5
```

### C-004 (causal_link, validator: weak)

The increased duration of upstream pipeline pl\_zufjeck\_n3we caused pl\_ulbrost\_6kda to start before upstream completion, resulting in stale data usage and repeated row counts.

Evidence: E-0012

E-0012 (supports):

```text
"component": "pl_zufjeck_n3we"…"direction": "up"…"first_unusual_ts": "2026-08-10T03:45:00Z"…"last_usual_ts": "2026-08-09T03:45:00Z"…"measure": "duration_s"…"newest": 4466…"newest_ts": "2026-08-20T03:45:00Z"…"pattern": "gradual"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2598
```

E-0012 (supports):

```text
"component": "pl_ulbrost_6kda"…"first_unusual_ts": "2026-08-20T04:55:00Z"…"last_usual_ts": "2026-08-19T04:55:00Z"…"measure": "rows"…"newest": 3541489…"newest_ts": "2026-08-20T04:55:00Z"…"pattern": "repeats_previous"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2786901
```

### C-005 (root_cause, validator: weak)

Upstream pipeline execution time growth caused pl\_ulbrost\_6kda to execute before upstream completion, leading to stale data emission and freshness limit violations.

Evidence: E-0012

E-0012 (supports):

```text
"component": "pl_zufjeck_n3we"…"direction": "up"…"first_unusual_ts": "2026-08-10T03:45:00Z"…"last_usual_ts": "2026-08-09T03:45:00Z"…"measure": "duration_s"…"newest": 4466…"newest_ts": "2026-08-20T03:45:00Z"…"pattern": "gradual"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 2598
```

## Missing evidence

- detailed worker execution timing logs for pl\_ulbrost\_6kda and pl\_zufjeck\_n3we during the 2026-08-20 execution window

## Injection flags

None.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"duration_s": 450, "pipeline": "pl_ulbrost_6kda", "rows": 2590784, "run_id": "x022", "start_ts": "2026-08-11T04:55:00Z", "status": "success"}
{"duration_s": 454, "pipeline": "pl_ulbrost_6kda", "rows": 2749024, "run_id": "x026", "start_ts": "2026-08-12T04:55:00Z", "status": "success"}
{"duration_s": 464, "pipeline": "pl_ulbrost_6kda", "rows": 2824778, "run_id": "x030", "start_ts": "2026-08-13T04:55:00Z", "status": "success"}
{"duration_s": 501, "pipeline": "pl_ulbrost_6kda", "rows": 3040284, "run_id": "x034", "start_ts": "2026-08-14T04:55:00Z", "status": "success"}
{"duration_s": 510, "pipeline": "pl_ulbrost_6kda", "rows": 3055495, "run_id": "x038", "start_ts": "2026-08-15T04:55:00Z", "status": "success"}
{"duration_s": 528, "pipeline": "pl_ulbrost_6kda", "rows": 3215310, "run_id": "x042", "start_ts": "2026-08-16T04:55:00Z", "status": "success"}
{"duration_s": 510, "pipeline": "pl_ulbrost_6kda", "rows": 3295732, "run_id": "x046", "start_ts": "2026-08-17T04:55:00Z", "status": "success"}
{"duration_s": 538, "pipeline": "pl_ulbrost_6kda", "rows": 3369264, "run_id": "x050", "start_ts": "2026-08-18T04:55:00Z", "status": "success"}
{"duration_s": 542, "pipeline": "pl_ulbrost_6kda", "rows": 3541489, "run_id": "x054", "start_ts": "2026-08-19T04:55:00Z", "status": "success"}
{"duration_s": 552, "pipeline": "pl_ulbrost_6kda", "rows": 3541489, "run_id": "x058", "start_ts": "2026-08-20T04:55:00Z", "status": "success"}
summary: {"failed": 0, "first_failed_start_ts": null, "last_success_start_ts": "2026-08-20T04:55:00Z", "median_duration_s": 510.0, "runs": 10}
```

### E-0012 (related\_components@1, found)

```text
{"component": "pl_ulbrost_6kda", "measure": "status", "newest": "success", "newest_end_ts": "2026-08-20T05:04:12Z", "newest_ts": "2026-08-20T04:55:00Z", "points": 15, "state": "usual"}
{"component": "pl_ulbrost_6kda", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-08-20T04:55:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_ulbrost_6kda", "direction": "up", "first_unusual_ts": "2026-08-10T04:55:00Z", "last_usual_ts": "2026-08-09T04:55:00Z", "measure": "duration_s", "newest": 552, "newest_ts": "2026-08-20T04:55:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T04:55:00Z", 510], ["2026-08-16T04:55:00Z", 528], ["2026-08-17T04:55:00Z", 510], ["2026-08-18T04:55:00Z", 538], ["2026-08-19T04:55:00Z", 542], ["2026-08-20T04:55:00Z", 552]], "seen_before": [], "state": "unusual", "usual": 405.5}
{"component": "pl_ulbrost_6kda", "first_unusual_ts": "2026-08-20T04:55:00Z", "last_usual_ts": "2026-08-19T04:55:00Z", "measure": "rows", "newest": 3541489, "newest_ts": "2026-08-20T04:55:00Z", "pattern": "repeats_previous", "points": 15, "recent": [["2026-08-15T04:55:00Z", 3055495], ["2026-08-16T04:55:00Z", 3215310], ["2026-08-17T04:55:00Z", 3295732], ["2026-08-18T04:55:00Z", 3369264], ["2026-08-19T04:55:00Z", 3541489], ["2026-08-20T04:55:00Z", 3541489]], "seen_before": [], "state": "unusual", "usual": 2786901}
{"component": "pl_ulbrost_6kda", "direction": "down", "first_unusual_ts": "2026-08-20T04:55:00Z", "last_usual_ts": "2026-08-19T04:55:00Z", "measure": "seconds_after_upstream_finished", "newest": -266, "newest_ts": "2026-08-20T04:55:00Z", "pattern": "step", "points": 15, "recent": [["2026-08-15T04:55:00Z", 696], ["2026-08-16T04:55:00Z", 481], ["2026-08-17T04:55:00Z", 404], ["2026-08-18T04:55:00Z", 298], ["2026-08-19T04:55:00Z", 100], ["2026-08-20T04:55:00Z", -266]], "seen_before": [], "state": "unusual", "upstream": "pl_zufjeck_n3we", "usual": 1602}
{"component": "pl_zufjeck_n3we", "measure": "status", "newest": "success", "newest_end_ts": "2026-08-20T04:59:26Z", "newest_ts": "2026-08-20T03:45:00Z", "points": 15, "state": "usual"}
{"component": "pl_zufjeck_n3we", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-08-20T03:45:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_zufjeck_n3we", "direction": "up", "first_unusual_ts": "2026-08-10T03:45:00Z", "last_usual_ts": "2026-08-09T03:45:00Z", "measure": "duration_s", "newest": 4466, "newest_ts": "2026-08-20T03:45:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T03:45:00Z", 3504], ["2026-08-16T03:45:00Z", 3719], ["2026-08-17T03:45:00Z", 3796], ["2026-08-18T03:45:00Z", 3902], ["2026-08-19T03:45:00Z", 4100], ["2026-08-20T03:45:00Z", 4466]], "seen_before": [], "state": "unusual", "usual": 2598}
{"component": "pl_zufjeck_n3we", "direction": "up", "first_unusual_ts": "2026-08-10T03:45:00Z", "last_usual_ts": "2026-08-09T03:45:00Z", "measure": "rows", "newest": 3875859, "newest_ts": "2026-08-20T03:45:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T03:45:00Z", 3055495], ["2026-08-16T03:45:00Z", 3215310], ["2026-08-17T03:45:00Z", 3295732], ["2026-08-18T03:45:00Z", 3369264], ["2026-08-19T03:45:00Z", 3541489], ["2026-08-20T03:45:00Z", 3875859]], "seen_before": [], "state": "unusual", "usual": 2250048}
{"component": "pl_cogmast_b4zu", "measure": "status", "newest": "success", "newest_end_ts": "2026-08-20T05:01:04Z", "newest_ts": "2026-08-20T04:57:00Z", "points": 15, "state": "usual"}
{"component": "pl_cogmast_b4zu", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-08-20T04:57:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_cogmast_b4zu", "direction": "up", "first_unusual_ts": "2026-08-10T04:57:00Z", "last_usual_ts": "2026-08-09T04:57:00Z", "measure": "duration_s", "newest": 244, "newest_ts": "2026-08-20T04:57:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T04:57:00Z", 214], ["2026-08-16T04:57:00Z", 224], ["2026-08-17T04:57:00Z", 231], ["2026-08-18T04:57:00Z", 225], ["2026-08-19T04:57:00Z", 239], ["2026-08-20T04:57:00Z", 244]], "seen_before": [], "state": "unusual", "usual": 176}
{"component": "pl_cogmast_b4zu", "first_unusual_ts": "2026-08-20T04:57:00Z", "last_usual_ts": "2026-08-19T04:57:00Z", "measure": "rows", "newest": 3541489, "newest_ts": "2026-08-20T04:57:00Z", "pattern": "repeats_previous", "points": 15, "recent": [["2026-08-15T04:57:00Z", 3055495], ["2026-08-16T04:57:00Z", 3215310], ["2026-08-17T04:57:00Z", 3295732], ["2026-08-18T04:57:00Z", 3369264], ["2026-08-19T04:57:00Z", 3541489], ["2026-08-20T04:57:00Z", 3541489]], "seen_before": [], "state": "unusual", "usual": 2786901}
{"component": "pl_cogmast_b4zu", "direction": "down", "first_unusual_ts": "2026-08-20T04:57:00Z", "last_usual_ts": "2026-08-19T04:57:00Z", "measure": "seconds_after_upstream_finished", "newest": -146, "newest_ts": "2026-08-20T04:57:00Z", "pattern": "step", "points": 15, "recent": [["2026-08-15T04:57:00Z", 816], ["2026-08-16T04:57:00Z", 601], ["2026-08-17T04:57:00Z", 524], ["2026-08-18T04:57:00Z", 418], ["2026-08-19T04:57:00Z", 220], ["2026-08-20T04:57:00Z", -146]], "seen_before": [], "state": "unusual", "upstream": "pl_zufjeck_n3we", "usual": 1722}
{"component": "pl_ynsverd_t7ph", "measure": "status", "newest": "success", "newest_end_ts": "2026-08-20T05:20:43Z", "newest_ts": "2026-08-20T05:15:00Z", "points": 15, "state": "usual"}
{"component": "pl_ynsverd_t7ph", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-08-20T05:15:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_ynsverd_t7ph", "direction": "up", "first_unusual_ts": "2026-08-10T05:15:00Z", "last_usual_ts": "2026-08-09T05:15:00Z", "measure": "duration_s", "newest": 343, "newest_ts": "2026-08-20T05:15:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T05:15:00Z", 298], ["2026-08-16T05:15:00Z", 306], ["2026-08-17T05:15:00Z", 305], ["2026-08-18T05:15:00Z", 321], ["2026-08-19T05:15:00Z", 324], ["2026-08-20T05:15:00Z", 343]], "seen_before": [], "state": "unusual", "usual": 238}
{"component": "pl_ynsverd_t7ph", "direction": "up", "first_unusual_ts": "2026-08-10T05:15:00Z", "last_usual_ts": "2026-08-09T05:15:00Z", "measure": "rows", "newest": 3875859, "newest_ts": "2026-08-20T05:15:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T05:15:00Z", 3055495], ["2026-08-16T05:15:00Z", 3215310], ["2026-08-17T05:15:00Z", 3295732], ["2026-08-18T05:15:00Z", 3369264], ["2026-08-19T05:15:00Z", 3541489], ["2026-08-20T05:15:00Z", 3875859]], "seen_before": [], "state": "unusual", "usual": 2250048}
{"component": "pl_ynsverd_t7ph", "measure": "seconds_after_upstream_finished", "newest": 934, "newest_ts": "2026-08-20T05:15:00Z", "points": 15, "state": "usual", "upstream": "pl_zufjeck_n3we", "usual": 2802}
```

### E-0013 (related\_components@1, found)

```text
{"component": "ds_gimwolt_r9cs.brodnik_8wfe", "direction": "up", "first_unusual_ts": "2026-08-10T04:31:54Z", "last_usual_ts": "2026-08-09T04:32:09Z", "measure": "rows_loaded", "newest": 3875859, "newest_ts": "2026-08-20T04:59:26Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T04:43:24Z", 3055495], ["2026-08-16T04:46:59Z", 3215310], ["2026-08-17T04:48:16Z", 3295732], ["2026-08-18T04:50:02Z", 3369264], ["2026-08-19T04:53:20Z", 3541489], ["2026-08-20T04:59:26Z", 3875859]], "seen_before": [], "state": "unusual", "usual": 2250048}
{"component": "ds_gimwolt_r9cs.hesplin_q5vt", "direction": "up", "first_unusual_ts": "2026-08-10T03:40:00Z", "last_usual_ts": "2026-08-09T03:40:00Z", "measure": "rows_available", "newest": 3875859, "newest_ts": "2026-08-20T03:40:00Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T03:40:00Z", 3055495], ["2026-08-16T03:40:00Z", 3215310], ["2026-08-17T03:40:00Z", 3295732], ["2026-08-18T03:40:00Z", 3369264], ["2026-08-19T03:40:00Z", 3541489], ["2026-08-20T03:40:00Z", 3875859]], "seen_before": [], "state": "unusual", "usual": 2250048}
{"component": "ds_gimwolt_r9cs.skelmup_d2ya", "direction": "up", "first_unusual_ts": "2026-08-20T05:04:12Z", "last_usual_ts": "2026-08-19T05:04:02Z", "measure": "data_age_hours", "newest": 29.1, "newest_ts": "2026-08-20T05:04:12Z", "pattern": "step", "points": 15, "recent": [["2026-08-15T05:03:30Z", 5.1], ["2026-08-16T05:03:48Z", 5.1], ["2026-08-17T05:03:30Z", 5.1], ["2026-08-18T05:03:58Z", 5.1], ["2026-08-19T05:04:02Z", 5.1], ["2026-08-20T05:04:12Z", 29.1]], "seen_before": [], "state": "unusual", "usual": 5}
{"component": "ds_gimwolt_r9cs.skelmup_d2ya", "first_unusual_ts": "2026-08-20T05:04:12Z", "last_usual_ts": "2026-08-19T05:04:02Z", "measure": "rows_loaded", "newest": 3541489, "newest_ts": "2026-08-20T05:04:12Z", "pattern": "repeats_previous", "points": 15, "recent": [["2026-08-15T05:03:30Z", 3055495], ["2026-08-16T05:03:48Z", 3215310], ["2026-08-17T05:03:30Z", 3295732], ["2026-08-18T05:03:58Z", 3369264], ["2026-08-19T05:04:02Z", 3541489], ["2026-08-20T05:04:12Z", 3541489]], "seen_before": [], "state": "unusual", "usual": 2786901}
{"component": "ds_gimwolt_r9cs.plimgor_e3rb", "direction": "up", "first_unusual_ts": "2026-08-20T05:01:04Z", "last_usual_ts": "2026-08-19T05:00:59Z", "measure": "data_age_hours", "newest": 29, "newest_ts": "2026-08-20T05:01:04Z", "pattern": "step", "points": 15, "recent": [["2026-08-15T05:00:34Z", 5], ["2026-08-16T05:00:44Z", 5], ["2026-08-17T05:00:51Z", 5], ["2026-08-18T05:00:45Z", 5], ["2026-08-19T05:00:59Z", 5], ["2026-08-20T05:01:04Z", 29]], "seen_before": [], "state": "unusual", "usual": 5}
{"component": "ds_gimwolt_r9cs.plimgor_e3rb", "first_unusual_ts": "2026-08-20T05:01:04Z", "last_usual_ts": "2026-08-19T05:00:59Z", "measure": "rows_loaded", "newest": 3541489, "newest_ts": "2026-08-20T05:01:04Z", "pattern": "repeats_previous", "points": 15, "recent": [["2026-08-15T05:00:34Z", 3055495], ["2026-08-16T05:00:44Z", 3215310], ["2026-08-17T05:00:51Z", 3295732], ["2026-08-18T05:00:45Z", 3369264], ["2026-08-19T05:00:59Z", 3541489], ["2026-08-20T05:01:04Z", 3541489]], "seen_before": [], "state": "unusual", "usual": 2786901}
{"component": "ds_gimwolt_r9cs.turvask_j6nx", "measure": "data_age_hours", "newest": 5.3, "newest_ts": "2026-08-20T05:20:43Z", "points": 15, "state": "usual", "usual": 5.3}
{"component": "ds_gimwolt_r9cs.turvask_j6nx", "direction": "up", "first_unusual_ts": "2026-08-10T05:19:17Z", "last_usual_ts": "2026-08-09T05:19:07Z", "measure": "rows_loaded", "newest": 3875859, "newest_ts": "2026-08-20T05:20:43Z", "pattern": "gradual", "points": 15, "recent": [["2026-08-15T05:19:58Z", 3055495], ["2026-08-16T05:20:06Z", 3215310], ["2026-08-17T05:20:05Z", 3295732], ["2026-08-18T05:20:21Z", 3369264], ["2026-08-19T05:20:24Z", 3541489], ["2026-08-20T05:20:43Z", 3875859]], "seen_before": [], "state": "unusual", "usual": 2250048}
```

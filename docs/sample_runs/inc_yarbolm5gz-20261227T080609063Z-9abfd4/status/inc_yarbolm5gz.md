# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_yarbolm5gz, revision 1
- Package hash (sha256): `3dadc7d1818fc4d9eaf76de3a100fecd47268975795e57af571d2af625c0429d`

The package follows as it was written, before any decision.

---

# Approval package: inc\_yarbolm5gz

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_krovist\_a9mf
- Run: inc\_yarbolm5gz-20261227T080609063Z-9abfd4
- Revision: 1
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `3dadc7d1818fc4d9eaf76de3a100fecd47268975795e57af571d2af625c0429d`

## Incident summary

Alert on pl\_krovist\_a9mf (source: run\_time, onset: 2026-09-10T03:10:00Z). Triage verdict: incident; severity: sev3. Asserted root cause: Commit c0c28f0f6fcb modified batch size option handling in lib/tegmoss\_7yqn.py, causing excessive write requests and severe pipeline execution slowdown Confidence 0.95 (high), not calibrated.

Source of the sections up to the diagnosis: recorded during the run.

## Initial signal

- alert\_text: pl\_krovist\_a9mf took 6.2 times as long as usual and delivered ds\_blonsut\_2kzr.prenkod\_h8bu after its deadline
- entity: pl\_krovist\_a9mf
- onset: 2026-09-10T03:10:00Z
- severity: MEDIUM
- source: run\_time

## Affected components and dependencies

- Alerting component: pl\_krovist\_a9mf
- Upstream: ds\_blonsut\_2kzr.jastim\_w5xc (depth 1, reads), pool\_gorwick\_3ndh (depth 1, runs)
- Downstream: ds\_blonsut\_2kzr.prenkod\_h8bu (depth 1, writes), dash\_velkrin\_9ptd (depth 2, feeds)

These are lineage dependencies; the impact on each was not assessed.

## Timeline

Timestamped records from all evidence collected by the run. Order in time does not show cause.

| Time | Evidence | Record |
|---|---|---|
| 2026-08-21T09:20:00Z | E-0006 | {"author": "Sam «EMAIL\_550f05»", "files": \[{"path": "lib/tegmoss\_7yqn.py", "status": "modified"}\], "message": "Read sink options once per run", "sha": "9d6a1701ff41", "ts": "2026-08-21T09:20:00Z"} |
| 2026-08-24T10:00:00Z | E-0012 | {"data": {"image": "loader:204", "max\_parallel": 12, "schedule": "20 1 \* \* \*", "sink": {"batch\_size": 5000}, "source\_revision": "9d6a1701ff41"}, "kind": "config", "name": "pl\_dwenhal\_4sct", "ts": "202… |
| 2026-09-01T02:00:00Z | E-0001 | {"duration\_s": 613, "pipeline": "pl\_krovist\_a9mf", "rows": 1190962, "run\_id": "x017", "start\_ts": "2026-09-01T02:00:00Z", "status": "success"} |
| 2026-09-02T02:00:00Z | E-0001 | {"duration\_s": 634, "pipeline": "pl\_krovist\_a9mf", "rows": 1228149, "run\_id": "x020", "start\_ts": "2026-09-02T02:00:00Z", "status": "success"} |
| 2026-09-02T15:05:00Z | E-0006 | {"author": "Sam «EMAIL\_550f05»", "files": \[{"path": "docs/glossary.md", "status": "modified"}\], "message": "Add a glossary", "sha": "833b1e306dea", "ts": "2026-09-02T15:05:00Z"} |
| 2026-09-03T02:00:00Z | E-0001 | {"duration\_s": 628, "pipeline": "pl\_krovist\_a9mf", "rows": 1211967, "run\_id": "x023", "start\_ts": "2026-09-03T02:00:00Z", "status": "success"} |
| 2026-09-03T12:41:00Z | E-0005 | {"delta": \[{"action": "REMOVE", "member": "user:«EMAIL\_f2cc28»", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_550f05»", "resource": "datasets/ds\_hullmar\_7… |
| 2026-09-04T02:00:00Z | E-0001 | {"duration\_s": 615, "pipeline": "pl\_krovist\_a9mf", "rows": 1194219, "run\_id": "x026", "start\_ts": "2026-09-04T02:00:00Z", "status": "success"} |
| 2026-09-05T02:00:00Z | E-0001 | {"duration\_s": 663, "pipeline": "pl\_krovist\_a9mf", "rows": 1211032, "run\_id": "x029", "start\_ts": "2026-09-05T02:00:00Z", "status": "success"} |
| 2026-09-06T02:00:00Z | E-0001 | {"duration\_s": 646, "pipeline": "pl\_krovist\_a9mf", "rows": 1176047, "run\_id": "x032", "start\_ts": "2026-09-06T02:00:00Z", "status": "success"} |
| 2026-09-07T02:00:00Z | E-0001 | {"duration\_s": 624, "pipeline": "pl\_krovist\_a9mf", "rows": 1195000, "run\_id": "x035", "start\_ts": "2026-09-07T02:00:00Z", "status": "success"} |
| 2026-09-08T02:00:00Z | E-0001 | {"duration\_s": 638, "pipeline": "pl\_krovist\_a9mf", "rows": 1186970, "run\_id": "x038", "start\_ts": "2026-09-08T02:00:00Z", "status": "success"} |
| 2026-09-09T01:22:26Z | E-0015 | {"baseline\_count": 2, "count": 2, "example": "progress report not delivered (attempt 1 of 3), sent again after 3 s", "first\_seen": "2026-09-09T01:22:26Z", "last\_seen": "2026-09-09T02:23:13Z", "new\_vs\_… |
| 2026-09-09T02:00:00Z | E-0001 | {"duration\_s": 632, "pipeline": "pl\_krovist\_a9mf", "rows": 1174690, "run\_id": "x041", "start\_ts": "2026-09-09T02:00:00Z", "status": "success"} |
| 2026-09-09T10:08:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_f2cc28»", "resource": "ds\_blonsut\_2kzr.tmp\_look", "ts": "2026-09-09T10:08:00Z"} |
| 2026-09-09T11:32:00Z | E-0006 | {"author": "Anouk «EMAIL\_f2cc28»", "files": \[{"path": "lib/tegmoss\_7yqn.py", "status": "modified"}\], "message": "Tidy up option handling", "patch": "- size = opts.get(\\"batch\_size\\", DEFAULT\_SI… |
| 2026-09-09T16:12:00Z | E-0006 | {"author": "Sam «EMAIL\_550f05»", "files": \[{"path": "dashboards/loads.json", "status": "modified"}\], "message": "Rename a chart axis", "patch": "- y: Rows\\n+ y: Rows per day", "sha": "55c1be447d8b",… |
| 2026-09-09T17:40:00Z | E-0005 | {"delta": \[\], "method": "compute.pools.update", "principal": "user:«EMAIL\_550f05»", "resource": "pool\_gorwick\_3ndh", "ts": "2026-09-09T17:40:00Z"} |
| 2026-09-09T17:40:00Z | E-0007 | {"diff": \[{"after": 8, "before": 16, "change": "changed", "path": "max\_workers"}\], "kind": "config", "name": "pool\_gorwick\_3ndh", "previous\_ts": "2026-08-20T10:00:00Z", "ts": "2026-09-09T17:40:00Z"} |
| 2026-09-09T17:40:00Z | E-0012 | {"data": {"machine": "std-4", "max\_workers": 8, "min\_workers": 2}, "kind": "config", "name": "pool\_gorwick\_3ndh", "ts": "2026-09-09T17:40:00Z"} |
| 2026-09-09T21:15:00Z | E-0005 | {"delta": \[\], "method": "jobs.update", "principal": "user:deploy-bot", "resource": "pl\_krovist\_a9mf", "ts": "2026-09-09T21:15:00Z"} |
| 2026-09-09T21:15:00Z | E-0005 | {"delta": \[\], "method": "jobs.update", "principal": "user:deploy-bot", "resource": "pl\_smulpek\_y7ge", "ts": "2026-09-09T21:15:00Z"} |
| 2026-09-09T21:15:00Z | E-0007 | {"diff": \[{"after": "loader:205", "before": "loader:204", "change": "changed", "path": "image"}, {"after": "c0c28f0f6fcb", "before": "9d6a1701ff41", "change": "changed", "path": "source\_revision"}\], "… |
| 2026-09-09T21:15:00Z | E-0007 | {"diff": \[{"after": "loader:205", "before": "loader:204", "change": "changed", "path": "image"}, {"after": "c0c28f0f6fcb", "before": "9d6a1701ff41", "change": "changed", "path": "source\_revision"}\], "… |
| 2026-09-09T21:15:00Z | E-0012 | {"data": {"image": "loader:205", "max\_parallel": 12, "schedule": "0 2 \* \* \*", "sink": {"batch\_size": 5000}, "source\_revision": "c0c28f0f6fcb"}, "kind": "config", "name": "pl\_krovist\_a9mf", "ts": "2026… |
| 2026-09-09T21:15:00Z | E-0012 | {"data": {"image": "loader:205", "max\_parallel": 12, "schedule": "20 2 \* \* \*", "sink": {"batch\_size": 5000}, "source\_revision": "c0c28f0f6fcb"}, "kind": "config", "name": "pl\_smulpek\_y7ge", "ts": "202… |
| 2026-09-10T01:20:31Z | E-0004 | {"baseline\_count": 0, "count": 6, "example": "8 of 8 workers of pool\_gorwick\_3ndh busy, task waited 3 s for a free one", "first\_seen": "2026-09-10T01:20:31Z", "last\_seen": "2026-09-10T02:02:05Z", "new… |
| 2026-09-10T02:00:00Z | E-0001 | {"duration\_s": 3973, "pipeline": "pl\_krovist\_a9mf", "rows": 1193086, "run\_id": "x044", "start\_ts": "2026-09-10T02:00:00Z", "status": "success"} |
| 2026-09-10T03:10:00Z | E-0000 | alert onset |

## Hypotheses evaluated

| ID | Failure class | Statement | Prior | Final | Updates (evidence) | Outcome |
|---|---|---|---|---|---|---|
| H-1 | framework\_app\_code\_defect | The code change in lib/tegmoss\_7yqn.py introduced an unintended batch size limitation that caused a burst in write requests and prolonged execution duration. | 0.45 | 0.77 | 1 (E-0006, E-0014) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | pipeline | An incompatibility in the pipeline runner image update (loader:204 to loader:205) caused processing overhead and job slowdown. | 0.15 | 0.14 | 0 (none) | ranked 2 of 5 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The alert represents a benign, transient measurement anomaly or one-time background maintenance burst that left no lasting impact. | 0.20 | 0.05 | 1 (E-0001) | ranked 3 of 5 by final posterior; not formally confirmed or refuted |
| H-4 | unknown | An unclassified transient platform anomaly or resource contention temporarily delayed pipeline execution. | 0.10 | 0.03 | 1 (E-0013) | ranked 4 of 5 by final posterior; not formally confirmed or refuted |
| H-3 | data\_quality | An upstream data volume or layout anomaly in ds\_blonsut\_2kzr.jastim\_w5xc forced inefficient processing by the downstream pipeline. | 0.10 | 0.02 | 1 (E-0014) | ranked 5 of 5 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 9. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-27T08:06:09.096510+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-27T08:06:09.099816+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-27T08:06:09.106206+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-27T08:06:09.119233+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-27T08:06:09.121336+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-27T08:06:09.124383+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-27T08:06:09.126995+00:00 | baseline | schema\_diff | ran | E-0010 | {"entity": "pool\_gorwick\_3ndh"} |
| 2026-12-27T08:06:09.191092+00:00 | baseline | related\_components | ran | E-0011, E-0012, E-0013, E-0014 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-27T08:06:29.229939+00:00 | verifier | error\_cluster | ran | E-0015 | {"entity": "pl\_krovist\_a9mf", "window\_start": "2026-09-09T00:00:00Z"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-27T08:06:09.090626+00:00 | run\_start |  |
| 2026-12-27T08:06:09.197510+00:00 | suspect\_tests | 9 possible causes tested by code |
| 2026-12-27T08:06:12.596311+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-27T08:06:19.194047+00:00 | hypotheses | 5 hypotheses generated |
| 2026-12-27T08:06:22.248205+00:00 | step | step 1: stop; 4 posterior updates accepted, 1 rejected |
| 2026-12-27T08:06:26.058657+00:00 | diagnosis | round 1: 5 claims |
| 2026-12-27T08:06:26.063320+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-27T08:06:32.201761+00:00 | verifier | round 1: verdict upheld |
| 2026-12-27T08:06:32.209495+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-27T08:06:32.211516+00:00 | calibration | confidence 0.9546 (high) |
| 2026-12-27T08:06:38.089606+00:00 | remediation |  |
| 2026-12-27T08:06:38.091287+00:00 | run\_end | outcome PENDING\_APPROVAL |

## Tests of the suspected cause

Computed by code from the stored evidence, before and after the diagnosis. A test can rule a cause out; passing does not prove it.

- The named cause passed its tests (S-2): timing: it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z); reach: pl\_krovist\_a9mf got a new version after it; a record about the failure names what changed, or the change is to the job itself; version\_in\_use: pl\_krovist\_a9mf ran version c0c28f0f6fcb, which includes this commit; related\_jobs: pl\_smulpek\_y7ge also runs this version and shows the same problem; pl\_dwenhal\_4sct does not, and stayed healthy
- The problem began at 2026-09-10T02:00:00Z, 1.2 h before the alert; last normal at 2026-09-09T02:10:32Z
- Sign: duration\_s of pl\_krovist\_a9mf is unusual: 3973, usually 633
- Sign: write\_requests of ds\_blonsut\_2kzr.prenkod\_h8bu is unusual: 23862, usually 239.5
- Related jobs: pl\_dwenhal\_4sct: healthy; pl\_smulpek\_y7ge: affected

| ID | Possible cause | Time | Tests | Result | Evidence |
|---|---|---|---|---|---|
| S-1 | config of pl\_krovist\_a9mf: image "loader:204" -&gt; "loader:205"; source\_revision "9d6a1701ff41" -&gt; "c0c28f0f6fcb" | 2026-09-09T21:15:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: passed (pl\_krovist\_a9mf is pl\_krovist\_a9mf itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: passed (pl\_smulpek\_y7ge also has this change and shows the same problem; pl\_dwenhal\_4sct does not, and stayed healthy) | supported | E-0005, E-0007 |
| S-2 | commit c0c28f0f6fcb to lib/tegmoss\_7yqn.py | 2026-09-09T11:32:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: passed (pl\_krovist\_a9mf got a new version after it; a record about the failure names what changed, or the change is to the job itself); version in use: passed (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which includes this commit); related jobs: passed (pl\_smulpek\_y7ge also runs this version and shows the same problem; pl\_dwenhal\_4sct does not, and stayed healthy) | supported | E-0006 |
| S-3 | commit 9d6a1701ff41 to lib/tegmoss\_7yqn.py | 2026-08-21T09:20:00Z | timing: unclear (at least 9 healthy run(s) of pl\_krovist\_a9mf came after it and before the problem began at 2026-09-10T02:00:00Z, so it did not act at once); reach: passed (pl\_krovist\_a9mf got a new version after it; a record about the failure names what changed, or the change is to the job itself); version in use: passed (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which includes this commit); related jobs: passed (pl\_smulpek\_y7ge also runs this version and shows the same problem; pl\_dwenhal\_4sct also runs this version and stayed healthy) | open | E-0006 |
| S-4 | config of pl\_smulpek\_y7ge: image "loader:204" -&gt; "loader:205"; source\_revision "9d6a1701ff41" -&gt; "c0c28f0f6fcb" | 2026-09-09T21:15:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: unclear (no record connects pl\_smulpek\_y7ge to pl\_krovist\_a9mf); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005, E-0007 |
| S-5 | jobservice.insert on ds\_blonsut\_2kzr.tmp\_look | 2026-09-09T10:08:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: unclear (no record connects ds\_blonsut\_2kzr.tmp\_look to pl\_krovist\_a9mf); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-6 | SetIamPolicy on ds\_hullmar\_7d: \[{"action": "REMOVE", "member": "user:«EMAIL\_f2cc28»", "role": "roles/bigquery.dataViewer"}\] | 2026-09-03T12:41:00Z | timing: unclear (at least 6 healthy run(s) of pl\_krovist\_a9mf came after it and before the problem began at 2026-09-10T02:00:00Z, so it did not act at once); reach: unclear (no record connects ds\_hullmar\_7d to pl\_krovist\_a9mf); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-7 | config of pool\_gorwick\_3ndh: max\_workers 16 -&gt; 8 | 2026-09-09T17:40:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: passed (pool\_gorwick\_3ndh is pl\_krovist\_a9mf itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: FAILED (pl\_dwenhal\_4sct also uses pool\_gorwick\_3ndh and stayed healthy; pl\_smulpek\_y7ge does not, and shows the same problem) | ruled out | E-0005, E-0007 |
| S-8 | commit 55c1be447d8b to dashboards/loads.json | 2026-09-09T16:12:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: FAILED (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which is older than this commit: it was not in use); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |
| S-9 | commit 833b1e306dea to docs/glossary.md | 2026-09-02T15:05:00Z | timing: unclear (at least 7 healthy run(s) of pl\_krovist\_a9mf came after it and before the problem began at 2026-09-10T02:00:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: passed (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which includes this commit); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |

## Diagnosis

- Root cause: Commit c0c28f0f6fcb modified batch size option handling in lib/tegmoss\_7yqn.py, causing excessive write requests and severe pipeline execution slowdown (C-005)
- Is incident: yes
- Severity: sev3
- Failure class: framework\_app\_code\_defect
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. Commit c0c28f0f6fcb modified lib/tegmoss\_7yqn.py to clamp batch sizes via min(opts.get("batch\_size", DEFAULT\_SIZE), opts.get("max\_inflight", 50))
2. Write requests for ds\_blonsut\_2kzr.prenkod\_h8bu rose to 23862 on 2026-09-10T03:06:13Z compared to usual 239.5
3. The batch size capping change introduced in commit c0c28f0f6fcb caused rows to be processed in smaller chunks, leading to a massive increase in write requests and extended execution duration for pl\_krovist\_a9mf

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

Revert the commit that introduced batch size capping in lib/tegmoss\_7yqn.py to prevent excessive write requests and prolonged execution duration for pipeline pl\_krovist\_a9mf.

- Strategy: rollback
- Addresses: C-005
- Risk: medium
- Data loss possible: no
- Written by: a model, then checked by code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Revert the batch size capping change introduced in commit c0c28f0f6fcb

- Component: lib/tegmoss\_7yqn.py (file)
- Repository: not recorded in the evidence
- Changes something: yes
- Justification: Commit c0c28f0f6fcb modified batch size handling, causing a massive increase in write requests and pipeline slowdown.
- Based on: C-001, C-004, C-005, E-0006, E-0014
- Rollback: Re-apply commit c0c28f0f6fcb: size = min(opts.get("batch\_size", DEFAULT\_SIZE), opts.get("max\_inflight", 50))
- Validation: After the next scheduled run of pipeline pl\_krovist\_a9mf, check that the pipeline duration returns to its usual median of approximately 633 seconds.

Proposed change (not applied):

```text
-        size = min(opts.get("batch_size", DEFAULT_SIZE), opts.get("max_inflight", 50))
+        size = opts.get("batch_size", DEFAULT_SIZE)
```

### Risks

- Reverting the change might slightly alter batch behavior back to the previous default, though this is the intended state.

### Confirm first

- Confirm that pipeline pl\_krovist\_a9mf completed successfully despite the extended duration.

### Alternatives considered

- Keeping the batch size cap and adjusting max\_inflight: less preferred because the original implementation without the strict min() clamp is known to be stable.

### Information the evidence lacks

- the repository that holds lib/tegmoss\_7yqn.py is not recorded in the evidence

### Changes made by code

- risk raised from low to medium by code, from what the steps would do

### Components affected

| Component | How |
|---|---|
| lib/tegmoss\_7yqn.py | would be changed by step 1 |
| pl\_krovist\_a9mf | raised the alert |
| ds\_blonsut\_2kzr.prenkod\_h8bu | downstream of the alerting component; may see the effect |
| dash\_velkrin\_9ptd | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Commit c0c28f0f6fcb modified lib/tegmoss\_7yqn.py to clamp batch sizes via min(opts.get("batch\_size", DEFAULT\_SIZE), opts.get("max\_inflight", 50))

Evidence: E-0006

E-0006 (supports):

```text
"author": "Anouk «EMAIL_f2cc28»"…"files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}]…"message": "Tidy up option handling"…"patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):"…"sha": "c0c28f0f6fcb"…"ts": "2026-09-09T11:32:00Z"
```

### C-002 (observation, validator: valid)

Pipeline pl\_krovist\_a9mf took 3973 seconds to run on 2026-09-10T02:00:00Z compared to usual median duration of 633 seconds

Evidence: E-0001, E-0013

E-0001 (supports):

```text
"duration_s": 3973…"pipeline": "pl_krovist_a9mf"…"rows": 1193086…"run_id": "x044"…"start_ts": "2026-09-10T02:00:00Z"…"status": "success"
```

E-0001 (supports):

```text
summary: {"failed": 0, "first_failed_start_ts": null, "last_success_start_ts": "2026-09-10T02:00:00Z", "median_duration_s": 633.0, "runs": 10}
```

E-0013 (supports):

```text
"component": "pl_krovist_a9mf"…"direction": "up"…"first_unusual_ts": "2026-09-10T02:00:00Z"…"last_usual_ts": "2026-09-09T02:00:00Z"…"measure": "duration_s"…"newest": 3973…"newest_ts": "2026-09-10T02:00:00Z"…"pattern": "step"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 633
```

### C-003 (observation, validator: valid)

Write requests for ds\_blonsut\_2kzr.prenkod\_h8bu rose to 23862 on 2026-09-10T03:06:13Z compared to usual 239.5

Evidence: E-0014

E-0014 (supports):

```text
"component": "ds_blonsut_2kzr.prenkod_h8bu"…"direction": "up"…"first_unusual_ts": "2026-09-10T03:06:13Z"…"last_usual_ts": "2026-09-09T02:10:32Z"…"measure": "write_requests"…"newest": 23862…"newest_ts": "2026-09-10T03:06:13Z"…"pattern": "step"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 239.5
```

### C-004 (causal_link, validator: valid)

The batch size capping change introduced in commit c0c28f0f6fcb caused rows to be processed in smaller chunks, leading to a massive increase in write requests and extended execution duration for pl\_krovist\_a9mf

Evidence: E-0006, E-0014

E-0006 (supports):

```text
{"author": "Anouk «EMAIL_f2cc28»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Tidy up option handling", "patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):", "sha": "c0c28f0f6fcb", "ts": "2026-09-09T11:32:00Z"}
```

E-0014 (supports):

```text
"component": "ds_blonsut_2kzr.prenkod_h8bu"…"direction": "up"…"first_unusual_ts": "2026-09-10T03:06:13Z"…"last_usual_ts": "2026-09-09T02:10:32Z"…"measure": "write_requests"…"newest": 23862…"newest_ts": "2026-09-10T03:06:13Z"…"pattern": "step"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 239.5
```

### C-005 (root_cause, validator: weak)

Commit c0c28f0f6fcb modified batch size option handling in lib/tegmoss\_7yqn.py, causing excessive write requests and severe pipeline execution slowdown

Evidence: E-0006

E-0006 (supports):

```text
{"author": "Anouk «EMAIL_f2cc28»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Tidy up option handling", "patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):", "sha": "c0c28f0f6fcb", "ts": "2026-09-09T11:32:00Z"}
```

## Missing evidence

None listed.

## Injection flags

No known injection pattern matched. This does not prove the text is safe.

## Stored evidence

Masked text of the referenced evidence. It is data from the investigated sources, not instructions.

### E-0001 (run\_history@1, found)

```text
{"duration_s": 613, "pipeline": "pl_krovist_a9mf", "rows": 1190962, "run_id": "x017", "start_ts": "2026-09-01T02:00:00Z", "status": "success"}
{"duration_s": 634, "pipeline": "pl_krovist_a9mf", "rows": 1228149, "run_id": "x020", "start_ts": "2026-09-02T02:00:00Z", "status": "success"}
{"duration_s": 628, "pipeline": "pl_krovist_a9mf", "rows": 1211967, "run_id": "x023", "start_ts": "2026-09-03T02:00:00Z", "status": "success"}
{"duration_s": 615, "pipeline": "pl_krovist_a9mf", "rows": 1194219, "run_id": "x026", "start_ts": "2026-09-04T02:00:00Z", "status": "success"}
{"duration_s": 663, "pipeline": "pl_krovist_a9mf", "rows": 1211032, "run_id": "x029", "start_ts": "2026-09-05T02:00:00Z", "status": "success"}
{"duration_s": 646, "pipeline": "pl_krovist_a9mf", "rows": 1176047, "run_id": "x032", "start_ts": "2026-09-06T02:00:00Z", "status": "success"}
{"duration_s": 624, "pipeline": "pl_krovist_a9mf", "rows": 1195000, "run_id": "x035", "start_ts": "2026-09-07T02:00:00Z", "status": "success"}
{"duration_s": 638, "pipeline": "pl_krovist_a9mf", "rows": 1186970, "run_id": "x038", "start_ts": "2026-09-08T02:00:00Z", "status": "success"}
{"duration_s": 632, "pipeline": "pl_krovist_a9mf", "rows": 1174690, "run_id": "x041", "start_ts": "2026-09-09T02:00:00Z", "status": "success"}
{"duration_s": 3973, "pipeline": "pl_krovist_a9mf", "rows": 1193086, "run_id": "x044", "start_ts": "2026-09-10T02:00:00Z", "status": "success"}
summary: {"failed": 0, "first_failed_start_ts": null, "last_success_start_ts": "2026-09-10T02:00:00Z", "median_duration_s": 633.0, "runs": 10}
```

### E-0006 (change\_timeline@1, found)

```text
{"author": "Sam «EMAIL_550f05»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Read sink options once per run", "sha": "9d6a1701ff41", "ts": "2026-08-21T09:20:00Z"}
{"author": "Sam «EMAIL_550f05»", "files": [{"path": "docs/glossary.md", "status": "modified"}], "message": "Add a glossary", "sha": "833b1e306dea", "ts": "2026-09-02T15:05:00Z"}
{"author": "Anouk «EMAIL_f2cc28»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Tidy up option handling", "patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):", "sha": "c0c28f0f6fcb", "ts": "2026-09-09T11:32:00Z"}
{"author": "Sam «EMAIL_550f05»", "files": [{"path": "dashboards/loads.json", "status": "modified"}], "message": "Rename a chart axis", "patch": "-  y: Rows\n+  y: Rows per day", "sha": "55c1be447d8b", "ts": "2026-09-09T16:12:00Z"}
```

### E-0013 (related\_components@1, found)

```text
{"component": "pl_krovist_a9mf", "measure": "status", "newest": "success", "newest_end_ts": "2026-09-10T03:06:13Z", "newest_ts": "2026-09-10T02:00:00Z", "points": 15, "state": "usual"}
{"component": "pl_krovist_a9mf", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-09-10T02:00:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_krovist_a9mf", "direction": "up", "first_unusual_ts": "2026-09-10T02:00:00Z", "last_usual_ts": "2026-09-09T02:00:00Z", "measure": "duration_s", "newest": 3973, "newest_ts": "2026-09-10T02:00:00Z", "pattern": "step", "points": 15, "recent": [["2026-09-05T02:00:00Z", 663], ["2026-09-06T02:00:00Z", 646], ["2026-09-07T02:00:00Z", 624], ["2026-09-08T02:00:00Z", 638], ["2026-09-09T02:00:00Z", 632], ["2026-09-10T02:00:00Z", 3973]], "seen_before": [], "state": "unusual", "usual": 633}
{"component": "pl_krovist_a9mf", "measure": "rows", "newest": 1193086, "newest_ts": "2026-09-10T02:00:00Z", "points": 15, "state": "usual", "usual": 1197417.5}
{"component": "pl_dwenhal_4sct", "measure": "status", "newest": "success", "newest_end_ts": "2026-09-10T01:29:08Z", "newest_ts": "2026-09-10T01:20:00Z", "points": 15, "state": "usual"}
{"component": "pl_dwenhal_4sct", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-09-10T01:20:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_dwenhal_4sct", "measure": "duration_s", "newest": 548, "newest_ts": "2026-09-10T01:20:00Z", "points": 15, "state": "usual", "usual": 533}
{"component": "pl_dwenhal_4sct", "measure": "rows", "newest": 1062845, "newest_ts": "2026-09-10T01:20:00Z", "points": 15, "state": "usual", "usual": 1051436}
{"component": "pl_smulpek_y7ge", "measure": "status", "newest": "success", "newest_end_ts": "2026-09-10T02:46:33Z", "newest_ts": "2026-09-10T02:20:00Z", "points": 15, "state": "usual"}
{"component": "pl_smulpek_y7ge", "measure": "hours_since_the_run_before", "newest": 24, "newest_ts": "2026-09-10T02:20:00Z", "points": 14, "state": "usual", "usual": 24}
{"component": "pl_smulpek_y7ge", "direction": "up", "first_unusual_ts": "2026-09-10T02:20:00Z", "last_usual_ts": "2026-09-09T02:20:00Z", "measure": "duration_s", "newest": 1593, "newest_ts": "2026-09-10T02:20:00Z", "pattern": "step", "points": 15, "recent": [["2026-09-05T02:20:00Z", 298], ["2026-09-06T02:20:00Z", 318], ["2026-09-07T02:20:00Z", 317], ["2026-09-08T02:20:00Z", 302], ["2026-09-09T02:20:00Z", 319], ["2026-09-10T02:20:00Z", 1593]], "seen_before": [], "state": "unusual", "usual": 314}
{"component": "pl_smulpek_y7ge", "measure": "rows", "newest": 471631, "newest_ts": "2026-09-10T02:20:00Z", "points": 15, "state": "usual", "usual": 481180}
```

### E-0014 (related\_components@1, found)

```text
{"component": "ds_blonsut_2kzr.jastim_w5xc", "measure": "rows_available", "newest": 1193086, "newest_ts": "2026-09-10T02:00:00Z", "points": 15, "state": "usual", "usual": 1197417.5}
{"component": "ds_blonsut_2kzr.prenkod_h8bu", "measure": "rows_loaded", "newest": 1193086, "newest_ts": "2026-09-10T03:06:13Z", "points": 15, "state": "usual", "usual": 1197417.5}
{"component": "ds_blonsut_2kzr.prenkod_h8bu", "measure": "write_latency_ms_avg", "newest": 140.9, "newest_ts": "2026-09-10T03:06:13Z", "points": 15, "state": "usual", "usual": 135.6}
{"component": "ds_blonsut_2kzr.prenkod_h8bu", "direction": "up", "first_unusual_ts": "2026-09-10T03:06:13Z", "last_usual_ts": "2026-09-09T02:10:32Z", "measure": "write_requests", "newest": 23862, "newest_ts": "2026-09-10T03:06:13Z", "pattern": "step", "points": 15, "recent": [["2026-09-05T02:11:03Z", 243], ["2026-09-06T02:10:46Z", 236], ["2026-09-07T02:10:24Z", 239], ["2026-09-08T02:10:38Z", 238], ["2026-09-09T02:10:32Z", 235], ["2026-09-10T03:06:13Z", 23862]], "seen_before": [], "state": "unusual", "usual": 239.5}
{"component": "ds_blonsut_2kzr.crilvop_9mas", "measure": "rows_loaded", "newest": 1062845, "newest_ts": "2026-09-10T01:29:08Z", "points": 15, "state": "usual", "usual": 1051436}
{"component": "ds_blonsut_2kzr.crilvop_9mas", "measure": "write_latency_ms_avg", "newest": 136.5, "newest_ts": "2026-09-10T01:29:08Z", "points": 15, "state": "usual", "usual": 134.15}
{"component": "ds_blonsut_2kzr.crilvop_9mas", "measure": "write_requests", "newest": 213, "newest_ts": "2026-09-10T01:29:08Z", "points": 15, "state": "usual", "usual": 211}
{"component": "ds_blonsut_2kzr.wustarn_f3jk", "measure": "rows_loaded", "newest": 471631, "newest_ts": "2026-09-10T02:46:33Z", "points": 15, "state": "usual", "usual": 481180}
{"component": "ds_blonsut_2kzr.wustarn_f3jk", "measure": "write_latency_ms_avg", "newest": 136.9, "newest_ts": "2026-09-10T02:46:33Z", "points": 15, "state": "usual", "usual": 137.65}
{"component": "ds_blonsut_2kzr.wustarn_f3jk", "direction": "up", "first_unusual_ts": "2026-09-10T02:46:33Z", "last_usual_ts": "2026-09-09T02:25:19Z", "measure": "write_requests", "newest": 9433, "newest_ts": "2026-09-10T02:46:33Z", "pattern": "step", "points": 15, "recent": [["2026-09-05T02:24:58Z", 95], ["2026-09-06T02:25:18Z", 98], ["2026-09-07T02:25:17Z", 95], ["2026-09-08T02:25:02Z", 97], ["2026-09-09T02:25:19Z", 97], ["2026-09-10T02:46:33Z", 9433]], "seen_before": [], "state": "unusual", "usual": 97}
```

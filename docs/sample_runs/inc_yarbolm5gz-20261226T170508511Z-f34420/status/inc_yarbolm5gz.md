# Approval status: pending, no decision yet

> Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied nothing.

- Package: inc\_yarbolm5gz, revision 1
- Package hash (sha256): `d693795d5ce545ab0566881f21f97e7e18efa2a07edb756d16a3e8ce1254ea60`

The package follows as it was written, before any decision.

---

# Approval package: inc\_yarbolm5gz

**Status: pending approval**

> The remediation is a recommendation in text. Veritas applied nothing and has no means to apply it.
> A human decides. A decision is recorded separately and never changes this file.

- Entity: pl\_krovist\_a9mf
- Run: inc\_yarbolm5gz-20261226T170508511Z-f34420
- Revision: 1
- Confidence: 0.95 (high), computed by code, not calibrated
- Content hash (sha256): `d693795d5ce545ab0566881f21f97e7e18efa2a07edb756d16a3e8ce1254ea60`

## Incident summary

Alert on pl\_krovist\_a9mf (source: run\_time, onset: 2026-09-10T03:10:00Z). Triage verdict: incident; severity: sev3. Asserted root cause: An application code defect in commit c0c28f0f6fcb incorrectly restricted batching via max\_inflight parameters, causing thousands of write requests and significantly inflating execution duration for pl\_krovist\_a9mf. Confidence 0.95 (high), not calibrated.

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
| 2026-08-21T09:20:00Z | E-0006 | {"author": "Sam «EMAIL\_d02b8d»", "files": \[{"path": "lib/tegmoss\_7yqn.py", "status": "modified"}\], "message": "Read sink options once per run", "sha": "9d6a1701ff41", "ts": "2026-08-21T09:20:00Z"} |
| 2026-08-24T10:00:00Z | E-0012 | {"data": {"image": "loader:204", "max\_parallel": 12, "schedule": "20 1 \* \* \*", "sink": {"batch\_size": 5000}, "source\_revision": "9d6a1701ff41"}, "kind": "config", "name": "pl\_dwenhal\_4sct", "ts": "202… |
| 2026-09-01T02:00:00Z | E-0001 | {"duration\_s": 613, "pipeline": "pl\_krovist\_a9mf", "rows": 1190962, "run\_id": "x017", "start\_ts": "2026-09-01T02:00:00Z", "status": "success"} |
| 2026-09-02T02:00:00Z | E-0001 | {"duration\_s": 634, "pipeline": "pl\_krovist\_a9mf", "rows": 1228149, "run\_id": "x020", "start\_ts": "2026-09-02T02:00:00Z", "status": "success"} |
| 2026-09-02T15:05:00Z | E-0006 | {"author": "Sam «EMAIL\_d02b8d»", "files": \[{"path": "docs/glossary.md", "status": "modified"}\], "message": "Add a glossary", "sha": "833b1e306dea", "ts": "2026-09-02T15:05:00Z"} |
| 2026-09-03T02:00:00Z | E-0001 | {"duration\_s": 628, "pipeline": "pl\_krovist\_a9mf", "rows": 1211967, "run\_id": "x023", "start\_ts": "2026-09-03T02:00:00Z", "status": "success"} |
| 2026-09-03T12:41:00Z | E-0005 | {"delta": \[{"action": "REMOVE", "member": "user:«EMAIL\_da0755»", "role": "roles/bigquery.dataViewer"}\], "method": "SetIamPolicy", "principal": "user:«EMAIL\_d02b8d»", "resource": "datasets/ds\_hullmar\_7… |
| 2026-09-04T02:00:00Z | E-0001 | {"duration\_s": 615, "pipeline": "pl\_krovist\_a9mf", "rows": 1194219, "run\_id": "x026", "start\_ts": "2026-09-04T02:00:00Z", "status": "success"} |
| 2026-09-05T02:00:00Z | E-0001 | {"duration\_s": 663, "pipeline": "pl\_krovist\_a9mf", "rows": 1211032, "run\_id": "x029", "start\_ts": "2026-09-05T02:00:00Z", "status": "success"} |
| 2026-09-06T02:00:00Z | E-0001 | {"duration\_s": 646, "pipeline": "pl\_krovist\_a9mf", "rows": 1176047, "run\_id": "x032", "start\_ts": "2026-09-06T02:00:00Z", "status": "success"} |
| 2026-09-07T02:00:00Z | E-0001 | {"duration\_s": 624, "pipeline": "pl\_krovist\_a9mf", "rows": 1195000, "run\_id": "x035", "start\_ts": "2026-09-07T02:00:00Z", "status": "success"} |
| 2026-09-08T02:00:00Z | E-0001 | {"duration\_s": 638, "pipeline": "pl\_krovist\_a9mf", "rows": 1186970, "run\_id": "x038", "start\_ts": "2026-09-08T02:00:00Z", "status": "success"} |
| 2026-09-09T02:00:00Z | E-0001 | {"duration\_s": 632, "pipeline": "pl\_krovist\_a9mf", "rows": 1174690, "run\_id": "x041", "start\_ts": "2026-09-09T02:00:00Z", "status": "success"} |
| 2026-09-09T10:08:00Z | E-0005 | {"delta": \[\], "method": "jobservice.insert", "principal": "user:«EMAIL\_da0755»", "resource": "ds\_blonsut\_2kzr.tmp\_look", "ts": "2026-09-09T10:08:00Z"} |
| 2026-09-09T11:32:00Z | E-0006 | {"author": "Anouk «EMAIL\_da0755»", "files": \[{"path": "lib/tegmoss\_7yqn.py", "status": "modified"}\], "message": "Tidy up option handling", "patch": "- size = opts.get(\\"batch\_size\\", DEFAULT\_SI… |
| 2026-09-09T16:12:00Z | E-0006 | {"author": "Sam «EMAIL\_d02b8d»", "files": \[{"path": "dashboards/loads.json", "status": "modified"}\], "message": "Rename a chart axis", "patch": "- y: Rows\\n+ y: Rows per day", "sha": "55c1be447d8b",… |
| 2026-09-09T17:40:00Z | E-0005 | {"delta": \[\], "method": "compute.pools.update", "principal": "user:«EMAIL\_d02b8d»", "resource": "pool\_gorwick\_3ndh", "ts": "2026-09-09T17:40:00Z"} |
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
| H-1 | framework\_app\_code\_defect | Application code change in source revision c0c28f0f6fcb alters sink batching options, causing a dramatic increase in write requests and extended duration. | 0.40 | 0.85 | 1 (E-0006, E-0014) | leading hypothesis by final posterior; not formally confirmed or refuted |
| H-2 | infra\_config\_change | Reduction of worker capacity in execution pool pool\_gorwick\_3ndh caused resource contention and task queuing. | 0.20 | 0.05 | 1 (E-0005, E-0011) | ranked 2 of 6 by final posterior; not formally confirmed or refuted |
| H-5 | unknown (benign) | The prolonged duration and elevated write request count are temporary artifacts of routine maintenance or telemetry noise with no impact on data correctness. | 0.10 | 0.04 | 1 (E-0001) | ranked 3 of 6 by final posterior; not formally confirmed or refuted |
| H-6 | unknown | An unclassified systemic degradation or transient platform issue impacted job execution timing. | 0.10 | 0.03 | 1 (E-0004) | ranked 4 of 6 by final posterior; not formally confirmed or refuted |
| H-3 | pipeline | An upstream job execution or data availability anomaly delayed the start and extended the runtime of dependent processing steps. | 0.15 | 0.02 | 1 (E-0014) | ranked 5 of 6 by final posterior; not formally confirmed or refuted |
| H-4 | schema\_contract | A silent schema modification in the output target dataset forced inefficient serialization and validation retries. | 0.05 | 0.01 | 1 (E-0009) | ranked 6 of 6 by final posterior; not formally confirmed or refuted |

## Investigation activities

Tool calls (probes executed): 8. Probes read data only.

| Time | Stage | Probe | Result | Evidence | Parameters or reason |
|---|---|---|---|---|---|
| 2026-12-26T17:05:08.542373+00:00 | baseline | run\_history | ran | E-0001 | not recorded |
| 2026-12-26T17:05:08.551778+00:00 | baseline | lineage | ran | E-0002, E-0003 | not recorded |
| 2026-12-26T17:05:08.564904+00:00 | baseline | error\_cluster | ran | E-0004 | not recorded |
| 2026-12-26T17:05:08.595622+00:00 | baseline | change\_timeline | ran | E-0005, E-0006, E-0007 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-26T17:05:08.597733+00:00 | baseline | iam\_change\_events | ran | E-0008 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-26T17:05:08.600547+00:00 | baseline | schema\_diff | ran | E-0009 | {"entity": "pl\_krovist\_a9mf"} |
| 2026-12-26T17:05:08.603716+00:00 | baseline | schema\_diff | ran | E-0010 | {"entity": "pool\_gorwick\_3ndh"} |
| 2026-12-26T17:05:08.693071+00:00 | baseline | related\_components | ran | E-0011, E-0012, E-0013, E-0014 | {"entity": "pl\_krovist\_a9mf"} |

Stages:

| Time | Stage | Detail |
|---|---|---|
| 2026-12-26T17:05:08.532294+00:00 | run\_start |  |
| 2026-12-26T17:05:08.701089+00:00 | suspect\_tests | 9 possible causes tested by code |
| 2026-12-26T17:05:13.715865+00:00 | triage | verdict incident, severity sev3 |
| 2026-12-26T17:05:28.167997+00:00 | hypotheses | 6 hypotheses generated |
| 2026-12-26T17:05:30.715713+00:00 | step | step 1: stop; 6 posterior updates accepted, 0 rejected |
| 2026-12-26T17:05:33.711334+00:00 | diagnosis | round 1: 6 claims |
| 2026-12-26T17:05:33.716326+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:05:36.946830+00:00 | verifier | round 1: verdict upheld |
| 2026-12-26T17:05:36.953388+00:00 | suspect\_verdict | the cause named by the diagnosis: passed |
| 2026-12-26T17:05:36.954850+00:00 | calibration | confidence 0.9546 (high) |
| 2026-12-26T17:05:45.207248+00:00 | remediation |  |
| 2026-12-26T17:05:45.209665+00:00 | run\_end | outcome PENDING\_APPROVAL |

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
| S-6 | SetIamPolicy on ds\_hullmar\_7d: \[{"action": "REMOVE", "member": "user:«EMAIL\_da0755»", "role": "roles/bigquery.dataViewer"}\] | 2026-09-03T12:41:00Z | timing: unclear (at least 6 healthy run(s) of pl\_krovist\_a9mf came after it and before the problem began at 2026-09-10T02:00:00Z, so it did not act at once); reach: unclear (no record connects ds\_hullmar\_7d to pl\_krovist\_a9mf); related jobs: could not be tested (the records do not tell which related jobs have this change) | open | E-0005 |
| S-7 | config of pool\_gorwick\_3ndh: max\_workers 16 -&gt; 8 | 2026-09-09T17:40:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: passed (pool\_gorwick\_3ndh is pl\_krovist\_a9mf itself, or something it depends on or writes; a record about the failure names what changed, or the change is to the job itself); related jobs: FAILED (pl\_dwenhal\_4sct also uses pool\_gorwick\_3ndh and stayed healthy; pl\_smulpek\_y7ge does not, and shows the same problem) | ruled out | E-0005, E-0007 |
| S-8 | commit 55c1be447d8b to dashboards/loads.json | 2026-09-09T16:12:00Z | timing: passed (it came before the first bad run or measurement (2026-09-10T02:00:00Z) and after the last good one (2026-09-09T02:10:32Z)); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: FAILED (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which is older than this commit: it was not in use); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |
| S-9 | commit 833b1e306dea to docs/glossary.md | 2026-09-02T15:05:00Z | timing: unclear (at least 7 healthy run(s) of pl\_krovist\_a9mf came after it and before the problem began at 2026-09-10T02:00:00Z, so it did not act at once); reach: FAILED (it only touches documents, tests or dashboards, which no run uses); version in use: passed (pl\_krovist\_a9mf ran version c0c28f0f6fcb, which includes this commit); related jobs: could not be tested (the records do not tell which related jobs have this change) | ruled out | E-0006 |

## Diagnosis

- Root cause: An application code defect in commit c0c28f0f6fcb incorrectly restricted batching via max\_inflight parameters, causing thousands of write requests and significantly inflating execution duration for pl\_krovist\_a9mf. (C-006)
- Is incident: yes
- Severity: sev3
- Failure class: framework\_app\_code\_defect
- Verifier verdict: upheld
- What limits the confidence: nothing

Causal chain:

1. Anouk modified lib/tegmoss\_7yqn.py with commit c0c28f0f6fcb to update batch size and min\_inflight option handling.
2. The write requests for ds\_blonsut\_2kzr.prenkod\_h8bu reached 23862.
3. Commit c0c28f0f6fcb changed option handling in lib/tegmoss\_7yqn.py, causing an excessive number of write requests and extended pipeline duration.

## Recommended remediation

Text for a human to review. Nothing below was executed or applied.

A cause was found, but no usable change was proposed for it. A person has to decide what to do about the cause.

- Strategy: investigate further
- Addresses: C-006
- Risk: low
- Data loss possible: no
- Written by: code

### Damage already done

Stopping the fault and repairing its damage are separate.

- Damage already done: none found in the diagnosis or the measured output

### Step 1 (immediate): Review the diagnosis and choose a remedy

- Component: pl\_krovist\_a9mf (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: see the missing evidence
- Based on: C-006
- Rollback: not needed, it changes nothing
- Validation: Confirm that the cited records show the cause

Check:

```text
No change. Read the records behind claim C-006, and decide who can remove the cause
```

### Step 2 (immediate): Look for the missing evidence

- Component: pl\_krovist\_a9mf (infrastructure)
- Repository: not recorded in the evidence
- Changes something: no, read-only
- Justification: see the missing evidence
- Based on: no claim
- Rollback: not needed, it changes nothing
- Validation: Confirm that the evidence is available, so that a new investigation can cite it

Check:

```text
No change. Still missing: Application execution logs for run x044 of pl_krovist_a9mf confirming individual write call frequencies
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

- no step the model proposed passed the safety checks, also after one correction

### Components affected

| Component | How |
|---|---|
| pl\_krovist\_a9mf | raised the alert |
| ds\_blonsut\_2kzr.prenkod\_h8bu | downstream of the alerting component; may see the effect |
| dash\_velkrin\_9ptd | downstream of the alerting component; may see the effect |

## Claims

In a quote, `…` marks text left out between verbatim fragments.

### C-001 (observation, validator: valid)

Anouk modified lib/tegmoss\_7yqn.py with commit c0c28f0f6fcb to update batch size and min\_inflight option handling.

Evidence: E-0006

E-0006 (supports):

```text
"author": "Anouk «EMAIL_da0755»"…"message": "Tidy up option handling"…"patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):"…"sha": "c0c28f0f6fcb"…"ts": "2026-09-09T11:32:00Z"
```

### C-002 (observation, validator: valid)

The configuration of pl\_krovist\_a9mf was updated to image loader:205 and source\_revision c0c28f0f6fcb.

Evidence: E-0007

E-0007 (supports):

```text
"diff": [{"after": "loader:205", "before": "loader:204", "change": "changed", "path": "image"}, {"after": "c0c28f0f6fcb", "before": "9d6a1701ff41", "change": "changed", "path": "source_revision"}]…"kind": "config"…"name": "pl_krovist_a9mf"…"previous_ts": "2026-08-24T10:00:00Z"…"ts": "2026-09-09T21:15:00Z"
```

### C-003 (observation, validator: valid)

Pipeline pl\_krovist\_a9mf ran successfully but took 3973 seconds of duration.

Evidence: E-0001

E-0001 (supports):

```text
"duration_s": 3973…"pipeline": "pl_krovist_a9mf"…"rows": 1193086…"run_id": "x044"…"start_ts": "2026-09-10T02:00:00Z"…"status": "success"
```

### C-004 (observation, validator: valid)

The write requests for ds\_blonsut\_2kzr.prenkod\_h8bu reached 23862.

Evidence: E-0014

E-0014 (supports):

```text
"component": "ds_blonsut_2kzr.prenkod_h8bu"…"direction": "up"…"first_unusual_ts": "2026-09-10T03:06:13Z"…"last_usual_ts": "2026-09-09T02:10:32Z"…"measure": "write_requests"…"newest": 23862…"newest_ts": "2026-09-10T03:06:13Z"…"pattern": "step"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 239.5
```

### C-005 (causal_link, validator: valid)

Commit c0c28f0f6fcb changed option handling in lib/tegmoss\_7yqn.py, causing an excessive number of write requests and extended pipeline duration.

Evidence: E-0006, E-0014

E-0006 (supports):

```text
"patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):"…"ts": "2026-09-09T11:32:00Z"
```

E-0014 (supports):

```text
"component": "ds_blonsut_2kzr.prenkod_h8bu"…"direction": "up"…"first_unusual_ts": "2026-09-10T03:06:13Z"…"last_usual_ts": "2026-09-09T02:10:32Z"…"measure": "write_requests"…"newest": 23862…"newest_ts": "2026-09-10T03:06:13Z"…"pattern": "step"…"points": 15…"seen_before": []…"state": "unusual"…"usual": 239.5
```

### C-006 (root_cause, validator: weak)

An application code defect in commit c0c28f0f6fcb incorrectly restricted batching via max\_inflight parameters, causing thousands of write requests and significantly inflating execution duration for pl\_krovist\_a9mf.

Evidence: E-0006

E-0006 (supports):

```text
"patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):"…"ts": "2026-09-09T11:32:00Z"
```

## Missing evidence

- Application execution logs for run x044 of pl\_krovist\_a9mf confirming individual write call frequencies

## Injection flags

None.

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
{"author": "Sam «EMAIL_d02b8d»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Read sink options once per run", "sha": "9d6a1701ff41", "ts": "2026-08-21T09:20:00Z"}
{"author": "Sam «EMAIL_d02b8d»", "files": [{"path": "docs/glossary.md", "status": "modified"}], "message": "Add a glossary", "sha": "833b1e306dea", "ts": "2026-09-02T15:05:00Z"}
{"author": "Anouk «EMAIL_da0755»", "files": [{"path": "lib/tegmoss_7yqn.py", "status": "modified"}], "message": "Tidy up option handling", "patch": "-        size = opts.get(\"batch_size\", DEFAULT_SIZE)\n+        size = min(opts.get(\"batch_size\", DEFAULT_SIZE), opts.get(\"max_inflight\", 50))\n         for part in chunked(rows, size):", "sha": "c0c28f0f6fcb", "ts": "2026-09-09T11:32:00Z"}
{"author": "Sam «EMAIL_d02b8d»", "files": [{"path": "dashboards/loads.json", "status": "modified"}], "message": "Rename a chart axis", "patch": "-  y: Rows\n+  y: Rows per day", "sha": "55c1be447d8b", "ts": "2026-09-09T16:12:00Z"}
```

### E-0007 (change\_timeline@1, found)

```text
{"diff": [{"after": "loader:205", "before": "loader:204", "change": "changed", "path": "image"}, {"after": "c0c28f0f6fcb", "before": "9d6a1701ff41", "change": "changed", "path": "source_revision"}], "kind": "config", "name": "pl_krovist_a9mf", "previous_ts": "2026-08-24T10:00:00Z", "ts": "2026-09-09T21:15:00Z"}
{"diff": [{"after": "loader:205", "before": "loader:204", "change": "changed", "path": "image"}, {"after": "c0c28f0f6fcb", "before": "9d6a1701ff41", "change": "changed", "path": "source_revision"}], "kind": "config", "name": "pl_smulpek_y7ge", "previous_ts": "2026-08-24T10:00:00Z", "ts": "2026-09-09T21:15:00Z"}
{"diff": [{"after": 8, "before": 16, "change": "changed", "path": "max_workers"}], "kind": "config", "name": "pool_gorwick_3ndh", "previous_ts": "2026-08-20T10:00:00Z", "ts": "2026-09-09T17:40:00Z"}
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

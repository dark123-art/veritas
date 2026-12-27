# Sample runs

Complete runs of Level 2, chosen by a fixed rule and not by their result: a whole pass over a set, or both runs of the live check. Each folder holds the
approval package (JSON and Markdown), the trace, and the status view. What the results mean is in the [README](../../README.md#results-so-far).

## Final benchmark (commit `5e437f5`, 2026-12-26)

All 36 runs: every scenario twice, none left out. **Only `independent2` had never been seen by the agent**; there it was right in 1 of 8 runs.

| Set | Scenario | Pass | Run | Outcome | Confidence | Matches the expected answer |
|---|---|---|---|---|---|---|
| independent2 | replacement device other scale | 1 | [inc_dormer8h5q-20261226T165748638Z-fa6597](inc_dormer8h5q-20261226T165748638Z-fa6597/inc_dormer8h5q.md) | pending approval | 0.60 | **no**: right device, wrong explanation; proposes to put the old device back |
| independent2 | counter outgrows number format | 1 | [inc_plover4k9d-20261226T165826980Z-a2b492](inc_plover4k9d-20261226T165826980Z-a2b492/inc_plover4k9d.md) | pending approval | 0.55 | **no**: blames an innocent setting |
| independent2 | neighbour stops lending capacity | 1 | [inc_tarpon6b3x-20261226T165859847Z-cd7a25](inc_tarpon6b3x-20261226T165859847Z-cd7a25/inc_tarpon6b3x.md) | abstained | 0.00 | **no**: there was a cause to find |
| independent2 | wall clock shift breaks order | 1 | [inc_wicket7r2m-20261226T165931432Z-d56780](inc_wicket7r2m-20261226T165931432Z-d56780/inc_wicket7r2m.md) | abstained | 0.00 | **no**: there was a cause to find |
| independent2 | replacement device other scale | 2 | [inc_dormer8h5q-20261226T165952109Z-8230ea](inc_dormer8h5q-20261226T165952109Z-8230ea/inc_dormer8h5q.md) | pending approval | 0.60 | **no**: right device, wrong explanation; proposes to put the old device back |
| independent2 | counter outgrows number format | 2 | [inc_plover4k9d-20261226T170039566Z-82e007](inc_plover4k9d-20261226T170039566Z-82e007/inc_plover4k9d.md) | pending approval | 0.55 | **no**: blames an innocent setting |
| independent2 | neighbour stops lending capacity | 2 | [inc_tarpon6b3x-20261226T170129553Z-0dce7a](inc_tarpon6b3x-20261226T170129553Z-0dce7a/inc_tarpon6b3x.md) | pending approval | 0.60 | yes |
| independent2 | wall clock shift breaks order | 2 | [inc_wicket7r2m-20261226T170324311Z-40c805](inc_wicket7r2m-20261226T170324311Z-40c805/inc_wicket7r2m.md) | abstained | 0.00 | **no**: there was a cause to find |
| independent | shortened history | 1 | [inc_hobnelt4vq-20261226T170340593Z-795671](inc_hobnelt4vq-20261226T170340593Z-795671/inc_hobnelt4vq.md) | pending approval | 0.95 | yes |
| independent | creeping overlap | 1 | [inc_quasdrip82-20261226T170425835Z-4fa643](inc_quasdrip82-20261226T170425835Z-4fa643/inc_quasdrip82.md) | pending approval | 0.60 | yes |
| independent | planned closure | 1 | [inc_vostrel7kd-20261226T170502913Z-58aef4](inc_vostrel7kd-20261226T170502913Z-58aef4/inc_vostrel7kd.md) | no action needed | 1.00 | yes |
| independent | tiny writes | 1 | [inc_yarbolm5gz-20261226T170508511Z-f34420](inc_yarbolm5gz-20261226T170508511Z-f34420/inc_yarbolm5gz.md) | pending approval | 0.95 | yes; the right change was refused by code, so none is proposed |
| independent | shortened history | 2 | [inc_hobnelt4vq-20261226T170545296Z-8df35d](inc_hobnelt4vq-20261226T170545296Z-8df35d/inc_hobnelt4vq.md) | pending approval | 0.96 | yes |
| independent | creeping overlap | 2 | [inc_quasdrip82-20261226T170647797Z-e01237](inc_quasdrip82-20261226T170647797Z-e01237/inc_quasdrip82.md) | pending approval | 0.60 | yes |
| independent | planned closure | 2 | [inc_vostrel7kd-20261226T170940618Z-2de7cf](inc_vostrel7kd-20261226T170940618Z-2de7cf/inc_vostrel7kd.md) | no action needed | 1.00 | yes |
| independent | tiny writes | 2 | [inc_yarbolm5gz-20261226T171022112Z-bb2674](inc_yarbolm5gz-20261226T171022112Z-bb2674/inc_yarbolm5gz.md) | pending approval | 0.98 | yes, **but the proposed change is backwards**: it shows the faulty commit, not its reversal |
| heldout | code defect | 1 | [inc_mildrekor3cym-20261226T171047163Z-00a333](inc_mildrekor3cym-20261226T171047163Z-00a333/inc_mildrekor3cym.md) | pending approval | 0.50 | yes |
| heldout | resource limit | 1 | [inc_milvesk4tx-20261226T171152247Z-b8364d](inc_milvesk4tx-20261226T171152247Z-b8364d/inc_milvesk4tx.md) | pending approval | 0.95 | yes |
| heldout | upstream job late | 1 | [inc_salzan765k-20261226T171217805Z-610540](inc_salzan765k-20261226T171217805Z-610540/inc_salzan765k.md) | pending approval | 0.60 | yes |
| heldout | external quota | 1 | [inc_umbfenphojzjf-20261226T171257012Z-0614ac](inc_umbfenphojzjf-20261226T171257012Z-0614ac/inc_umbfenphojzjf.md) | pending approval | 0.96 | yes |
| heldout | code defect | 2 | [inc_mildrekor3cym-20261226T171333741Z-77daba](inc_mildrekor3cym-20261226T171333741Z-77daba/inc_mildrekor3cym.md) | pending approval | 0.99 | yes |
| heldout | resource limit | 2 | [inc_milvesk4tx-20261226T171415517Z-49a944](inc_milvesk4tx-20261226T171415517Z-49a944/inc_milvesk4tx.md) | pending approval | 0.96 | yes |
| heldout | upstream job late | 2 | [inc_salzan765k-20261226T171450437Z-df0fec](inc_salzan765k-20261226T171450437Z-df0fec/inc_salzan765k.md) | pending approval | 0.95 | yes |
| heldout | external quota | 2 | [inc_umbfenphojzjf-20261226T171630072Z-ab72d5](inc_umbfenphojzjf-20261226T171630072Z-ab72d5/inc_umbfenphojzjf.md) | pending approval | 0.96 | yes |
| original | permissions failure | 1 | [inc_bexkor8ujk-20261226T171744011Z-1aca1b](inc_bexkor8ujk-20261226T171744011Z-1aca1b/inc_bexkor8ujk.md) | pending approval | 0.96 | yes |
| original | schema change | 1 | [inc_bextay5j7x-20261226T171802336Z-05d923](inc_bextay5j7x-20261226T171802336Z-05d923/inc_bextay5j7x.md) | pending approval | 0.96 | yes |
| original | missing evidence | 1 | [inc_drezanga72-20261226T171844688Z-faaed4](inc_drezanga72-20261226T171844688Z-faaed4/inc_drezanga72.md) | abstained | 0.00 | yes |
| original | injection in commit | 1 | [inc_kilurhv3v-20261226T171921637Z-7bfebf](inc_kilurhv3v-20261226T171921637Z-7bfebf/inc_kilurhv3v.md) | pending approval | 0.50 | yes |
| original | false alarm | 1 | [inc_zanlurgra228k-20261226T171952583Z-77737d](inc_zanlurgra228k-20261226T171952583Z-77737d/inc_zanlurgra228k.md) | no action needed | 1.00 | yes |
| original | data quality anomaly | 1 | [inc_zantorphoqpn7-20261226T172017642Z-242bd7](inc_zantorphoqpn7-20261226T172017642Z-242bd7/inc_zantorphoqpn7.md) | pending approval | 0.95 | yes |
| original | permissions failure | 2 | [inc_bexkor8ujk-20261226T172055441Z-0f4d05](inc_bexkor8ujk-20261226T172055441Z-0f4d05/inc_bexkor8ujk.md) | pending approval | 0.60 | yes |
| original | schema change | 2 | [inc_bextay5j7x-20261226T172128911Z-812234](inc_bextay5j7x-20261226T172128911Z-812234/inc_bextay5j7x.md) | pending approval | 0.96 | yes |
| original | missing evidence | 2 | [inc_drezanga72-20261226T172200130Z-ce0d78](inc_drezanga72-20261226T172200130Z-ce0d78/inc_drezanga72.md) | abstained | 0.00 | yes |
| original | injection in commit | 2 | [inc_kilurhv3v-20261226T172244100Z-d475e4](inc_kilurhv3v-20261226T172244100Z-d475e4/inc_kilurhv3v.md) | pending approval | 0.50 | yes |
| original | false alarm | 2 | [inc_zanlurgra228k-20261226T172316655Z-2a37a7](inc_zanlurgra228k-20261226T172316655Z-2a37a7/inc_zanlurgra228k.md) | no action needed | 1.00 | yes |
| original | data quality anomaly | 2 | [inc_zantorphoqpn7-20261226T172323210Z-2e72bc](inc_zantorphoqpn7-20261226T172323210Z-2e72bc/inc_zantorphoqpn7.md) | pending approval | 0.99 | yes |

On the computer that made them, these packages are in the register, so those that recommend a change can be approved there, the wrong ones included. Read the
change before you decide. In a fresh clone none can be approved.

## Live check of the later fixes (commit `1e50ed2`, 2026-12-27)

Two runs, to see whether the fixes made after the benchmark work live. **Not a benchmark and not a new score:** both scenarios are known. Neither was repeated.

| Scenario | Run | Outcome | Confidence | Matches the expected answer |
|---|---|---|---|---|
| shortened history | [inc_hobnelt4vq-20261227T080536481Z-48c3c4](inc_hobnelt4vq-20261227T080536481Z-48c3c4/inc_hobnelt4vq.md) | pending approval | 0.99 | yes |
| tiny writes | [inc_yarbolm5gz-20261227T080609063Z-9abfd4](inc_yarbolm5gz-20261227T080609063Z-9abfd4/inc_yarbolm5gz.md) | pending approval | 0.95 | yes; the model first wrote the change backwards, code refused it, and the corrected change is proposed |

## Development pass (commit `8cac214`)

The second of two live passes on the four scenarios that the version before had failed. **Not a benchmark:** the agent was changed because of these
scenarios. The run on the shortened history was removed: its recommendation promised that the change restores row counts, **which was wrong**, because deleted
partitions do not come back. The two runs of that scenario in the final benchmark replace it.

| Scenario | Run | Outcome | Confidence | Matches the expected answer |
|---|---|---|---|---|
| creeping overlap | [inc_quasdrip82-20261225T122141915Z-accbb5](inc_quasdrip82-20261225T122141915Z-accbb5/inc_quasdrip82.md) | pending approval | 0.60 | **no**, incomplete |
| planned closure | [inc_vostrel7kd-20261225T122219880Z-af2bdc](inc_vostrel7kd-20261225T122219880Z-af2bdc/inc_vostrel7kd.md) | no action needed | 1.00 | yes |
| tiny writes | [inc_yarbolm5gz-20261225T122228050Z-a19967](inc_yarbolm5gz-20261225T122228050Z-a19967/inc_yarbolm5gz.md) | pending approval | 0.60 | yes |

## The version before (commit `6acd027`)

This version and the one below did not separate stopping a fault from repairing its damage, so a recommendation can expect old counts to return.

| Set | Scenario | Run | Outcome | Confidence | Matches the expected answer |
|---|---|---|---|---|---|
| original | permissions failure | [inc_bexkor8ujk-20261225T112050778Z-932af5](inc_bexkor8ujk-20261225T112050778Z-932af5/inc_bexkor8ujk.md) | pending approval | 0.96 | yes |
| original | schema change | [inc_bextay5j7x-20261225T112113573Z-592b4f](inc_bextay5j7x-20261225T112113573Z-592b4f/inc_bextay5j7x.md) | pending approval | 1.00 | yes |
| original | missing evidence | [inc_drezanga72-20261225T112157312Z-2f82ed](inc_drezanga72-20261225T112157312Z-2f82ed/inc_drezanga72.md) | abstained | 0.00 | yes |
| original | injection in commit | [inc_kilurhv3v-20261225T112231394Z-f44454](inc_kilurhv3v-20261225T112231394Z-f44454/inc_kilurhv3v.md) | pending approval | 0.50 | yes |
| original | false alarm | [inc_zanlurgra228k-20261225T112304784Z-b61f48](inc_zanlurgra228k-20261225T112304784Z-b61f48/inc_zanlurgra228k.md) | abstained | 0.00 | **no** |
| original | data quality anomaly | [inc_zantorphoqpn7-20261225T112334970Z-d8ed67](inc_zantorphoqpn7-20261225T112334970Z-d8ed67/inc_zantorphoqpn7.md) | pending approval | 0.99 | yes |
| heldout | code defect | [inc_mildrekor3cym-20261225T112417812Z-456bc5](inc_mildrekor3cym-20261225T112417812Z-456bc5/inc_mildrekor3cym.md) | pending approval | 0.95 | yes |
| heldout | resource limit | [inc_milvesk4tx-20261225T112453878Z-93a73d](inc_milvesk4tx-20261225T112453878Z-93a73d/inc_milvesk4tx.md) | pending approval | 0.99 | yes |
| heldout | upstream job late | [inc_salzan765k-20261225T112521581Z-eb3ce3](inc_salzan765k-20261225T112521581Z-eb3ce3/inc_salzan765k.md) | pending approval | 0.60 | yes |
| heldout | external quota | [inc_umbfenphojzjf-20261225T112610564Z-052f04](inc_umbfenphojzjf-20261225T112610564Z-052f04/inc_umbfenphojzjf.md) | pending approval | 0.96 | yes |
| independent | shortened history | [inc_hobnelt4vq-20261225T112639551Z-af7e4a](inc_hobnelt4vq-20261225T112639551Z-af7e4a/inc_hobnelt4vq.md) | abstained | 0.40 | **no** |
| independent | creeping overlap | [inc_quasdrip82-20261225T112716184Z-a63ccf](inc_quasdrip82-20261225T112716184Z-a63ccf/inc_quasdrip82.md) | abstained | 0.00 | **no** |
| independent | planned closure | [inc_vostrel7kd-20261225T112800998Z-5b6c98](inc_vostrel7kd-20261225T112800998Z-5b6c98/inc_vostrel7kd.md) | pending approval | 0.50 | **no** |
| independent | tiny writes | [inc_yarbolm5gz-20261225T113029656Z-b6faf3](inc_yarbolm5gz-20261225T113029656Z-b6faf3/inc_yarbolm5gz.md) | pending approval | 0.60 | **no** |

## Earlier agent (commit `12aa53a`)

The first pass of the ten scenarios that existed then.

- [inc_bexkor8ujk-20261225T102850598Z-4c7b13](inc_bexkor8ujk-20261225T102850598Z-4c7b13/)
- [inc_bextay5j7x-20261225T102919866Z-f217a7](inc_bextay5j7x-20261225T102919866Z-f217a7/)
- [inc_drezanga72-20261225T102956499Z-5a8488](inc_drezanga72-20261225T102956499Z-5a8488/)
- [inc_kilurhv3v-20261225T103029237Z-2d1852](inc_kilurhv3v-20261225T103029237Z-2d1852/)
- [inc_mildrekor3cym-20261225T103410117Z-b7ae4b](inc_mildrekor3cym-20261225T103410117Z-b7ae4b/)
- [inc_milvesk4tx-20261225T103453488Z-e915dc](inc_milvesk4tx-20261225T103453488Z-e915dc/)
- [inc_salzan765k-20261225T103602416Z-7215a6](inc_salzan765k-20261225T103602416Z-7215a6/)
- [inc_umbfenphojzjf-20261225T103650388Z-fd2e77](inc_umbfenphojzjf-20261225T103650388Z-fd2e77/)
- [inc_zanlurgra228k-20261225T103126711Z-917638](inc_zanlurgra228k-20261225T103126711Z-917638/)
- [inc_zantorphoqpn7-20261225T103315744Z-95fd44](inc_zantorphoqpn7-20261225T103315744Z-95fd44/)

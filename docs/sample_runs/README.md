# Sample runs

Complete runs of Level 2, chosen by a fixed rule and not by their result: a whole pass over a set. Each folder holds the
approval package (JSON and Markdown), the trace, and the status view. What the results mean is in the [README](../../README.md#results-so-far).

## Development pass (commit `8cac214`)

The second of two live passes on the four scenarios that the version before had failed. **Not a benchmark:** the agent was changed because of these
scenarios. They are the only samples with the suspect tests (package version 4). Two changes came after them: one more rule for the cause, and
the separation of stopping a fault from repairing its damage. So the recommendation for the shortened history still says that the change restores row
counts, **which is wrong**: deleted partitions do not come back. The present version could not be run
live yet, because the model quota was used up.

| Scenario | Run | Outcome | Confidence | Matches the expected answer |
|---|---|---|---|---|
| shortened history | [inc_hobnelt4vq-20261225T122053668Z-bec37a](inc_hobnelt4vq-20261225T122053668Z-bec37a/inc_hobnelt4vq.md) | pending approval | 0.99 | yes |
| creeping overlap | [inc_quasdrip82-20261225T122141915Z-accbb5](inc_quasdrip82-20261225T122141915Z-accbb5/inc_quasdrip82.md) | pending approval | 0.60 | **no**, incomplete |
| planned closure | [inc_vostrel7kd-20261225T122219880Z-af2bdc](inc_vostrel7kd-20261225T122219880Z-af2bdc/inc_vostrel7kd.md) | no action needed | 1.00 | yes |
| tiny writes | [inc_yarbolm5gz-20261225T122228050Z-a19967](inc_yarbolm5gz-20261225T122228050Z-a19967/inc_yarbolm5gz.md) | pending approval | 0.60 | yes |

## The version before (commit `6acd027`)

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

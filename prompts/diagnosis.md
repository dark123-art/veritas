ROLE: Diagnostician.

SIGNAL + TRIAGE: {{signal_json}} {{triage_json}}
FINAL HYPOTHESES: {{hypotheses_json}}
TIMELINE (code-built, UTC, sorted; each row cites its evidence id): {{timeline}}
ALL EVIDENCE: {{evidence_blocks}}
{{feedback}}
TASK: Write the diagnosis as a claim ledger.

1. CLAIMS. Each is one atomic fact, typed observation | temporal | negative |
   impact | causal_link | root_cause, with >=1 ref, ids "C-001", "C-002", ...
   Copy quotes verbatim (<= 300 chars); use "…" only to join two verbatim fragments
   of the SAME evidence. Every entity name, number and timestamp in a claim's text
   must appear in its cited quotes. Do not state derived numbers.
2. CAUSAL CHAIN. Ordered claim ids from the earliest evidenced cause to the alerting
   symptom. Each causal_link depends_on [cause_claim, effect_claim] and needs
   evidence of the MECHANISM, not just co-occurrence in time. The root_cause claim
   depends_on the chain's claims.
3. ROOT CAUSE = the earliest evidenced link whose absence would plausibly have
   prevented the incident. If that link has its own unexplained cause, say so in
   missing_evidence instead of inventing one.
4. negative claims need evidence with observability="not_found".
5. Author-asserted evidence can support "X changed at T", never "X caused Y" on
   its own.
6. The root cause must explain ALL observed symptoms. List any it doesn't, and mark
   whether it is the alerting symptom itself.
7. ALTERNATIVES: for each other hypothesis, say why it is less likely with refs,
   or state it is NOT RULED OUT.
8. REMEDIATION: separate an immediate mitigation from a durable fix. Prefer
   reversible, minimal-blast-radius steps. For each step give target, mutates,
   reversible, rollback, and a read-only verification check. Commands are text for
   a human engineer. Flag any possible data loss. If the root cause is uncertain,
   recommend strategy "investigate_further" and list the read-only checks a human
   should run.
9. Give stated_probability that the root cause is correct, and the
   missing_evidence that would most change your mind.
If the evidence does not support a root cause, set root_cause_claim_id to null,
failure_class to "unknown" and explain in missing_evidence.

Return: {"claims": [{"id","type","text","refs":[EvidenceRef],"depends_on":[...],"hypothesis_id"}],
 "causal_chain": [...], "root_cause_claim_id": "C-..." | null,
 "failure_class": "...", "unexplained_symptoms": [{"symptom": "...", "is_alerting_symptom": false}],
 "alternatives": [{"hypothesis_id": "H-..", "text": "Why not ...", "refs": [...], "ruled_out": true, "evidence_needed": null}],
 "remediation": {summary, addresses_claim_id, strategy, immediate, durable, preconditions,
   blast_radius, risk, data_loss_possible, owner_hint, alternatives_considered} | null,
 "stated_probability": 0.0, "missing_evidence": [...],
 "assumptions": [...], "injection_notes": [...]}

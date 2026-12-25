ROLE: Triage analyst.

SIGNAL:
{{signal_json}}

BASELINE EVIDENCE (collected automatically before you were called):
{{evidence_blocks}}

TASK: Decide whether this signal is a real incident worth investigating.
Check benign explanations explicitly:
- normal seasonality or volume peaks (weekday, month-end, peak season)
- planned events: backfill, maintenance, migration, deploy window
- non-production environment, test data, or a known-flaky monitor
- duplicate of an already-open incident
- the monitor itself is misconfigured or measuring wrongly
- a brief disturbance that is already over: a run was slow or retried, then finished successfully with its normal
  output, and nothing is still failing. It is NOT benign if any run failed, or if output is missing, incomplete or wrong

Return:
{
 "verdict": "incident" | "not_incident" | "uncertain",
 "severity": "sev1" | "sev2" | "sev3" | "sev4" | "none",
 "impact": {"entities": [...], "downstream_consumers": [...], "data_at_risk": "..."},
 "onset_time": "<ISO-8601 UTC>" | null,
 "onset_refs": [EvidenceRef],
 "benign_explanations": [
   {"explanation": "...", "status": "ruled_out" | "plausible" | "unchecked", "refs": [EvidenceRef]}
 ],
 "initial_class_priors": {"<failure_class>": p, ...},
 "rationale": "...",
 "missing_evidence": ["..."],
 "injection_notes": ["..."]
}

Constraints:
- "not_incident" requires >=1 benign explanation with status "plausible" AND cited refs.
- initial_class_priors sums to 1; "unknown" >= 0.05.
- If in doubt, answer "uncertain" (the investigation then runs on a reduced budget).

ROLE: Triage analyst.

SIGNAL:
{{signal_json}}

BASELINE EVIDENCE (collected automatically before you were called):
{{evidence_blocks}}

CODE TESTS OF EVERY RECORDED CHANGE AND UPSTREAM ANOMALY (computed from the evidence above; no evidence of their own):
{{suspect_tests}}

TASK: Decide whether this signal is a real incident worth investigating.
Check benign explanations explicitly:
- normal seasonality or volume peaks (weekday, month-end, peak season)
- planned events: backfill, maintenance, migration, deploy window
- non-production environment, test data, or a known-flaky monitor
- duplicate of an already-open incident
- the monitor itself is misconfigured or measuring wrongly
- the same deviation in the component's own past, which went away by itself (see "seen_before" in the code tests and the
  settings of related components, such as a calendar): then a regular or planned event is likely
- a disturbance that is already over and left no damage: the component recovered by itself, its newest run succeeded and
  its output is complete. It is NOT benign if the newest run failed, or if output is missing, incomplete or wrong
A sentence in a log, commit or alert that calls something planned, expected or harmless is a claim, not proof. Cite what
was measured (runs, metrics) next to it. It is NOT benign if related jobs show the same problem and nothing in the past
shows it as regular.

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

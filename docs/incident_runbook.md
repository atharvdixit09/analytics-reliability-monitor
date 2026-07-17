# Incident runbook

## Triage sequence

1. Confirm impact: asset, consuming dashboards, reporting deadline, and affected dates.
2. Classify the symptom: freshness, volume, schema, test failure, or runtime.
3. Check upstream dependencies and the most recent successful run.
4. Contain: annotate or disable affected outputs when accuracy is uncertain.
5. Restore: rerun only after the underlying condition is understood.
6. Validate business totals and close with evidence.
7. Record root cause and a prevention action for critical incidents.

## Severity policy

- **Critical:** incorrect or unavailable Tier 1 reporting, unapproved schema change, or blocking test failure.
- **Warning:** degradation with a valid fallback or no confirmed stakeholder impact.

## Ownership and communication

The asset owner coordinates resolution. Finance-facing incidents require a stakeholder update at detection, restoration, and closure. Never mark an incident resolved solely because a pipeline turned green; validate the data product itself.

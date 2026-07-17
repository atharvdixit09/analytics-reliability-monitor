# Design decisions

- **Asset-level contracts:** thresholds vary by business criticality instead of using one global rule.
- **Trailing baselines:** volume is compared with the previous seven observations to avoid leakage from the current anomaly.
- **Actionable alerts:** every incident includes owner, severity, observed value, and threshold.
- **Transparent rules:** deterministic controls are preferred before complex anomaly models so analysts can explain alerts.
- **Synthetic failure injection:** known incidents make monitor recall testable in CI.

## Production extensions

- Persist state in Snowflake and ingest dbt `run_results.json` and `manifest.json`.
- Add seasonality-aware baselines for weekly and month-end workloads.
- Route alerts through PagerDuty or Slack with deduplication and quiet periods.
- Track mean time to detect, acknowledge, and recover.
- Add lineage-aware blast-radius scoring.

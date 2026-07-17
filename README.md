# Analytics Reliability Monitor

A production-minded observability system for analytics assets. It detects freshness breaches, volume anomalies, schema drift, failed data tests, and runtime regressions; assigns severity and ownership; and produces an incident dashboard for the data team.

The project uses deterministic synthetic telemetry and Python's standard library, so reviewers can run it without a cloud account. The monitoring patterns map directly to Snowflake tasks, dbt artifacts, BI extract logs, and orchestration metadata.

## Business problem

A dashboard can be technically available while still being wrong. Finance and executive reporting need controls that answer: Is the data current? Did volume change unexpectedly? Did a schema change? Did a quality assertion fail? Who owns the response?

## What this demonstrates

- Data contracts and asset ownership
- SLA-driven freshness monitoring
- Rolling-baseline volume anomaly detection
- Schema drift and test-failure detection
- Incident severity, status, routing, and runbooks
- Monitoring quality tests and GitHub Actions
- Stakeholder-facing reliability scorecards

## Run

```bash
make all
```

Or run each step:

```bash
python3 src/generate_telemetry.py
python3 src/run_monitor.py
python3 -m unittest discover -s tests -v
python3 src/build_dashboard.py
```

Open `dashboard/index.html` to inspect the reliability scorecard.

## Detection model

| Control | Detection logic | Example severity |
|---|---|---|
| Freshness | hours since latest record exceeds asset SLA | Critical for executive assets |
| Volume | daily row count differs materially from trailing 7-day baseline | Warning or critical |
| Schema | observed schema fingerprint differs from contract | Critical |
| Tests | one or more blocking data tests fail | Critical |
| Runtime | execution duration exceeds configured threshold | Warning |

## Architecture

```text
Orchestrator / warehouse / BI telemetry
                 │
                 ▼
       normalized observations
                 │
        ┌────────┼─────────┐
        ▼        ▼         ▼
      SLAs   baselines   contracts
        └────────┼─────────┘
                 ▼
         incident detections
                 │
         ┌───────┴────────┐
         ▼                ▼
   reliability mart   incident queue
         │
         ▼
      scorecard
```

See [docs/incident_runbook.md](docs/incident_runbook.md) and [docs/design_decisions.md](docs/design_decisions.md).

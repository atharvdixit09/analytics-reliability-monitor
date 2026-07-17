"""Generate deterministic analytics telemetry with known incident injections."""
import csv, json, random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

def main():
    rng = random.Random(20260717)
    assets = json.loads((ROOT / "config" / "assets.json").read_text())
    start = date(2026, 5, 15)
    base_volume = {"executive_arr": 52000, "customer_360": 180000, "product_usage": 2400000, "sales_pipeline": 95000}
    rows = []
    for day_index in range(45):
        run_date = start + timedelta(days=day_index)
        for asset in assets:
            asset_id = asset["asset_id"]
            volume = int(base_volume[asset_id] * (1 + rng.uniform(-0.06, 0.06)))
            freshness = round(rng.uniform(1.2, asset["freshness_sla_hours"] * .55), 2)
            runtime = int(asset["max_runtime_seconds"] * rng.uniform(.35, .72))
            schema = asset["expected_schema"]
            test_failures = 0
            # Deliberate incidents exercise every control type.
            if day_index == 34 and asset_id == "executive_arr": freshness = 19.5
            if day_index == 36 and asset_id == "customer_360": volume = int(base_volume[asset_id] * .42)
            if day_index == 38 and asset_id == "sales_pipeline": schema = "pipeline_v5_unapproved"
            if day_index == 40 and asset_id == "product_usage": test_failures = 3
            if day_index == 42 and asset_id == "customer_360": runtime = 880
            rows.append({
                "run_date": run_date.isoformat(), "asset_id": asset_id, "status": "success",
                "row_count": volume, "freshness_hours": freshness, "schema_hash": schema,
                "test_failures": test_failures, "runtime_seconds": runtime
            })
    RAW.mkdir(parents=True, exist_ok=True)
    with (RAW / "observations.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print(f"Generated {len(rows)} asset observations with 5 controlled incidents.")

if __name__ == "__main__": main()

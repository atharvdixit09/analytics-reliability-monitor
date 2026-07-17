"""Evaluate telemetry against contracts and persist incidents and scorecards."""
import csv, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "reliability.db"

def severity(tier, control):
    if control in {"schema_drift", "test_failure"} or (tier == 1 and control == "freshness"): return "critical"
    return "warning"

def main():
    assets = json.loads((ROOT / "config" / "assets.json").read_text())
    observations = list(csv.DictReader((ROOT / "data" / "raw" / "observations.csv").open()))
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.executescript("DROP TABLE IF EXISTS assets; DROP TABLE IF EXISTS observations; DROP TABLE IF EXISTS incidents; DROP TABLE IF EXISTS reliability_daily;")
        conn.execute("CREATE TABLE assets(asset_id TEXT PRIMARY KEY,name TEXT,owner TEXT,tier INTEGER,freshness_sla_hours REAL,volume_threshold_pct REAL,max_runtime_seconds INTEGER,expected_schema TEXT)")
        conn.executemany("INSERT INTO assets VALUES(:asset_id,:name,:owner,:tier,:freshness_sla_hours,:volume_threshold_pct,:max_runtime_seconds,:expected_schema)", assets)
        conn.execute("CREATE TABLE observations(run_date TEXT,asset_id TEXT,row_count INTEGER,freshness_hours REAL,schema_hash TEXT,test_failures INTEGER,runtime_seconds INTEGER,status TEXT,PRIMARY KEY(run_date,asset_id))")
        conn.executemany("INSERT INTO observations VALUES(:run_date,:asset_id,:row_count,:freshness_hours,:schema_hash,:test_failures,:runtime_seconds,:status)", observations)
        conn.execute("CREATE TABLE incidents(incident_id TEXT PRIMARY KEY,run_date TEXT,asset_id TEXT,control_name TEXT,severity TEXT,observed_value TEXT,threshold TEXT,owner TEXT,status TEXT)")
        asset_map = {a["asset_id"]: a for a in assets}; incidents = []
        for obs in observations:
            a = asset_map[obs["asset_id"]]; checks = []
            if float(obs["freshness_hours"]) > a["freshness_sla_hours"]: checks.append(("freshness", obs["freshness_hours"], a["freshness_sla_hours"]))
            if obs["schema_hash"] != a["expected_schema"]: checks.append(("schema_drift", obs["schema_hash"], a["expected_schema"]))
            if int(obs["test_failures"]) > 0: checks.append(("test_failure", obs["test_failures"], "0"))
            if int(obs["runtime_seconds"]) > a["max_runtime_seconds"]: checks.append(("runtime", obs["runtime_seconds"], a["max_runtime_seconds"]))
            history = conn.execute("SELECT row_count FROM observations WHERE asset_id=? AND run_date<? ORDER BY run_date DESC LIMIT 7", (obs["asset_id"], obs["run_date"])).fetchall()
            if len(history) == 7:
                baseline = sum(x[0] for x in history) / 7
                deviation = abs(int(obs["row_count"]) - baseline) / baseline
                if deviation > a["volume_threshold_pct"]: checks.append(("volume", round(deviation, 3), a["volume_threshold_pct"]))
            for control, observed, threshold in checks:
                incidents.append((f"{obs['run_date']}-{obs['asset_id']}-{control}", obs["run_date"], obs["asset_id"], control, severity(a["tier"], control), str(observed), str(threshold), a["owner"], "open"))
        conn.executemany("INSERT INTO incidents VALUES(?,?,?,?,?,?,?,?,?)", incidents)
        conn.executescript("""
        CREATE TABLE reliability_daily AS
        WITH totals AS (SELECT run_date, COUNT(*) AS monitored_assets FROM observations GROUP BY 1),
        incident_counts AS (SELECT run_date, COUNT(DISTINCT asset_id) AS impacted_assets, SUM(severity='critical') AS critical_incidents, COUNT(*) AS incidents FROM incidents GROUP BY 1)
        SELECT t.run_date,t.monitored_assets,COALESCE(i.impacted_assets,0) impacted_assets,COALESCE(i.incidents,0) incidents,COALESCE(i.critical_incidents,0) critical_incidents,
               ROUND((t.monitored_assets-COALESCE(i.impacted_assets,0))*100.0/t.monitored_assets,1) reliability_score
        FROM totals t LEFT JOIN incident_counts i USING(run_date);
        """)
    print(f"Evaluated {len(observations)} observations and opened {len(incidents)} incidents.")

if __name__ == "__main__": main()

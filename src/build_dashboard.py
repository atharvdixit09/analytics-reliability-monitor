import json, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/"data/warehouse/reliability.db"
def read(conn,query):
    cur=conn.execute(query); cols=[x[0] for x in cur.description]; return [dict(zip(cols,row)) for row in cur.fetchall()]
with sqlite3.connect(DB) as conn:
    payload={"daily":read(conn,"SELECT * FROM reliability_daily ORDER BY run_date"),"incidents":read(conn,"SELECT i.*,a.name FROM incidents i JOIN assets a USING(asset_id) ORDER BY run_date DESC"),"assets":read(conn,"SELECT * FROM assets ORDER BY tier,name")}
(ROOT/"dashboard/data.js").write_text("window.RELIABILITY_DATA="+json.dumps(payload)+";\n")
print("Dashboard payload generated.")

import sqlite3, unittest
from pathlib import Path
DB=Path(__file__).resolve().parents[1]/"data/warehouse/reliability.db"
class ReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.conn=sqlite3.connect(DB)
    @classmethod
    def tearDownClass(cls): cls.conn.close()
    def scalar(self,q): return self.conn.execute(q).fetchone()[0]
    def test_observation_grain_is_unique(self): self.assertEqual(self.scalar("SELECT COUNT(*)-COUNT(DISTINCT run_date||asset_id) FROM observations"),0)
    def test_all_assets_have_owners(self): self.assertEqual(self.scalar("SELECT COUNT(*) FROM assets WHERE owner IS NULL OR owner=''"),0)
    def test_each_control_is_exercised(self): self.assertEqual(self.scalar("SELECT COUNT(DISTINCT control_name) FROM incidents"),5)
    def test_known_incidents_detected(self): self.assertGreaterEqual(self.scalar("SELECT COUNT(*) FROM incidents"),5)
    def test_scores_are_bounded(self): self.assertEqual(self.scalar("SELECT COUNT(*) FROM reliability_daily WHERE reliability_score<0 OR reliability_score>100"),0)
    def test_critical_incidents_have_owner(self): self.assertEqual(self.scalar("SELECT COUNT(*) FROM incidents WHERE severity='critical' AND (owner IS NULL OR owner='')"),0)
if __name__=="__main__": unittest.main()

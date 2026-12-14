import sqlite3
import unittest
from src.pipeline import generate_runs, load_database, export_facts, kpis

class PipelineTests(unittest.TestCase):
    def test_reproducibility(self):
        self.assertEqual(list(generate_runs(days=2)), list(generate_runs(days=2)))
    def test_data_integrity(self):
        with sqlite3.connect(':memory:') as conn:
            load_database(conn, list(generate_runs()))
            rows = export_facts(conn)
            self.assertEqual(len(rows),2160)
            for row in rows:
                self.assertEqual(row['units']-row['first_pass'],sum(row[k] for k in ('wiring','calibration','component','other')))
                self.assertLessEqual(row['scrap'],row['units']-row['first_pass'])
                self.assertLessEqual(row['downtime'],row['planned'])
            sql_units = conn.execute('SELECT SUM(units) FROM line_kpis').fetchone()[0]
            self.assertEqual(sql_units,kpis(rows)['units'])
    def test_weighted_ratio(self):
        rows=[dict(units=100,first_pass=90,scrap=2,planned=480,downtime=10),dict(units=10,first_pass=10,scrap=0,planned=480,downtime=20)]
        self.assertAlmostEqual(kpis(rows)['fpy_pct'],100*100/110)
    def test_empty(self):
        self.assertIsNone(kpis([])['fpy_pct'])
    def test_reject_invalid_data(self):
        row=list(next(generate_runs(days=1)));row[8]=row[7]+1
        with sqlite3.connect(':memory:') as conn:
            with self.assertRaises(sqlite3.IntegrityError):load_database(conn,[row])

if __name__=='__main__': unittest.main()

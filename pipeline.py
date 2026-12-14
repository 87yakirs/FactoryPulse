"""Generate reproducible synthetic production data, load SQLite, publish dashboard."""
import csv
from datetime import date, timedelta
import json
from pathlib import Path
import random
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ('run_id','run_date','line','shift','product','planned_minutes',
           'downtime_minutes','units','first_pass','scrap','defect_wiring',
           'defect_calibration','defect_component','defect_other')


def generate_runs(seed=42, days=180):
    rng = random.Random(seed)
    start = date(2026, 1, 1)
    for day in range(days):
        for idx, line in enumerate(('Line A','Line B','Line C','Line D')):
            for shift in ('Morning','Evening','Night'):
                product = rng.choice(('Power Meter','Control Panel','Sensor Module'))
                # Deliberate simulated process deterioration, for root-cause investigation.
                risk = .025 + .012 * idx + (.012 if shift == 'Night' else 0)
                incident = line == 'Line C' and day >= 120
                risk += .045 if incident else 0
                downtime = min(180, max(0, round(rng.gauss(23 + 5*idx + (30 if incident else 0), 12))))
                units = max(1, round((480-downtime)*rng.uniform(.30,.48)))
                defects = sum(rng.random() < risk for _ in range(units))
                causes = [0,0,0,0]
                for cause in rng.choices(range(4), weights=[5,2,2,1] if incident else [3,3,3,1], k=defects):
                    causes[cause] += 1
                scrap = sum(rng.random() < .23 for _ in range(defects))
                yield (day*12+idx*3+('Morning','Evening','Night').index(shift)+1,
                       (start+timedelta(days=day)).isoformat(),line,shift,product,480,
                       downtime,units,units-defects,scrap,*causes)


def load_database(connection, rows):
    connection.executescript((ROOT/'sql/schema.sql').read_text())
    connection.executescript((ROOT/'sql/reporting.sql').read_text())
    with connection:
        connection.execute('DELETE FROM production_run')
        connection.executemany('INSERT INTO production_run VALUES ('+','.join('?' for _ in COLUMNS)+')', rows)


def export_facts(connection):
    connection.row_factory = sqlite3.Row
    return [dict(row) for row in connection.execute('SELECT * FROM quality_facts ORDER BY run_date,line,shift')]


def kpis(rows):
    totals = {key: sum(row[key] for row in rows) for key in ('units','first_pass','scrap','planned','downtime')}
    def ratio(a,b):
        return 100 * totals[a]/totals[b] if totals[b] else None
    return {**totals, 'fpy_pct':ratio('first_pass','units'), 'scrap_pct':ratio('scrap','units'), 'downtime_pct':ratio('downtime','planned')}


def main():
    rows = list(generate_runs())
    data_dir = ROOT/'data'
    data_dir.mkdir(exist_ok=True)
    with (data_dir/'production_runs.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n'); writer.writerow(COLUMNS); writer.writerows(rows)
    with sqlite3.connect(data_dir/'factory.db') as conn:
        load_database(conn, rows)
        facts = export_facts(conn)
        print(json.dumps(kpis(facts), indent=2))
    template = (ROOT/'src/dashboard.template.html').read_text(encoding='utf-8')
    (ROOT/'docs/index.html').write_text(template.replace('__FACTS_JSON__',json.dumps(facts,separators=(',',':'))),encoding='utf-8')
    print(f'Published {len(facts):,} runs to docs/index.html')


if __name__ == '__main__':
    main()

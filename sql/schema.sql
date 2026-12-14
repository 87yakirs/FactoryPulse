CREATE TABLE IF NOT EXISTS production_run (
    run_id INTEGER PRIMARY KEY,
    run_date TEXT NOT NULL,
    line TEXT NOT NULL,
    shift TEXT NOT NULL CHECK(shift IN ('Morning','Evening','Night')),
    product TEXT NOT NULL,
    planned_minutes INTEGER NOT NULL CHECK(planned_minutes > 0),
    downtime_minutes INTEGER NOT NULL CHECK(downtime_minutes BETWEEN 0 AND planned_minutes),
    units INTEGER NOT NULL CHECK(units > 0),
    first_pass INTEGER NOT NULL CHECK(first_pass BETWEEN 0 AND units),
    scrap INTEGER NOT NULL CHECK(scrap BETWEEN 0 AND units - first_pass),
    defect_wiring INTEGER NOT NULL CHECK(defect_wiring >= 0),
    defect_calibration INTEGER NOT NULL CHECK(defect_calibration >= 0),
    defect_component INTEGER NOT NULL CHECK(defect_component >= 0),
    defect_other INTEGER NOT NULL CHECK(defect_other >= 0),
    CHECK(defect_wiring + defect_calibration + defect_component + defect_other = units - first_pass),
    UNIQUE(run_date,line,shift)
);
CREATE INDEX IF NOT EXISTS idx_run_date_line ON production_run(run_date,line);

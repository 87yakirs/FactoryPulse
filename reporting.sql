-- Additive facts: aggregate counts before calculating ratios.
CREATE VIEW IF NOT EXISTS quality_facts AS
SELECT run_date, line, shift, product,
       SUM(units) AS units, SUM(first_pass) AS first_pass,
       SUM(scrap) AS scrap, SUM(planned_minutes) AS planned,
       SUM(downtime_minutes) AS downtime,
       SUM(defect_wiring) AS wiring, SUM(defect_calibration) AS calibration,
       SUM(defect_component) AS component, SUM(defect_other) AS other
FROM production_run
GROUP BY run_date, line, shift, product;

CREATE VIEW IF NOT EXISTS line_kpis AS
SELECT line, SUM(units) AS units,
       ROUND(100.0 * SUM(first_pass) / NULLIF(SUM(units),0),2) AS first_pass_yield_pct,
       ROUND(100.0 * SUM(scrap) / NULLIF(SUM(units),0),2) AS scrap_pct,
       ROUND(100.0 * SUM(downtime_minutes) / NULLIF(SUM(planned_minutes),0),2) AS downtime_pct
FROM production_run GROUP BY line;

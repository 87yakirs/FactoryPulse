-- 1. Rank production lines by weighted first-pass yield.
SELECT * FROM line_kpis ORDER BY first_pass_yield_pct;

-- 2. Compare the simulated deterioration in Line C before/after May 1.
SELECT CASE WHEN run_date < '2026-05-01' THEN 'Before' ELSE 'After' END AS period,
       SUM(units) AS units,
       ROUND(100.0 * SUM(first_pass) / SUM(units), 2) AS fpy_pct,
       ROUND(100.0 * SUM(downtime_minutes) / SUM(planned_minutes), 2) AS downtime_pct
FROM production_run WHERE line = 'Line C' GROUP BY period;

-- 3. Rank defect categories for Line C, May onwards, using a CTE.
WITH defect_counts AS (
  SELECT SUM(defect_wiring) AS wiring, SUM(defect_calibration) AS calibration,
         SUM(defect_component) AS component, SUM(defect_other) AS other
  FROM production_run WHERE line = 'Line C' AND run_date >= '2026-05-01'
), categories AS (
  SELECT 'Wiring' AS category, wiring AS failures FROM defect_counts
  UNION ALL SELECT 'Calibration', calibration FROM defect_counts
  UNION ALL SELECT 'Component', component FROM defect_counts
  UNION ALL SELECT 'Other', other FROM defect_counts
)
SELECT category, failures, ROUND(100.0 * failures / NULLIF(SUM(failures) OVER (),0),2) AS share_pct
FROM categories ORDER BY failures DESC;

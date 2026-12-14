# FactoryPulse | Quality Intelligence

**An end-to-end manufacturing analytics portfolio demo** using Python, SQLite, SQL and an interactive browser dashboard. The business question: *Which production line should a quality team investigate first, and what signals support that decision?*

![FactoryPulse dashboard](docs/dashboard-preview.png)

## Explore the dashboard

Open `docs/index.html` in a browser. No installation, external CDN, account or backend is required for the demo. Filter by date, production line, shift and product; the KPIs, trend, scorecard and investigation summary update together. Export the selected observations as CSV.

The `docs` directory can also be published with GitHub Pages (Settings → Pages → Deploy from a branch → main → /docs). No live deployment is included in this starter.

## Business case and findings

The reproducible synthetic dataset covers 180 days, four production lines and three shifts per day: **2,160 production runs and 377,218 tested units**.

| KPI | Demo result |
|---|---:|
| First-pass yield | 95.02% |
| Scrap rate | 1.18% |
| Downtime rate | 6.86% |
| Lowest-yield line | Line C (93.24%) |

The simulated Line C process changes on May 1. Its first-pass yield decreases from 94.71% to 90.11%, while downtime rises from 6.80% to 13.27%. A quality team could prioritize reviewing wiring defects, maintenance logs and shift-level observations, then test potential causes. This is an illustrative pattern deliberately introduced by the generator, not a discovery about an actual factory.

## Architecture

```mermaid
flowchart LR
    A[Python synthetic data generator] --> B[CSV dataset]
    A --> C[(SQLite database)]
    C --> D[SQL quality facts and KPI views]
    D --> E[Python HTML publishing pipeline]
    E --> F[Interactive dashboard]
    F --> G[Filtered CSV export]
```

- **Python:** reproducible generation, database loading, JSON/HTML publishing and unit tests.
- **SQL / SQLite:** schema constraints, unique keys, indexing, grouping, weighted KPI views, CTE and window-function example queries.
- **HTML / CSS / JavaScript:** responsive interface, SVG trend chart, client-side filtering and export.
- **Quality engineering:** denominator checks, reproducibility, data validation and automated tests.

## Reproduce locally

Requires Python 3.10+; the pipeline uses only the standard library.

```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```

The first command writes `data/production_runs.csv`, a local SQLite database (`data/factory.db`) and the generated dashboard (`docs/index.html`). The database is excluded from version control because it can be recreated. The second command runs five automated tests. The included GitHub Actions workflow runs the tests and checks generated files for unexpected differences when enabled on GitHub.

Run `sql/investigation.sql` against `data/factory.db` with a SQLite client to reproduce the line ranking, before/after comparison and defect category analysis.

## Data model and metric definitions

One row represents one simulated production run per day, line and shift. `units` is the number tested; `first_pass` is the number passing the first test; `scrap` is the number of failed units scrapped. Each first-pass failure is assigned one primary defect category. Planned time is 480 minutes per run. The 96% yield target is illustrative.

- First-pass yield = total first-pass units / total units tested × 100.
- Scrap rate = total scrapped units / total units tested × 100.
- Downtime rate = total downtime minutes / total planned minutes × 100.

Ratios are weighted by their denominators, not averages of row-level percentages. Empty selections show no ratio. The project does not calculate OEE because ideal cycle time and other necessary inputs are absent.

## Repository structure

```text
src/pipeline.py                 Generation, SQL loading and publishing
src/dashboard.template.html    Dashboard source
sql/schema.sql                 Database schema and integrity constraints
sql/reporting.sql              SQL reporting views
sql/investigation.sql          Example business investigation queries
data/production_runs.csv       Reproducible synthetic data
docs/index.html                Standalone generated dashboard
docs/dashboard-preview.png     Dashboard screenshot
tests/test_pipeline.py         Automated tests
.github/workflows/tests.yml    CI configuration
```

## Scope and authorship

This is an AI-assisted portfolio starter generated with ChatGPT for learning and further development. It is not production software or an independently completed work project. All records are fictional; no employer information, personal data or confidential industrial data is used. The dashboard runs client-side over a fixed generated dataset; it does not connect to a live factory or offer predictive maintenance. Before presenting it in an interview, review the code, reproduce the analysis and implement a personal extension that you can explain and demonstrate.

Suggested next extension: add a SQL query that compares night-shift yield before and after the simulated incident, validate it against the dashboard, and document the findings and limitations.

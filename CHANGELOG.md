# Changelog

All notable changes to Practilizate are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
semantic versioning.

## [1.0.0] - 2026-11-30

### Added

- Analytics SQL layer in `sql/analytics/`: company ranking, salary percentiles,
  weekly rolling average, skill demand, duplicate audit, quality by company,
  status share, ranking function, audit trigger, materialized views, and an
  `EXPLAIN (ANALYZE, BUFFERS)` benchmark.
- `scripts/run_sql_analytics.py` with reproducible results in
  `docs/sql-analytics.md` and `artifacts/analytics/`.
- `scripts/run_market_analysis.py`: descriptive statistics, bootstrap interval,
  Mann-Whitney/Kruskal-Wallis tests, chi-square/Cramér's V, company
  concentration, IQR outliers, and a weekly forecast with backtesting.
- Executed notebook `notebooks/03_market_analysis.ipynb` and
  `docs/insights.md`.
- Excel analytics panel `data/processed/practilizate_analitica.xlsm`: 13 sheets,
  3 pivot tables, 3 charts, 3 slicers, 2 Power Query queries, and the embedded
  `ModPractilizate` VBA module.
- `scripts/verify_excel_panel.py` and `artifacts/analytics/excel_panel.json`.
- Power BI date table `Calendario` with `dataCategory: Time`, active/inactive
  relationships, 34 DAX measures, drillthrough page, bookmarks, and a
  performance page.
- `scripts/build_reports.py`, `docs/informe-practilizate.docx`, and
  `docs/practilizate-demo.pptx`.
- `scripts/package_release.py` to build a portable release bundle with checksums.
- Process documentation: `AGENTS.md`, `CODESTYLE.md`, `SPECS.md`, and
  `ROADMAP.md`.

### Changed

- Nomenclature: deliverables are named by what they do (panel, analytics SQL,
  DAX, statistical analysis), without level labels.
- README ES/EN updated to v1.0.0 with the new artifacts and evidence.
- Power BI report expanded from 6 to 8 pages and from 8 to 15 analytics
  measures (34 measures in the model).

### Fixed

- Drillthrough page binding now uses a page filter and `boundFilter`, so the
  relationship survives a Power BI Desktop save.
- Calendar calculated table uses `SELECTCOLUMNS` so relationships do not fail
  with an invalid column ID.
- Excel slicers are created through COM with explicit placement; VBA access is
  enabled temporarily and restored after the build.

### Metrics

| Metric | Value |
|---|---:|
| Offers | 389 |
| Companies | 83 |
| Careers | 65 |
| Skills | 24 |
| Quality score | 97.7% |
| Offers with salary | 156 |
| Median salary | S/ 1,230 |
| Top-10 company share | 58.4% |
| E2E tests | 21 passed |
| SQL benchmark | 31.2 ms → 0.08 ms |

### Validation

- `pytest tests/e2e` passes against PostgreSQL 17.
- Power BI Desktop opens `powerbi/practilizate.pbip`, refreshes the CSV, and
  renders the dashboard.
- `ruff format --check .` and `ruff check .` pass.

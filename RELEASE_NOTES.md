# Practilizate v1.0.0 — release notes

**Fecha:** 2026-11-30  
**Snapshot de referencia:** `live-20261029`  
**Fuente:** avisos públicos de [practicas.pe](https://www.practicas.pe/)

Practilizate v1.0.0 es un observatorio reproducible de prácticas
preprofesionales del Perú. Convierte avisos públicos en un modelo estrella de
PostgreSQL y en un conjunto de artefactos que se pueden abrir sin servidor.

## Artefactos

| Artefacto | Ruta | Contenido |
|---|---|---|
| Pipeline | `src/practilizate/` | ingest, normalize, quality, load, export |
| Modelo estrella | `sql/schema.sql` | dimensiones, fact, puentes, vista |
| SQL analítico | `sql/analytics/` | vistas, función, trigger, materialized views, benchmark |
| Excel base (live) | `data/processed/practilizate.xlsx` | 8 hojas, generado por el pipeline |
| Panel Excel (live) | `data/processed/practilizate_analitica.xlsm` | 13 hojas, 3 pivots, 3 slicers, 2 queries, VBA |
| Muestra sintética | `dist/.../artifacts/practilizate-synthetic.*` | HTML, XLSX, XLSM y CSV desde fixtures |
| Power BI | `powerbi/practilizate.pbip` | 8 páginas, 34 medidas, fecha, RLS, drillthrough, bookmarks |
| HTML | `data/processed/practilizate.html` | reporte autocontenido bilingüe |
| SQL results | `docs/sql-analytics.md` | consultas, tiempos y benchmark |
| Statistical findings | `docs/insights.md` | hallazgos, pruebas y límites |
| Word | `docs/informe-practilizate.docx` | informe con figuras y tablas |
| PowerPoint | `docs/practilizate-demo.pptx` | deck de 11 slides con notas |
| E2E | `artifacts/e2e/` | artefactos sintéticos con checksums |
| Release bundle | `dist/practilizate-v1.0.0/` | muestra sintética + documentación + PBIP + `MANIFEST.sha256` |

## Resultados del snapshot

| Métrica | Valor |
|---|---:|
| Ofertas | 389 |
| Empresas | 83 |
| Carreras | 65 |
| Habilidades | 24 |
| Calidad media | 97.7% |
| Ofertas con subvención | 156 |
| Subvención mediana | S/ 1,230 |
| Top 10 empresas | 58.4% de las ofertas |
| Benchmark SQL | 31.2 ms → 0.08 ms (389k filas) |

## Cómo reproducirlo

```powershell
docker compose up -d db
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev,analytics,excel]"

python -m practilizate run --source fixtures --as-of 2026-10-29
pytest tests/e2e

python scripts/run_sql_analytics.py
python scripts/run_market_analysis.py
python scripts/build_excel_panel.py
python scripts/verify_excel_panel.py
python scripts/build_reports.py
python scripts/package_release.py
```

Power BI requiere abrir `powerbi/practilizate.pbip` en Power BI Desktop y
actualizar el modelo; el parámetro `DataFolder` debe apuntar a
`data/processed/`.

## Limitaciones

- El análisis usa un solo snapshot; no hay serie histórica ni estacionalidad.
- La subvención faltante no es aleatoria; las comparaciones con y sin monto
  pueden estar sesgadas.
- Una oferta puede pertenecer a varias carreras y habilidades; las pruebas de
  asociación son exploratorias.
- El pronóstico semanal es una referencia lineal con backtesting de cuatro
  semanas, no un modelo de producción.
- Los avisos son datos públicos de terceros; no se verifica su veracidad.
- El benchmark de índice usa una tabla temporal replicada; no modifica el
  modelo.
- Los artefactos live no se publican en Git. El release bundle incluye una
  muestra sintética generada desde `data/fixtures/`, no el snapshot live.

## Licencia y atribución

Código MIT. Los datos derivados no están cubiertos por la licencia MIT.
Practilizate no está afiliado a practicas.pe. Consulta `DATA_SOURCES.md` y
`NOTICE.md`.

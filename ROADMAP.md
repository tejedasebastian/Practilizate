# ROADMAP.md — Practilizate

**Versión actual:** v1.0.0  
**Versión objetivo:** v1.0.0  
**Última actualización:** 2026-11-30

Este roadmap es ejecutable: cada checkpoint tiene entregable, criterio de
aceptación y evidencia. No se marca un checkpoint si el E2E no pasa.

---

## Fase 0 — Base del proyecto

**Estado:** ✅ completada

- [x] Estructura `src/practilizate`, tests, `pyproject.toml`, `ruff`, `pytest`.
- [x] `docker-compose.yml` con PostgreSQL 17 en 5433.
- [x] `.env.example` y configuración con `pydantic-settings`.
- [x] Logging estructurado y CLI con `argparse`.
- [x] `README.es.md` y `README.md`.
- [x] `DATA_SOURCES.md`, `NOTICE.md`, `LICENSE`.

**Evidencia:** repo reproducible, `python -m practilizate --help`, Docker.

---

## Fase 1 — Ingesta y normalización

**Estado:** ✅ completada

- [x] Descubrimiento de carreras y listados.
- [x] Fetch de detalles con caché, rate limit y reintentos.
- [x] Fixtures deterministas.
- [x] Parsing de título, empresa, ubicación, modalidad, asistencia, sueldo,
      fechas y requisitos.
- [x] Normalización de empresa, texto, carreras y habilidades.
- [x] Deduplicación por URL y hash.
- [x] Cálculo de `status` con `as_of`.
- [x] `IngestStats` y `run_manifest.json`.

**Evidencia:** `python -m practilizate run --source fixtures`.

---

## Fase 2 — Calidad de datos

**Estado:** ✅ completada

- [x] 17 reglas R01–R17.
- [x] Severidades: críticas R02, R03, R13, R16, R17.
- [x] Score por oferta y `overall_score`.
- [x] `quality_report.json`, `quality_rules.csv`.
- [x] `--strict` para fallar por reglas no críticas.
- [x] Reporte visible en Excel y HTML.
- [x] Snapshot live con 97.7% y 0 reglas críticas.

**Evidencia:** `quality_report.json`, hoja `Calidad`, `docs/assets/quality-report.png`.

---

## Fase 3 — Modelo estrella PostgreSQL

**Estado:** ✅ completada

- [x] `dim_fecha`, `dim_empresa`, `dim_ubicacion`, `dim_carrera`,
      `dim_habilidad`, `dim_modalidad`, `dim_asistencia`.
- [x] `fact_ofertas` con índices.
- [x] `bridge_oferta_carrera`, `bridge_oferta_habilidad`.
- [x] `v_dashboard_ofertas`.
- [x] Carga idempotente con transacciones y `ON CONFLICT`.
- [x] `practilizate_meta.schema_version`.

**Evidencia:** `database_load.json`, consultas a `v_dashboard_ofertas`.

---

## Fase 4 — Exportaciones base

**Estado:** ✅ completada

- [x] `dashboard_dataset.csv`.
- [x] `offer_careers.csv`, `offer_skills.csv`, `quality_rules.csv`,
      `run_metadata.csv`, `dim_idioma.csv`, `dim_estado.csv`.
- [x] `practilizate.xlsx` con 8 hojas.
- [x] `practilizate.html` autocontenido, búsqueda, filtros y toggle ES/EN.
- [x] Checksums y manifiesto.

**Evidencia:** `practilizate.xlsx`, `practilizate.html`, `checksums.sha256`.

---

## Fase 5 — Power BI base

**Estado:** ✅ completada

- [x] `practilizate.pbip` + `practilizate.Report` + `practilizate.SemanticModel`.
- [x] 6 páginas: resumen, habilidades, empresas/subvenciones, vencimientos,
      calidad, guía bilingüe.
- [x] Toggle ES/EN con tabla `Idioma` y medidas `SWITCH`.
- [x] Texto alternativo, colores accesibles, pie de fuente.
- [x] Parámetro `DataFolder` y CSV portables.
- [x] Capturas en `docs/assets/dashboard-es.png` y `dashboard-en.png`.

**Evidencia:** `powerbi/practilizate.pbip`, capturas.

---

## Fase 6 — E2E, CI y documentación base

**Estado:** ✅ completada

- [x] E2E medio-difícil con fixtures.
- [x] PostgreSQL desechable.
- [x] Artefactos en `artifacts/e2e/` y checksums.
- [x] CI en GitHub Actions.
- [x] README bilingüe.
- [x] Snapshot live `live-20261029` y métricas publicadas.

**Evidencia:** `pytest tests/e2e`, CI verde, release notes.

---

## Fase 7 — Excel con tablas dinámicas

**Estado:** ✅ completada

- [x] `Skills_Long` y `Carreras_Long`.
- [x] `Dashboard` con 5 KPI.
- [x] 3 tablas dinámicas: `PT_Empresas`, `PT_Estado`, `PT_Skills`.
- [x] 3 gráficos en `Graficos`.
- [x] Power Query `Ofertas_PQ` y `Skills_PQ`.
- [x] Módulo VBA `excel/vba/ModPractilizate.bas`.
- [x] Script `scripts/build_excel_panel.py`.
- [x] Documento `docs/excel-powerbi.md`.
- [x] 3 slicers automáticos en `Segmentaciones`.
- [x] VBA embebido en el `.xlsm` (15 componentes VBA).
- [x] Captura `docs/assets/excel-dashboard.png`.
- [x] Check reproducible en `artifacts/analytics/excel_panel.json`
      (13 hojas, 3 pivots, 2 queries, 3 slicers, 3 gráficos, VBA).

**Evidencia:** `sheets=13 pivots=3 queries=2 slicers=3 charts=3 vba=True`.

**Criterio de aceptación:** el `.xlsm` se regenera desde el `.xlsx` sin modificar
el original, abre en Excel y contiene pivots, gráficos, queries y macros
importables.

---

## Fase 8 — Power BI con DAX

**Estado:** ✅ completada

- [x] 15 medidas DAX en carpeta `Analitica`:
      `RANKX`, `MEDIAN`, `PERCENTILE.INC`, `DIVIDE`, `TOPN`, `TOTALYTD`,
      `DATEADD`, `DATESINPERIOD`, `DATESYTD`, `USERELATIONSHIP`.
- [x] Rol RLS `SoloVigentes` con filtro `[status] = "active"`.
- [x] Modelo validado y actualizado sin errores en Power BI Desktop
      (34 medidas, 10 tablas con auto-fecha, 6 relaciones).
- [x] Tabla `Calendario` marcada como tabla de fechas (`dataCategory: Time`).
- [x] Relaciones activa/inactiva con `published_at` y `deadline_at`.
- [x] Medidas de time intelligence (YTD, MoM, rolling 3M).
- [x] Página de drillthrough `Detalle por empresa` con filtro enlazado.
- [x] Bookmarks `Resumen ejecutivo` y `Rendimiento`.
- [x] Página `Rendimiento` con el benchmark de SQL.
- [x] Captura `docs/assets/dashboard-es.png` del reporte actualizado.

**Evidencia:** el PBIP abre en Power BI Desktop, renderiza 389 ofertas y el
dashboard muestra 97.7% de calidad.

**Criterio de aceptación:** el modelo abre en Power BI Desktop, las medidas
calculan, el rol RLS filtra y el reporte usa al menos 3 medidas DAX.

---

## Fase 9 — SQL analítico

**Estado:** ✅ completada

- [x] `sql/analytics/01_analytics_queries.sql` con CTEs y window functions.
- [x] Ranking de empresas, mediana, percentiles y media móvil.
- [x] `02_procedures.sql` con función/procedimiento de ranking.
- [x] `03_triggers_audit.sql` con trigger de auditoría.
- [x] `04_materialized_view.sql` con `mv_company_metrics` y
      `mv_dashboard_ofertas`.
- [x] `05_performance.sql` con `EXPLAIN (ANALYZE, BUFFERS)` antes/después.
- [x] Runner `scripts/run_sql_analytics.py` y tests E2E.
- [x] Documento `docs/sql-analytics.md` con resultados y tiempos.

**Evidencia:** 6 tests SQL pasan; benchmark 31.2 ms → 0.08 ms en 389,000 filas.

**Criterio de aceptación:** las consultas corren contra el snapshot, devuelven
resultados esperados y el benchmark muestra una mejora medible o una decisión
justificada.

---

## Fase 10 — Análisis estadístico

**Estado:** ✅ completada

- [x] Notebook `notebooks/03_market_analysis.ipynb` ejecutada.
- [x] Estadística descriptiva e intervalos bootstrap.
- [x] Prueba de hipótesis (Mann-Whitney y Kruskal-Wallis).
- [x] Chi-cuadrado (habilidades vs. carrera).
- [x] Segmentación de ofertas/empresas.
- [x] Pronóstico de ofertas con backtesting.
- [x] Detección de outliers (IQR).
- [x] `docs/insights.md` con hallazgos y limitaciones.

**Evidencia:** `docs/insights.md`, `artifacts/analytics/insights.json` y 5
figuras PNG; la notebook se ejecuta de punta a punta.

**Criterio de aceptación:** el notebook corre de punta a punta con el snapshot,
produce un artefacto (HTML/PNG) y las conclusiones no confunden correlación con
causalidad.

---

## Fase 11 — Word y PowerPoint

**Estado:** ✅ completada

- [x] `docs/informe-practilizate.docx` con índice, estilos, tablas, gráficos,
      encabezado/pie y numeración.
- [x] `docs/practilizate-demo.pptx` con master, gráficos, notas del orador y
      conclusiones.
- [x] Generación reproducible con `scripts/build_reports.py`.
- [x] Verificación en `artifacts/analytics/office_check.json`
      (3 tablas, 4 figuras, 11 slides, 11 notas).

**Evidencia:** ambos archivos se abren con `python-docx` y `python-pptx`; los
números provienen de `insights.json` y `sql_analytics.json`.

**Criterio de aceptación:** ambos archivos abren, usan cifras reales del snapshot
y se pueden presentar en una entrevista sin edición manual.

---

## Fase 12 — Release v1.0.0

**Estado:** ✅ completada

- [x] Todos los checkpoints anteriores marcados.
- [x] `pyproject.toml` y `__init__.py` en `1.0.0`.
- [x] `CHANGELOG.md` con cambios y métricas.
- [x] `RELEASE_NOTES.md` con artefactos y limitaciones.
- [x] README ES/EN actualizados con capturas finales.
- [x] `SPECS`, `ROADMAP`, `CODESTYLE`, `AGENTS` revisados.
- [x] E2E desde cero con PostgreSQL limpio (21 tests).
- [x] CI configurado con PostgreSQL 17, ruff y `pytest tests/e2e`.
- [x] Bundle local `dist/practilizate-v1.0.0.zip` con muestra sintética
      (`.xlsx`, `.xlsm`, `.html`, `.csv`), PBIP y `MANIFEST.sha256`.
- [x] Tag local `v1.0.0`.
- [x] Demo de 8 minutos en `docs/demo.md`.

**Criterio de aceptación:** una persona externa clona el repo, sigue el README y
reproduce el pipeline y los artefactos sin ayuda del autor.

---

## Fase 13 — Backlog v1.1 (no ahora)

- [ ] Cobertura nacional/multi-ciudad.
- [ ] Prácticas profesionales además de preprofesionales.
- [ ] Léxico de habilidades ampliado (>60).
- [ ] Publicación en Power BI Service/Fabric.
- [ ] Orquestación programada (cron/Task Scheduler).
- [ ] Monitoreo y alertas de calidad.
- [ ] API de solo lectura para el dashboard.
- [ ] Comparación de snapshots en el tiempo.
- [ ] Modelo de pronóstico más robusto.
- [ ] Traducción completa del HTML.

No iniciar v1.1 hasta cerrar v1.0.0.

---

## Definición de terminado

### Checkpoint

- [x] E2E del checkpoint pasa.
- [x] Artefacto reproducible y con checksum.
- [x] `ROADMAP.md` actualizado.
- [x] `README` actualizado si cambió algo visible.
- [x] `ruff format` y `ruff check` pasan.
- [x] Sin PII, secretos ni datos crudos.
- [x] Commit hecho.

### Proyecto v1.0.0

- [x] Todas las fases 0–12 completadas.
- [x] E2E medio-difícil desde cero.
- [x] Snapshot live sin reglas críticas.
- [x] Excel base y panel abren.
- [x] Power BI con medidas DAX, fecha, drillthrough, bookmarks y RLS.
- [x] SQL analítico y análisis documentados.
- [x] Word/PPT listos.
- [x] Release con artefactos y checksums.
- [x] Documentación completa y honesta.

---

## Reglas de avance

1. No se avanza con tests rojos.
2. No se marca un checkbox sin evidencia.
3. No se modifica un fixture para hacer pasar un test.
4. No se commitean artefactos generados ni datos live.
5. No se prometen métricas que no se puedan reproducir.
6. Si una fase depende de una herramienta no disponible (Excel/Power BI), se
   documenta la limitación y se deja el paso manual reproducible.

---

## Riesgos y dependencias

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Cambio de HTML de practicas.pe | Alto | Fixtures + tests + parsing tolerante |
| Rate limit/bloqueo | Medio | Caché, backoff, límite |
| PostgreSQL no disponible | Medio | Docker compose + healthcheck |
| Excel COM/VBA no confiable | Medio | `.bas` manual + documentación |
| TMDL corrupto | Alto | Backup + recarga + tests |
| Scope creep | Alto | v1.0 cerrado a Lima/preprofesional |
| Métricas no reproducibles | Alto | `as_of`, fixtures, checksums |

---

## Evidencia actual

- `README.es.md` / `README.md`
- `docs/assets/dashboard-es.png`, `dashboard-en.png`
- `docs/assets/excel-summary.png`, `quality-report.png`, `html-report.png`
- `artifacts/e2e/` (generado)
- `data/processed/practilizate.xlsx`, `practilizate.html`
- `data/processed/practilizate_analitica.xlsm` (generado, ignorado en Git)
- `powerbi/practilizate.pbip`
- `docs/excel-powerbi.md`
- `docs/sql-analytics.md`
- `docs/insights.md`
- `docs/informe-practilizate.docx`, `docs/practilizate-demo.pptx`
- `artifacts/analytics/excel_panel.json`, `insights.json`, `sql_analytics.json`, `office_check.json`
- `dist/practilizate-v1.0.0.zip` y `MANIFEST.sha256`

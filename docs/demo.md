# Demo de 8 minutos

Guion para presentar Practilizate en una entrevista o revisión técnica. Todas
las cifras provienen del snapshot `live-20261029`; no se inventan métricas.

## 1. Problema (1 min)

- Un estudiante revisa decenas de avisos sin una vista comparable.
- Los centros de empleabilidad no tienen un panorama estructurado.
- Practilizate responde: habilidades, empresas, subvenciones, vencimientos y
  calidad de la publicación.

## 2. Pipeline (1.5 min)

Abre `README.es.md` y muestra el diagrama:

```text
ingest → normalize → quality → load → export
```

- `ingest` usa caché, rate limit y fixtures deterministas.
- `quality` aplica 17 reglas; R02, R03, R13, R16 y R17 son críticas.
- `load` crea el modelo estrella en PostgreSQL.
- `export` produce CSV, Excel, HTML y datasets de Power BI.

## 3. Calidad y snapshot (1 min)

- 389 ofertas, 83 empresas, 65 carreras, 24 habilidades.
- 97.7% de calidad y cero reglas críticas.
- 330 ofertas por vencer, 30 vigentes y 29 vencidas.
- Muestra `docs/assets/quality-report.png` o la hoja `Calidad`.

## 4. Excel (1.5 min)

Abre `data/processed/practilizate_analitica.xlsm`:

- `Dashboard` con 5 KPI y 3 tablas dinámicas.
- `Segmentaciones` con 3 slicers conectados.
- `Graficos` con 3 visualizaciones.
- `Alt + F11` para mostrar el módulo `ModPractilizate`.
- `Alt + F8` para ejecutar `RefrescarTodo` o `ExportarDashboardPDF`.

## 5. Power BI (2 min)

Abre `powerbi/practilizate.pbip`:

- 8 páginas, toggle ES/EN y botón `Limpiar filtros`.
- Modelo con `Calendario`, 34 medidas, RLS `SoloVigentes`.
- Clic derecho en una empresa → `Detalle por empresa` (drillthrough).
- Bookmark `Rendimiento` con el benchmark SQL.

## 6. SQL y estadística (1 min)

```powershell
python scripts/run_sql_analytics.py
python scripts/run_market_analysis.py
```

- `docs/sql-analytics.md`: ranking, percentiles, media móvil, duplicados y
  benchmark 31.2 ms → 0.08 ms.
- `docs/insights.md`: mediana S/ 1,230, Gini 0.63, top 10 = 58.4%, pronóstico
  con MAE y límites explícitos.

## 7. Cierre (1 min)

- `docs/informe-practilizate.docx` y `docs/practilizate-demo.pptx` listos para
  entregar.
- E2E reproducible: `pytest tests/e2e` (21 tests).
- Release bundle con checksums: `dist/practilizate-v1.0.0/`.

## Preguntas que debes poder responder

- ¿Por qué mediana y no promedio? Por la cola derecha y la subvención
  estandarizada en S/ 1,230.
- ¿Por qué el top 10 concentra 58.4%? Pocas empresas publican muchas
  convocatorias; el Gini de 0.63 lo resume.
- ¿Qué no puedes concluir? Causalidad, estacionalidad ni validez de cada aviso.
- ¿Qué harías con más datos? Serie histórica, panel por carrera y un modelo de
  pronóstico con validación temporal.

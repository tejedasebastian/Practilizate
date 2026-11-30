# Practilizate

**Observatorio de prácticas preprofesionales del Perú.**

Practilizate convierte avisos públicos de prácticas en un producto de datos reproducible: un modelo estrella validado en PostgreSQL, un dashboard en Power BI, un libro Excel, un reporte HTML portátil y un informe de calidad de datos.

> **Estado:** v1.0.0 con snapshot live (`live-20261029`). El repositorio incluye el pipeline, el modelo estrella, el panel Excel, el reporte Power BI de 8 páginas, el SQL analítico, el informe Word, el deck PowerPoint, el reporte HTML y los artefactos E2E. Los entregables live se generan en cada ejecución y **no** se versionan; el [release v1.0.0](https://github.com/tejedasebastian/Practilizate/releases/tag/v1.0.0) adjunta una muestra sintética generada desde los fixtures.
> **English:** [README.md](README.md)

## Por qué Practilizate

Los estudiantes postulan sin datos comparables sobre sueldos, empresas, habilidades requeridas o fechas límite. Los centros de empleabilidad tampoco tienen una vista estructurada y actualizada del mercado.

Practilizate responde:

- ¿Qué habilidades se piden más por carrera y distrito?
- ¿Qué empresas publican más ofertas?
- ¿Qué rangos de subvención aparecen por rol y carrera?
- ¿Qué ofertas están por vencer?
- ¿Qué tan completa y confiable es la información publicada?

El análisis inicial de 73 ofertas era solo de Ingeniería de Sistemas en Lima. El producto está diseñado para **todas las carreras**.

## Qué incluye

- Ingesta multi-carrera desde practicas.pe.
- Normalización de empresa, ubicación, sueldo, fechas, carreras y habilidades.
- Reglas de calidad con informe visible.
- Modelo estrella en PostgreSQL con tablas puente de carrera y habilidad.
- Reporte Power BI con toggle español/inglés.
- Libro Excel en español.
- Reporte HTML offline con búsqueda, filtros y toggle español/inglés.
- Test E2E repetible con artefacto y manifiesto.
- Documentación bilingüe.

## Documentación

- [SPECS.md](SPECS.md): alcance, modelo de datos, reglas de calidad y criterios de
  aceptación.
- [ROADMAP.md](ROADMAP.md): fases, checkpoints y definición de terminado.
- [CODESTYLE.md](CODESTYLE.md): estilo de Python, SQL, Excel, Power BI y tests.
- [AGENTS.md](AGENTS.md): proceso de trabajo para agentes y reglas de calidad.
- [docs/excel-powerbi.md](docs/excel-powerbi.md): panel de Excel y modelo Power BI.
- [docs/sql-analytics.md](docs/sql-analytics.md): consultas, benchmark y resultados.
- [docs/insights.md](docs/insights.md): hallazgos estadísticos y limitaciones.
- [docs/informe-practilizate.docx](docs/informe-practilizate.docx): informe Word.
- [docs/practilizate-demo.pptx](docs/practilizate-demo.pptx): deck PowerPoint.
- [docs/demo.md](docs/demo.md): guion de demo de 8 minutos.
- [CHANGELOG.md](CHANGELOG.md) y [RELEASE_NOTES.md](RELEASE_NOTES.md): release v1.0.0.

## Arquitectura

```text
practicas.pe
    |
    v
[ingest] caché + rate limit
    |
    v
[normalize] ofertas canónicas
    |
    v
[quality] reglas + informe
    |
    v
[load] modelo estrella PostgreSQL
    |
    +--> [export] dashboard_dataset.csv
    +--> [export] practilizate.xlsx
    +--> [export] practilizate.html
    +--> [powerbi] practilizate.pbip
```

## Demo

![Dashboard en español](docs/assets/dashboard-es.png)

![Dashboard en inglés](docs/assets/dashboard-en.png)

![Resumen ejecutivo en Excel](docs/assets/excel-summary.png)

![Panel analítico en Excel](docs/assets/excel-dashboard.png)

![Informe de calidad de datos](docs/assets/quality-report.png)

![Reporte HTML portátil](docs/assets/html-report.png)

- Dashboard en español: `docs/assets/dashboard-es.png`
- Dashboard en inglés: `docs/assets/dashboard-en.png`
- Resumen Excel: `docs/assets/excel-summary.png`
- Panel analítico en Excel: `docs/assets/excel-dashboard.png`
- Informe de calidad: `docs/assets/quality-report.png`
- Reporte HTML portátil (vista agregada): `docs/assets/html-report.png`

¿Quieres los archivos reales? Descarga la muestra sintética del
[release v1.0.0](https://github.com/tejedasebastian/Practilizate/releases/tag/v1.0.0):

- `practilizate-synthetic.html` — reporte autocontenido.
- `practilizate-synthetic.xlsx` — libro Excel.
- `practilizate-panel-synthetic.xlsm` — panel con tablas dinámicas y macros.
- `dashboard_dataset-synthetic.csv` — dataset del dashboard.

La muestra se genera desde `data/fixtures/` con `--as-of 2026-10-29` y no
contiene datos live.

## Fuente y atribución

Los datos provienen de avisos públicos de [practicas.pe](https://www.practicas.pe/).

- Practilizate **no está afiliado** a practicas.pe.
- Se usan datos públicos con fines educativos y de investigación.
- Solo se publican datos agregados de la fuente live; la muestra del release es sintética. No se incluyen HTML crudo ni datos personales.
- El CSV, el Excel y el HTML live quedan fuera de Git (`data/processed/`); las
  capturas públicas y la muestra del release solo contienen datos agregados o
  sintéticos.
- El recolector respeta `robots.txt`, límites de tasa y caché.
- Ver [DATA_SOURCES.md](DATA_SOURCES.md) y [NOTICE.md](NOTICE.md).

## Inicio rápido

```powershell
git clone https://github.com/tejedasebastian/Practilizate.git
cd Practilizate
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
docker compose up -d db
Copy-Item .env.example .env
python -m practilizate run --source fixtures --as-of 2026-10-29
pytest tests/e2e
```

El modo `fixtures` es determinista y no llama al sitio en vivo.
Para el snapshot live:

```powershell
python -m practilizate run --source live --as-of 2026-10-29
```

Docker Compose publica PostgreSQL en el puerto **5433**; `.env.example` ya usa
ese puerto. La ingesta live usa caché, un límite de tasa configurable y el
filtro de carreras del sitio (65 carreras en la fecha del snapshot).

## Cómo usar Practilizate

**1. Revisar el resultado sin instalar nada**

Descarga la muestra sintética del
[release v1.0.0](https://github.com/tejedasebastian/Practilizate/releases/tag/v1.0.0)
y abre `practilizate-synthetic.html` en cualquier navegador: es un solo archivo
sin dependencias externas. Las capturas de `docs/assets/` muestran la vista
agregada. Para revisar la definición del reporte, abre
`powerbi/practilizate.pbip` en Power BI Desktop y guárdalo como `.pbix` si
necesitas un archivo único.

**2. Ejecutar el pipeline localmente**

Sigue el inicio rápido. El modo `fixtures` es determinista y sirve para
verificar la instalación. Usa `--source live` para avisos reales.

**3. Usar los entregables**

Una ejecución local escribe estos archivos en `data/processed/` (ignorado por
Git):

- `practilizate.html` — reporte portátil con búsqueda, filtros y toggle ES/EN.
- `practilizate.xlsx` — libro en español para estudiantes y centros de empleabilidad.
- `dashboard_dataset.csv` — snapshot para Power BI/analistas.

El repositorio en sí contiene:

- `powerbi/practilizate.pbip` — fuente del reporte bilingüe.
- Vista PostgreSQL `v_dashboard_ofertas` — análisis opcional en vivo (creada por `load`).

**4. Compartirlo en línea**

El reporte HTML es la forma más liviana de compartir el snapshot: envía un solo
archivo o súbelo a cualquier sitio estático; no necesita servidor, cuenta ni
conexión a internet. Para análisis interactivo, publica el PBIP en un workspace
de Power BI (requiere cuenta/licencia) o monta una aplicación sobre el
CSV/PostgreSQL. El repositorio público publica capturas y evidencia agregada;
el CSV, Excel y HTML live quedan locales.

**5. Automatizar una actualización**

Programa `python -m practilizate run --source live --as-of <fecha>` con Task
Scheduler o cron. El recolector usa caché y respeta el límite de tasa. El E2E
usa fixtures y nunca llama al sitio público.

## Power BI

Abre `powerbi/practilizate.pbip` en Power BI Desktop y guárdalo como `.pbix` si lo necesitas.

- El modelo usa `data/processed/dashboard_dataset.csv` y los CSV de soporte para que sea portable.
- El modelo lee el snapshot mediante el parámetro `DataFolder`. Su valor por defecto es la ruta relativa al repositorio `data\processed`; en Power BI Desktop configúralo con la ruta absoluta de tu clon antes de actualizar (el conector de archivos no resuelve rutas relativas de forma fiable).
- Las ocho páginas cubren resumen ejecutivo, habilidades, empresas y subvenciones, vencimientos, calidad, guía bilingüe, detalle por empresa (drillthrough) y rendimiento.
- El reporte incluye toggle ES/EN (tabla `Idioma` y medidas `SWITCH`), texto alternativo, colores accesibles, pie de fuente, bookmarks y botón `Limpiar filtros`.
- El modelo incluye 34 medidas DAX (15 en la carpeta `Analitica`, con `RANKX`, `MEDIAN`, `PERCENTILE.INC`, `TOPN`, `DIVIDE`, `TOTALYTD`, `DATEADD` y `DATESINPERIOD`), una tabla de fechas marcada como calendario y el rol RLS `SoloVigentes`.
- PostgreSQL queda como fuente opcional en vivo para analistas que prefieran SQL.
- Ver [docs/excel-powerbi.md](docs/excel-powerbi.md) para el panel y [docs/sql-analytics.md](docs/sql-analytics.md) para el SQL analítico.

## Excel

El libro se genera en `data/processed/practilizate.xlsx` e incluye:

- `Portada`
- `Datos`
- `Resumen`
- `Habilidades`
- `Empresas`
- `Calidad`
- `Diccionario`
- `Listas`

### Panel analítico

El script `scripts/build_excel_panel.py` genera
`data/processed/practilizate_analitica.xlsm` con:

- `Skills_Long` y `Carreras_Long` (tablas largas para análisis multivalor).
- 3 tablas dinámicas, 3 gráficos, 5 KPI cards y 3 segmentaciones.
- Consultas Power Query `Ofertas_PQ` y `Skills_PQ`.
- Módulo VBA embebido `ModPractilizate` para refrescar, exportar a PDF y
  filtrar; el fuente queda en `excel/vba/ModPractilizate.bas`.
- 13 hojas en total, sin modificar el `.xlsx` original.

```powershell
python scripts/build_excel_panel.py
```

Requiere Excel instalado. El `.xlsx` original no se modifica. Ver
[docs/excel-powerbi.md](docs/excel-powerbi.md).

## SQL, análisis y documentos

- `sql/analytics/` contiene vistas, función de ranking, trigger de auditoría,
  vistas materializadas y un benchmark con `EXPLAIN (ANALYZE, BUFFERS)`.
  Se ejecuta con `python scripts/run_sql_analytics.py` y deja resultados en
  `docs/sql-analytics.md` y `artifacts/analytics/`.
- `scripts/run_market_analysis.py` calcula estadística descriptiva, intervalos
  bootstrap, pruebas de asociación, concentración y un pronóstico semanal con
  backtesting. Genera `docs/insights.md`, figuras y la notebook
  `notebooks/03_market_analysis.ipynb`.
- `scripts/build_reports.py` genera el informe Word
  (`docs/informe-practilizate.docx`) y el deck PowerPoint
  (`docs/practilizate-demo.pptx`) usando las cifras del snapshot.
- Las figuras y verificaciones quedan en `artifacts/analytics/`.

## Reporte HTML portátil

Cada ejecución también escribe `data/processed/practilizate.html`:

- Un solo archivo autocontenido: CSS y JavaScript inline, sin CDN ni llamadas de red.
- Búsqueda por cargo, empresa, carrera o habilidad; filtros por carrera, estado y disponibilidad de subvención.
- Tarjetas KPI, barras de demanda por carrera y habilidad, y ofertas con vencimiento y subvención.
- Toggle español/inglés y diseño listo para imprimir o exportar a PDF.
- Sin texto de requisitos, correos ni teléfonos; solo campos públicos del aviso.
- Se regenera desde un run existente con `python -m practilizate export --format html`.

## Testing

- Solo E2E. Sin tests unitarios.
- El E2E ejecuta el pipeline completo contra una base PostgreSQL desechable.
- Usa un escenario **sintético** medio-difícil: ofertas multi-carrera, duplicados, sueldo faltante, fechas inválidas, outliers y campos faltantes.
- El snapshot live se valida aparte; CI no consulta el sitio público.
- Cada ejecución E2E escribe un artefacto sintético repetible en `artifacts/e2e/`:

```text
artifacts/e2e/
├─ run_manifest.json
├─ quality_report.json
├─ normalized_offers.json
├─ database_load.json
├─ export_report.json
├─ practilizate.xlsx
├─ practilizate.html
├─ dashboard_dataset.csv
├─ offer_careers.csv
├─ offer_skills.csv
├─ quality_rules.csv
├─ run_metadata.csv
├─ dim_idioma.csv
├─ dim_estado.csv
└─ checksums.sha256
```

`artifacts/e2e/` se genera y está en `.gitignore`; CI lo sube como artefacto de
workflow. El release v1.0.0 adjunta una muestra sintética más pequeña (HTML,
XLSX, CSV) generada desde los fixtures, no el snapshot live.

## Resultados

> Snapshot live `live-20261029` (`--source live --as-of 2026-10-29`), obtenido
> del sitio público con límite de 1 s. Los conteos son de un momento dado.

| Métrica | Valor |
|---|---|
| Ofertas procesadas | 389 |
| Empresas | 83 |
| Carreras | 65 |
| Habilidades | 24 |
| Calidad de datos | 97.7% |
| Ofertas que vencen en 7 días | 330 |
| Tiempo del pipeline | 530.6 s (~8.8 min, PostgreSQL incluido) |

El informe de calidad marca 3 reglas con advertencias y ninguna regla crítica:
R06 (1 oferta con vencimiento anterior a la publicación), R14 (38 grupos
duplicados por título + empresa + vencimiento) y R15 (113 ofertas con requisitos
detallados pero sin habilidad del léxico). La subvención se publica en 156 de
389 ofertas; los promedios excluyen faltantes y valores atípicos mayores a
S/ 12,000. El libro Excel incluye una hoja de diccionario de datos y el reporte
HTML muestra los mismos indicadores agregados sin texto de requisitos.

## Estructura del proyecto

```text
Practilizate/
├─ README.md
├─ README.es.md
├─ DATA_SOURCES.md
├─ NOTICE.md
├─ LICENSE
├─ docs/assets/            # capturas versionadas
├─ src/practilizate/
├─ sql/
├─ tests/e2e/
├─ data/fixtures/          # fixtures sintéticos versionados
├─ data/processed/         # generado por runs (ignorado por Git)
├─ artifacts/e2e/          # generado por tests (ignorado por Git)
├─ powerbi/
├─ scripts/
├─ docker-compose.yml
├─ pyproject.toml
├─ .env.example
└─ .github/workflows/ci.yml
```

## Limitaciones

- El alcance cubre Lima y prácticas preprofesionales.
- Los avisos pueden no publicar sueldo, fecha límite o requisitos detallados. En
  el snapshot live, 233 de 389 ofertas no publican subvención.
- El léxico de habilidades cubre 24 habilidades canónicas; 113 ofertas live
  tienen requisitos detallados pero ninguna coincidencia. Ampliar el léxico es
  una tarea de v0.2.
- El snapshot live es de un momento dado; 330 ofertas vencen dentro de 7 días
  de la fecha de corte porque muchas fechas límite se concentran.
- R14 marca 38 grupos duplicados por título + empresa + vencimiento; se mantienen
  visibles para auditoría en lugar de eliminarse en silencio.
- La estructura del sitio puede cambiar; los fixtures protegen el test suite.
- Es un observatorio, no un tracker de postulaciones.
- La calidad de datos se reporta, no se oculta.

## Licencia

Código: MIT. Ver [LICENSE](LICENSE) y [NOTICE.md](NOTICE.md).

Los datos y datasets derivados no están cubiertos por la licencia MIT. Ver [DATA_SOURCES.md](DATA_SOURCES.md).

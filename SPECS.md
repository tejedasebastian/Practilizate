# SPECS.md — Practilizate

**Versión objetivo:** v1.0.0  
**Estado actual:** v1.0.0 (pipeline, Excel base y panel, HTML, Power BI, SQL, análisis, Word/PPT y E2E)  
**Última actualización:** 2026-11-30

---

## 1. Resumen

Practilizate es un observatorio reproducible de prácticas preprofesionales del
Perú. Convierte avisos públicos de `practicas.pe` en un producto de datos:

```text
listados públicos
    → ingesta con caché y rate limit
    → normalización
    → 17 reglas de calidad
    → modelo estrella en PostgreSQL
    → CSV, Excel, HTML, Power BI
```

El objetivo no es ser un portal de empleo ni un scraper masivo. Es demostrar que
se puede construir un pipeline de datos **trazable, reproducible y defendible**
con datos públicos, reglas de calidad y entregables para estudiantes y centros de
empleabilidad.

---

## 2. Problema

Los estudiantes postulan a prácticas sin datos comparables sobre:

- qué empresas publican más ofertas,
- qué habilidades se piden por carrera,
- qué rangos de subvención existen,
- qué ofertas están por vencer,
- qué tan completa es la información publicada.

Los centros de empleabilidad tampoco tienen una vista estructurada y actualizada
del mercado. Practilizate responde esas preguntas con un snapshot reproducible y
un conjunto de artefactos que se pueden abrir sin depender de un servidor.

---

## 3. Usuarios

### Usuario principal

- Estudiante universitario de últimos ciclos que busca prácticas en Lima.
- Quiere comparar ofertas, habilidades y subvenciones sin revisar decenas de
  avisos uno por uno.

### Usuario secundario

- Centro de empleabilidad o universidad que necesita una vista agregada del
  mercado.
- Reclutador técnico que evalúa el proyecto como evidencia de data engineering,
  BI y calidad de datos.
- Autor del portafolio que necesita artefactos defendibles en entrevistas.

### Fuera de alcance

- Postulantes que buscan auto-postulación.
- Empresas que buscan publicar ofertas.
- Usuarios que buscan datos personales de otros postulantes.

---

## 4. Principios de producto

1. **Datos públicos, no PII.** Solo campos públicos del aviso.
2. **Reproducible.** El mismo `run_id`, `as_of` y fixtures producen el mismo
   resultado.
3. **Trazable.** Cada oferta conserva URL, fuente y fecha de captura.
4. **Calidad visible.** Las reglas y sus fallos se publican; no se esconden.
5. **Sin sobregeneralizar.** Lima y prácticas preprofesionales; no prometer
   cobertura nacional.
6. **Local-first.** Los artefactos se abren sin servidor; Power BI/Excel son
   consumidores, no dependencias.
7. **Atribución clara.** Practilizate no está afiliado a practicas.pe.
8. **Honestidad.** No inventar campos, métricas ni experiencia.

---

## 5. Alcance de v1.0.0

### Incluido

- Ingesta de avisos públicos de practicas.pe con caché, rate limit y fixtures.
- Normalización de empresa, ubicación, modalidad, asistencia, sueldo, fechas,
  carreras, habilidades y requisitos.
- 17 reglas de calidad (R01–R17) con severidad, score por oferta y reporte
  global.
- Modelo estrella en PostgreSQL con dimensiones, fact, puentes y vista de
  dashboard.
- Exportación a:
  - `dashboard_dataset.csv` y CSV de soporte,
  - `practilizate.xlsx` (8 hojas),
  - `practilizate.html` (autocontenido),
  - datasets para Power BI.
- Reporte Power BI de 8 páginas con toggle ES/EN, drillthrough, bookmarks y accesibilidad.
- Capa analítica de Excel: `practilizate_analitica.xlsm` con tablas dinámicas,
  Power Query, gráficos y módulo VBA.
- Capa analítica de Power BI: 34 medidas DAX, tabla de fechas, drillthrough y rol RLS de ejemplo.
- SQL analítico: CTEs, window functions, procedimientos, trigger, vista
  materializada y benchmarks con `EXPLAIN`.
- Análisis estadístico: pruebas de hipótesis, segmentación, correlación y
  pronóstico con limitaciones.
- Informe Word y deck PowerPoint generados desde los datos.
- Documentación completa: README ES/EN, SPECS, ROADMAP, CODESTYLE, AGENTS,
  DATA_SOURCES, NOTICE, diccionario y ADRs.
- E2E medio-difícil con artefactos y checksums.
- Release v1.0.0 con artefactos y demo reproducible.

### Fuera de v1.0.0

- Cobertura nacional o multi-país.
- Prácticas profesionales (solo preprofesionales).
- Scraping de LinkedIn, Indeed o Bumeran.
- Auto-postulación o envío de correos.
- App web con cuentas de usuario.
- Streaming o tiempo real.
- Modelos de IA/LLM en producción.
- Publicación automática en Power BI Service/Fabric.
- Garantía de veracidad de cada aviso de terceros.

---

## 6. Fuentes de datos y legal

### Fuente principal

- `practicas.pe`: avisos públicos de prácticas preprofesionales.
- Los listados y detalles se capturan con `httpx` + `BeautifulSoup`.
- Se respeta `robots.txt`, se usa caché y un límite de tasa configurable.
- El snapshot live de referencia es `live-20261029`.

### Fixtures

- `data/fixtures/` contiene un escenario sintético determinista.
- El E2E usa fixtures, nunca el sitio público.
- Los fixtures incluyen duplicados, campos faltantes, fechas inválidas, sueldo
  atípico, mojibake y ofertas multi-carrera.

### Legal y atribución

- Practilizate **no está afiliado** a practicas.pe.
- Solo se publican datos agregados y campos públicos del aviso.
- No se incluye HTML crudo, correos, teléfonos ni nombres de postulantes.
- El README, HTML, Excel y dashboard acreditan la fuente.
- Antes de distribuir un snapshot live, revisar términos y `robots.txt`.
- Los datos de demo son sintéticos.

---

## 7. Arquitectura

### Etapas

```text
ingest → normalize → quality → load → export
```

1. **ingest**: descubre carreras, lista páginas, captura detalles, cachea HTML.
2. **normalize**: canonicaliza texto, empresa, ubicación, sueldo, fechas,
   carreras y habilidades; calcula estado.
3. **quality**: evalúa R01–R17, calcula score por oferta y reporte global.
4. **load**: crea el modelo estrella y carga de forma idempotente.
5. **export**: escribe CSV, Excel, HTML y datasets de Power BI.

### Módulos

- `cli.py`, `config.py`, `fetch.py`, `ingest.py`, `parsing.py`, `normalize.py`,
  `quality.py`, `db.py`, `export.py`, `report.py`, `pipeline.py`, `models.py`,
  `skills.py`, `text.py`, `ids.py`, `logging.py`, `sources.py`.

### Persistencia

- PostgreSQL 17 en Docker local (puerto 5433).
- `sql/schema.sql` define el modelo estrella.
- `practilizate_meta` guarda `schema_version`.
- La carga usa transacciones y `ON CONFLICT`.

### Artefactos del run

```text
artifacts/runs/<run-id>/
├─ run_manifest.json
├─ quality_report.json
├─ normalized_offers.json
├─ database_load.json
├─ export_report.json
└─ checksums.sha256
```

---

## 8. Modelo de datos

### `dim_fecha`

`date_id`, `date`, `year`, `month`, `day`, `weekday`, `is_weekend`.

### `dim_empresa`

`company_id`, `name`, `normalized_name` (único).

### `dim_ubicacion`

`location_id`, `district`, `province`, `department` (único por distrito +
departamento).

### `dim_carrera`

`career_id`, `name`, `normalized_name` (único).

### `dim_habilidad`

`skill_id`, `name`, `normalized_name` (único).

### `dim_modalidad`

`modality_id`, `name` (Preprofesional/Profesional).

### `dim_asistencia`

`attendance_id`, `name` (Presencial/Híbrido/Virtual).

### `fact_ofertas`

`offer_id`, `title`, `company_id`, `location_id`, `date_id`, `modality_id`,
`attendance_id`, `salary_amount`, `salary_text`, `published_at`, `deadline_at`,
`status`, `url` (único), `quality_score`.

Índices: empresa, ubicación, fecha, estado, vencimiento.

### Puentes

- `bridge_oferta_carrera(offer_id, career_id)`.
- `bridge_oferta_habilidad(offer_id, skill_id)`.

### Vista

- `v_dashboard_ofertas`: una fila por oferta con empresa, ubicación, fecha,
  modalidad, asistencia, carreras y habilidades concatenadas.

---

## 9. Reglas de calidad

| ID | Regla | Severidad |
|---|---|---|
| R01 | Campos requeridos: título, empresa, URL | warning |
| R02 | URL única | critical |
| R03 | URL absoluta válida | critical |
| R04 | Fecha de publicación válida | warning |
| R05 | Fecha límite válida | warning |
| R06 | Vencimiento no anterior a publicación | warning |
| R07 | Sueldo numérico o nulo explícito | warning |
| R08 | Sueldo dentro de rango configurado | warning |
| R09 | Empresa no vacía tras normalizar | warning |
| R10 | Ubicación presente | warning |
| R11 | Modalidad permitida | warning |
| R12 | Asistencia permitida | warning |
| R13 | Al menos una carrera | critical |
| R14 | Sin duplicado título + empresa + vencimiento | warning |
| R15 | Habilidades presentes si requisitos son detallados | warning |
| R16 | Timestamp de captura presente | critical |
| R17 | Texto UTF-8 válido y normalizado | critical |

- `quality_score` por oferta = reglas aplicables aprobadas / aplicables.
- `overall_score` = promedio simple de pass rate de las 17 reglas.
- `critical_failures` debe estar vacío para publicar.
- R14 mantiene duplicados visibles para auditoría; no los elimina.
- `--strict` falla también por reglas no críticas.

---

## 10. Pipeline y comandos

```powershell
python -m practilizate run --source fixtures --as-of 2026-10-29
python -m practilizate run --source live --as-of 2026-10-29
python -m practilizate ingest --source live
python -m practilizate quality --run-id live-20261029
python -m practilizate load --run-id live-20261029
python -m practilizate export --format excel,csv,html
```

### Configuración

- `PRACTILIZATE_SOURCE` (`fixtures`/`live`).
- `DATABASE_URL` (PostgreSQL).
- `PRACTILIZATE_AS_OF`.
- `PRACTILIZATE_CACHE_DIR`, `PRACTILIZATE_OUTPUT_DIR`.
- Límites de tasa y reintentos.

### Reproducibilidad

- `--as-of` fijo.
- Fixtures deterministas.
- `run_id` estable.
- Checksums de artefactos.
- No llamadas live en CI.

---

## 11. Salidas

### CSV

- `dashboard_dataset.csv`: una fila por oferta, campos del dashboard.
- `offer_careers.csv`, `offer_skills.csv`: tablas largas.
- `quality_rules.csv`: una fila por regla.
- `run_metadata.csv`: métricas del run.
- `dim_idioma.csv`, `dim_estado.csv`: soporte de Power BI.

### Excel base

`practilizate.xlsx` con 8 hojas:

`Portada`, `Datos`, `Resumen`, `Habilidades`, `Empresas`, `Calidad`,
`Diccionario`, `Listas`.

### Excel con tablas dinámicas

`practilizate_analitica.xlsm` con:

- `Skills_Long` (oferta-habilidad).
- `Carreras_Long` (oferta-carrera).
- `Dashboard`: 5 KPI, `PT_Empresas`, `PT_Estado`, `PT_Skills`.
- `Graficos`: 3 gráficos.
- Power Query: `Ofertas_PQ`, `Skills_PQ`.
- VBA: `excel/vba/ModPractilizate.bas`, embebido en el `.xlsm`.
- 3 slicers en `Segmentaciones`.
- Verificación: `artifacts/analytics/excel_panel.json`.

### HTML

`practilizate.html`: un archivo autocontenido, sin CDN, con búsqueda, filtros,
toggle ES/EN, KPI y tarjetas. Sin PII ni requisitos completos.

### Power BI

- `powerbi/practilizate.pbip`.
- 8 páginas: resumen, habilidades, empresas/subvenciones, vencimientos, calidad,
  guía bilingüe, detalle por empresa (drillthrough) y rendimiento.
- Modelo con parámetro `DataFolder`, tabla `Idioma`, medidas `SWITCH`.
- Tabla `Calendario` marcada como fecha y relaciones con `published_at` y
  `deadline_at`.
- 34 medidas DAX; 15 en `Analitica` (incluye YTD, MoM y rolling 3M).
- Rol RLS `SoloVigentes`.
- Bookmarks `Resumen ejecutivo` y `Rendimiento`.

### SQL analítico

`sql/analytics/`:

- CTEs y window functions.
- Ranking, mediana, percentiles, media móvil.
- Procedimiento/función de ranking.
- Trigger de auditoría.
- Vista materializada y `REFRESH ... CONCURRENTLY`.
- `EXPLAIN (ANALYZE, BUFFERS)` antes/después.
- Resultados en `docs/sql-analytics.md` y `artifacts/analytics/`.

### Análisis

- Notebook con prueba de hipótesis, chi-cuadrado, segmentación, correlación y
  pronóstico con backtesting.
- `docs/insights.md` con hallazgos y limitaciones.

### Office

- `docs/informe-practilizate.docx`: informe con índice, estilos, tablas,
  gráficos y referencias.
- `docs/practilizate-demo.pptx`: deck con master, gráficos y notas.

---

## 12. Requisitos no funcionales

### Rendimiento

- Pipeline de ~400 ofertas: **≤ 15 min** con PostgreSQL local.
- Carga a PostgreSQL: **≤ 60 s** para 400 ofertas.
- Exportaciones: **≤ 60 s**.
- Consultas del dashboard: **≤ 2 s** sobre el snapshot.
- `.xlsm` del panel: **≤ 5 min** de generación.

### Confiabilidad

- Reintentos con backoff para HTTP.
- Caché para no repetir requests.
- Carga idempotente.
- Checksums de artefactos.
- Fallo explícito si una regla crítica falla.

### Reproducibilidad

- `--as-of` y fixtures.
- Misma versión de Python y dependencias.
- `run_manifest.json` con versión, fuente, métricas y checksums.
- CI sin red.

### Privacidad y seguridad

- Sin PII.
- Sin secretos.
- Sin HTML crudo.
- Sin telemetría.
- Sin autenticación en el sitio de origen.

### Accesibilidad y portabilidad

- HTML responsive y legible.
- Power BI con texto alternativo, colores accesibles y toggle ES/EN.
- Excel con nombres de hoja claros y diccionario.
- Artefactos abribles sin servidor.

---

## 13. Testing y aceptación

### E2E

- Escenario medio-difícil con fixtures.
- PostgreSQL limpio.
- Verifica pipeline, calidad, carga, exports, manifiesto y checksums.
- Verifica `.xlsx` de 8 hojas y HTML portable.
- Verifica modelo Power BI (archivos y TMDL).
- Verifica capa analítica cuando esté disponible (`.xlsm`, medidas, SQL,
  análisis).

### Criterios de aceptación v1.0.0

- [x] `pytest tests/e2e` pasa desde cero (21 tests).
- [x] `ruff format` y `ruff check` pasan.
- [x] Snapshot live sin reglas críticas.
- [x] `.xlsx` de 8 hojas y `.xlsm` del panel abren sin errores.
- [x] Power BI carga con 34 medidas DAX, tabla de fechas, drillthrough, bookmarks y RLS.
- [x] SQL analítico devuelve resultados y tiene benchmark.
- [x] Análisis y documentos Word/PPT existen y usan cifras reales.
- [x] README ES/EN, SPECS, ROADMAP, CODESTYLE y AGENTS están actualizados.
- [x] Release v1.0.0 con artefactos y checksums.
- [x] Sin PII, secretos ni datos crudos en Git.

---

## 14. Métricas

### Snapshot live de referencia

| Métrica | Valor |
|---|---|
| Ofertas | 389 |
| Empresas | 83 |
| Carreras | 65 |
| Habilidades | 24 |
| Calidad | 97.7% |
| Ofertas con subvención | 156/389 |
| Tiempo pipeline | 530.6 s |
| Reglas críticas fallidas | 0 |

### Métricas técnicas objetivo

- Cobertura de tests E2E de los flujos críticos: 100%.
- Consultas del dashboard: ≤ 2 s.
- Artefactos con checksum: 100%.
- Reglas críticas en release: 0.

---

## 15. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El sitio cambia su HTML | Fixtures + parsing tolerante + tests E2E |
| Bloqueo por rate limit | Caché, backoff, límite configurable |
| Datos incompletos | Reglas de calidad y campos nulos explícitos |
| Duplicados | R14 y auditoría; no borrado silencioso |
| PII en artefactos | Revisión + pruebas de contrato + sanitización |
| Power BI/TMDL corrupto | Backup + recarga + tests de archivos |
| Excel COM/VBA no disponible | Script separado + `.bas` manual + documentación |
| Métricas no reproducibles | `as_of`, fixtures, manifiesto y checksums |
| Scope creep | v1.0 limitado a Lima/preprofesional |

---

## 16. Decisiones

### Tomadas

- Python 3.13 + PostgreSQL 17.
- Modelo estrella con puentes para carreras/habilidades.
- 17 reglas de calidad; críticas R02, R03, R13, R16, R17.
- Excel base de 8 hojas como contrato.
- HTML autocontenido sin CDN.
- Power BI PBIP/TMDL con `DataFolder`.
- Capa analítica separada del pipeline base.
- Sin scraping de LinkedIn/Indeed.
- Sin auto-postulación.

### Pendientes

- Tabla de fechas y relaciones en Power BI.
- Slicers automáticos en Excel.
- VBA embebido (depende de confianza de Excel).
- Publicación en Power BI Service/Fabric.
- Cobertura nacional/multi-ciudad.
- Ampliación del léxico de habilidades.

---

## 17. No objetivos

- Ser un portal de empleo.
- Reemplazar a practicas.pe.
- Garantizar que cada aviso sea veraz.
- Tomar decisiones de contratación.
- Entrenar modelos de IA con datos de postulantes.
- Vender datos.
- Automatizar postulaciones.

---

## 18. Definición de terminado

El proyecto está terminado cuando todos los criterios de aceptación de la sección
13 están marcados, el release v1.0.0 existe y una persona externa puede ejecutar
el pipeline, abrir los artefactos y entender las limitaciones sin ayuda del autor.

# CODESTYLE.md — Practilizate

> **Regla base:** documentación en español; código, esquema, logs y commits en
> inglés. Los artefactos de datos no contienen PII.

---

## 1. Principios

- **Correctness first:** primero que funcione y sea entendible; después, que sea
  elegante.
- **Simplicidad:** la abstracción se gana cuando elimina duplicación real, no
  cuando “se ve profesional”.
- **Explícito sobre implícito:** nombres claros, errores claros, contratos claros.
- **Sin magia:** nada de metaprogramación innecesaria, imports dinámicos o
  `**kwargs` opacos.
- **Sin código muerto:** si no se usa, se borra.
- **Sin comentarios narrativos:** el código debe explicarse solo; los comentarios
  son para decisiones no obvias.
- **Reproducibilidad:** fixtures deterministas, fechas de corte explícitas,
  checksums y artefactos versionados.
- **Profesionalismo:** no se commitea código roto; no se ocultan fallos; no se
  adivina un requisito.

---

## 2. Idioma

| Elemento | Idioma |
|---|---|
| Documentación (`SPECS`, `ROADMAP`, `CODESTYLE`, `AGENTS`, `README.es`, `DATA_SOURCES`, `NOTICE`) | Español |
| `README.md` | Inglés |
| Código, variables, funciones, clases | Inglés |
| Tablas, columnas, índices, migraciones | Inglés |
| Logs y errores técnicos | Inglés |
| Commits | Inglés |
| Comentarios técnicos | Inglés, solo si son necesarios |
| Mensajes de error al usuario | Español e inglés cuando aplique |

No hardcodees rutas absolutas de tu máquina. Usa `Path` y configuración.

---

## 3. Stack

- Python **3.13**.
- `httpx` para HTTP; `beautifulsoup4` para HTML.
- `pydantic` v2 para contratos; `pydantic-settings` para configuración.
- `SQLAlchemy` 2 + `psycopg` 3 para PostgreSQL.
- `openpyxl` para Excel.
- `pytest` para E2E; `ruff` para formato y lint.
- PostgreSQL 17 en Docker local (puerto 5433 en el compose).
- Excel Desktop + `pywin32` solo para la capa analítica `.xlsm` (no es dependencia
  del pipeline).
- Power BI Desktop/PBIP para el modelo y reporte.

No agregues dependencias nuevas sin justificar el problema, el costo y la
alternativa con la librería estándar.

---

## 4. Estructura

```text
practilizate/
├─ src/practilizate/
│  ├─ cli.py          # comandos y opciones
│  ├─ config.py       # settings y .env
│  ├─ fetch.py        # HTTP, caché, rate limit
│  ├─ ingest.py       # listados + detalles
│  ├─ parsing.py      # extracción de HTML/fechas
│  ├─ normalize.py    # canonicalización y dedupe
│  ├─ quality.py      # R01–R17 y scoring
│  ├─ db.py           # carga idempotente a PostgreSQL
│  ├─ export.py       # CSV, Excel, HTML y datasets BI
│  ├─ report.py       # HTML autocontenido
│  ├─ models.py       # contratos Pydantic
│  ├─ pipeline.py     # run/ingest/quality/load/export
│  ├─ skills.py       # léxico de habilidades
│  ├─ text.py         # normalización de texto
│  ├─ ids.py          # IDs estables
│  ├─ logging.py      # logs estructurados
│  └─ sources.py      # fuentes y fixtures
├─ sql/
│  ├─ schema.sql      # modelo estrella
│  └─ analytics/       # CTEs, window functions, procedures, triggers
├─ powerbi/
│  ├─ practilizate.pbip
│  ├─ practilizate.Report/
│  └─ practilizate.SemanticModel/
├─ excel/vba/
├─ scripts/
├─ tests/e2e/
├─ data/fixtures/
├─ data/processed/    # ignorado en Git
├─ artifacts/e2e/     # ignorado en Git
└─ docs/
```

### Responsabilidades

- `cli.py` no contiene lógica de negocio; solo parsea argumentos y delega.
- `pipeline.py` orquesta etapas; no implementa parsing ni SQL.
- `fetch.py` es el único módulo que hace HTTP.
- `db.py` es el único que escribe SQL de carga.
- `export.py` no hace red ni consultas de negocio.
- `models.py` define contratos; no depende de infraestructura.
- `report.py` genera un archivo autocontenido; no depende de CDN.

---

## 5. Python

### Reglas

- Type hints en todo el código público.
- Funciones pequeñas; una responsabilidad por función.
- Nada de `print()`. Usar `logging` estructurado.
- Nada de `except Exception: pass`.
- Los errores de dominio se modelan con excepciones explícitas.
- La configuración se lee con `pydantic-settings`; nunca se hardcodean
  credenciales.
- Fechas en UTC; el `as_of` es explícito y determinista.
- IDs estables: `offer_id` derivado de la URL/fuente, no autos incrementales
  expuestos.
- Usa `Path` para archivos; no concatenes strings con `\`.
- No leas archivos gigantes en memoria si puedes streaming; el snapshot actual
  cabe, pero no escales de golpe.
- No uses `time.sleep()` en tests; usa fixtures y reloj explícito.
- No uses `random` sin semilla en tests.

### Errores

- Los errores de red se reintentan con backoff y límite.
- Un detalle que falla no debe tumbar todo el run si el listado es válido; se
  registra en `detail_failures`.
- Un fallo de calidad crítica debe fallar el pipeline; uno no crítico se reporta.
- No ocultes stack traces en CLI; loguea con `LOGGER.exception` y devuelve código
  distinto de cero.

### Logging

- JSON estructurado.
- Campos: `timestamp`, `level`, `event`, `run_id`, `stage`, `context`.
- Sin PII: no loggear requisitos completos, correos ni teléfonos.
- No loggear tokens ni secretos.
- No loggear HTML crudo.

---

## 6. Datos

- Los campos canónicos viven en `Offer`; no agregues columnas ad hoc al CSV sin
  actualizar el contrato y los tests.
- `company_normalized` se calcula con `normalize_key`; no dupliques lógica.
- Carreras y habilidades se guardan como listas canónicas; el CSV las expone
  separadas por `;`.
- El sueldo se guarda como `salary_amount` + `salary_text`; si no es parseable,
  `salary_amount = None` y se conserva el texto.
- `status` se calcula con el `as_of`: `active`, `expiring_soon`, `expired`,
  `unknown`.
- La deduplicación es por URL y por hash de contenido; no borres duplicados
  sospechosos sin dejarlos auditables.
- No inventes empresa, ubicación, modalidad, sueldo ni fechas.
- No publiques HTML crudo ni campos personales.

---

## 7. SQL

- Motor: PostgreSQL 17.
- Esquema: `sql/schema.sql`, versionado en `practilizate_meta.schema_version`.
- Modelo estrella:
  - `dim_fecha`, `dim_empresa`, `dim_ubicacion`, `dim_carrera`,
    `dim_habilidad`, `dim_modalidad`, `dim_asistencia`.
  - `fact_ofertas`.
  - `bridge_oferta_carrera`, `bridge_oferta_habilidad`.
  - `v_dashboard_ofertas`.
- La carga usa transacciones y `ON CONFLICT`; debe ser idempotente.
- Usa SQL parametrizado; nunca concatenes input de usuario.
- Para analítica, usa SQL real: CTEs, window functions, `GROUPING SETS`,
  `FILTER`, `LATERAL` cuando aporte.
- Justifica índices con `EXPLAIN (ANALYZE, BUFFERS)`.
- Las vistas materializadas y funciones van en `sql/analytics/` y se documentan.
- No uses SQLite para el E2E.
- No cambies el esquema sin actualizar `schema.sql`, `db.py`, tests y README.

### Consultas analíticas esperadas

- Ranking de empresas por ofertas.
- Mediana y percentiles de subvención.
- Media móvil de ofertas por semana.
- Participación de ofertas vigentes.
- Detección de duplicados por título + empresa + fecha.
- Calidad por regla y por empresa.
- Al menos un `EXPLAIN` antes/después de un índice.

---

## 8. Excel

### Workbook base

- `practilizate.xlsx` tiene **8 hojas** y es un contrato:
  `Portada`, `Datos`, `Resumen`, `Habilidades`, `Empresas`, `Calidad`,
  `Diccionario`, `Listas`.
- No cambies nombres, orden ni semántica sin actualizar tests y README.
- Usa tablas (`ListObject`), estilos consistentes y formato condicional.
- `Datos` empieza en la fila 4; la fila 1–3 es portada/instrucciones.
- `Listas` está oculta y alimenta validaciones.
- No incluyas PII ni HTML crudo.

### Workbook analítico

- `practilizate_analitica.xlsm` es adicional; no reemplaza al `.xlsx`.
- Se genera con `scripts/build_excel_panel.py` usando Excel COM.
- Hojas nuevas: `Skills_Long`, `Carreras_Long`, `Dashboard`,
  `Graficos`.
- Tablas dinámicas: `PT_Empresas`, `PT_Estado`, `PT_Skills`.
- Power Query: `Ofertas_PQ`, `Skills_PQ`.
- Macros en `excel/vba/ModPractilizate.bas`; nombres en inglés, prefijo claro.
- Los slicers se agregan manualmente si COM headless falla.
- No guardes el `.xlsm` en Git; `data/processed/` está ignorado.
- Documenta el paso de importación VBA y la configuración de confianza.

---

## 9. Power BI / TMDL

- El proyecto es PBIP + TMDL: `practilizate.pbip`, `*.Report`, `*.SemanticModel`.
- El modelo lee `data/processed/dashboard_dataset.csv` mediante el parámetro
  `DataFolder`; no cambies a una fuente live sin decisión.
- Las medidas nuevas van en `displayFolder: Analitica`.
- Nombres de medidas en español, claros y sin prefijos redundantes.
- DAX formateado en varias líneas si tiene más de una expresión.
- Usa `DIVIDE` en lugar de `/` para ratios.
- RLS: un rol de ejemplo (`SoloVigentes`) con filtro explícito; documenta el
  efecto.
- Antes de editar TMDL, backup del folder.
- Después de editar, vuelve a cargar el modelo y confirma que no hay errores.
- No edites el reporte JSON a mano sin snapshot/validación.
- El reporte debe mantener accesibilidad, toggle ES/EN y pie de fuente.
- Documenta medidas, RLS y páginas en `docs/excel-powerbi.md`.

---

## 10. Testing

- E2E-first; no unit tests tardíos.
- Escenario medio-difícil, no el más simple.
- Usa fixtures deterministas y `--as-of` fijo.
- El E2E corre contra PostgreSQL, no SQLite.
- Verifica artefactos, checksums y manifiesto.
- No modifiques fixtures para hacer pasar un test.
- No skipees un test sin justificación escrita.
- Nombres de tests en inglés, descriptivos:
  `test_pipeline_loads_star_schema_and_exports_checksums`.
- Si agregas una feature analítica, agrega una verificación reproducible:
  - `.xlsm` existe, tiene 3 tablas dinámicas, 2 queries y 3 slicers.
  - TMDL carga con 34 medidas, tabla de fechas y 1 rol.
  - SQL analítico devuelve resultados esperados.
  - Notebook/reporte produce un artefacto.

---

## 11. Git

### Commits

```text
feat: add excel pivot panel
fix: handle missing salary values
docs: add agents codestyle specs roadmap
test: add medium-hard quality scenario
refactor: isolate offer source adapters
chore: configure ruff and ci
```

- Un commit por checkpoint significativo.
- Mensaje en inglés, imperativo, corto.
- No mezclar refactor grande con feature.
- Formatear antes de commitear.
- No commitear `.env`, datos crudos, `.xlsm` live ni artefactos generados.

### Ramas

- `main` estable.
- `feat/<tema>` para features.
- `fix/<tema>` para bugs.
- No reescribas historia compartida.

---

## 12. Formato

- `ruff format` y `ruff check` con line-length 100.
- Imports ordenados; stdlib, third-party, local.
- Docstrings solo en funciones públicas no obvias; en inglés.
- Comentarios en inglés, solo para decisiones no obvias.
- Markdown: tablas alineadas, headings jerárquicos, sin líneas > 120 caracteres
  cuando sea posible.
- SQL: keywords en minúsculas (como `schema.sql`), indentación de 4 espacios.
- TMDL: tabs, nombres exactos, `displayFolder` consistente.
- VBA: `Option Explicit`, nombres en inglés, `On Error` explícito.

---

## 13. Anti-patrones

- Scraping masivo o sin rate limit.
- Guardar HTML crudo o PII en el repo.
- “Arreglar” un test cambiando el fixture.
- Silenciar excepciones con `except Exception: pass`.
- Duplicar lógica de normalización en export/report.
- Hardcodear rutas, fechas o credenciales.
- Cambiar el contrato del `.xlsx` sin tests.
- Editar TMDL a ciegas sin backup.
- Poner macros que dependan de una ruta absoluta.
- Presentar métricas no reproducibles.
- Mezclar datos live con fixtures en el mismo artefacto.

---

## 14. Definición de código listo

- `ruff format` y `ruff check` pasan.
- `pytest tests/e2e` pasa desde cero con PostgreSQL.
- El artefacto nuevo existe y tiene checksum.
- `README` y `ROADMAP` reflejan el cambio.
- No hay PII, secretos ni datos crudos.
- El commit es pequeño y explicable.
- Otro agente puede reproducir el resultado con los comandos documentados.

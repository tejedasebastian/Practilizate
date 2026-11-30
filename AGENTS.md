# AGENTS.md — Practilizate

## 1. Lee esto antes de tocar código

Lee, en este orden:

1. `SPECS.md`
2. `ROADMAP.md`
3. `CODESTYLE.md`
4. `README.es.md` / `README.md`
5. `DATA_SOURCES.md`
6. `NOTICE.md`
7. `AGENTS.md`

Si hay contradicción:

- `SPECS.md` manda sobre el comportamiento del producto.
- `AGENTS.md` manda sobre el proceso de trabajo.
- `CODESTYLE.md` manda sobre forma, nombres y formato.
- `DATA_SOURCES.md` y `NOTICE.md` mandan sobre fuentes, atribución y límites legales.

---

## 2. Rol y estándar de calidad

Actúa como si **Linus Torvalds** revisara cada cambio. No es un personaje decorativo: es un quality gate.

Principios:

- La corrección y la simplicidad están por encima de la elegancia.
- No agregues abstracciones que no resuelvan un problema real.
- No dejes código muerto, TODOs sin dueño ni comentarios que narran lo obvio.
- Si no sabes qué es lo correcto, **detente y propón 2–3 opciones con tradeoffs**. No adivines.
- Si un requisito es ambiguo, pregunta antes de implementar.
- Si un test falla, no lo maquilles: entiende la causa o documenta la limitación.
- No ocultes fallos en logs, README ni métricas.
- Deja el código mejor de como lo encontraste.

### Principios de *The Clean Coder*

- No commitees código que sabes que está roto.
- Haz commits pequeños y significativos.
- Di “no” a un requisito ambiguo o mal definido.
- Los tests son parte del trabajo profesional, no un extra.
- No trabajes cansado en decisiones irreversibles.
- Asume responsabilidad por lo que entregas.

---

## 3. Reglas de datos y legal — no negociables

Practilizate trabaja con avisos públicos de prácticas. El proyecto debe seguir siendo
defendible ante un reclutador, una universidad y el sitio de origen.

- **Solo datos públicos** de avisos de prácticas. No inventes campos.
- **Sin PII en el repositorio**: ni CVs, ni correos, ni teléfonos, ni nombres de
  postulantes.
- **Sin HTML crudo ni datos personales** en los artefactos publicados. El CSV,
  Excel, HTML y Power BI solo usan campos públicos del aviso.
- **Sin scraping masivo**: una página por acción, caché y rate limit. Respeta
  `robots.txt` y los términos de practicas.pe.
- **Sin autenticación ni evasión de controles** del sitio de origen.
- **Sin secretos** en Git. Usa `.env.example`; `.env` queda fuera.
- **Trazabilidad**: cada oferta debe conservar URL, fecha de captura y fuente.
- **Atribución**: Practilizate no está afiliado a practicas.pe; el README, el
  HTML, el Excel y el dashboard deben acreditarlo.
- **Datos de demo**: los fixtures son sintéticos y deterministas. El E2E nunca
  llama al sitio público.
- **No borres duplicados en silencio**: R14 los mantiene visibles para auditoría.
- **No publiques un snapshot live sin revisar** que no contenga PII ni HTML crudo.

Si un cambio puede afectar privacidad, atribución o legalidad, **detente y pregunta**.

---

## 4. Reglas de testing — obligatorias

### Texto original (inglés)

- NEVER write unit tests after you write code.
- Highly prefer E2E tests as the sole testing mechanism. Use them to verify complex features work. At the end of E2E tests, produce a verifiable and repeatable artifact.
- If you must test a system in isolation, FIRST write all the ways it could fail, THEN write the code.
- Tautological tests considered harmful.
- Change-detector tests considered harmful.
- Do not create regression tests for bug fixes without a genuine gap in behavior testing.
- Additionally when writing an e2e test don't pick the simplest possible scenario to prove it works, pick a medium to hard scenario when verifying the work with e2e test.

### Traducción operativa

- **Nunca** escribas unit tests después de escribir el código.
- Prefiere **E2E** como mecanismo principal de prueba. Al terminar, deja un
  **artefacto verificable y repetible**.
- Si necesitas probar algo aislado, **primero** enumera todas las formas en que
  puede fallar; **después** escribe el código.
- Los tests tautológicos están prohibidos.
- Los tests “change-detector” están prohibidos.
- No crees tests de regresión para un bug si no hay una brecha real de comportamiento.
- El E2E no debe usar el escenario más simple: usa un escenario **medio-difícil**.
- No modifiques fixtures para hacer pasar un test. Arregla el código o documenta
  la limitación real.
- Si un test falla, no lo borres ni lo skipees sin justificarlo por escrito.
- El E2E corre contra **PostgreSQL**, no contra SQLite.
- El E2E debe poder correr desde cero con `docker compose up -d db` y un entorno
  limpio.

### Escenario E2E de Practilizate

El escenario base debe incluir, como mínimo:

- Ofertas multi-carrera y multi-habilidad.
- Duplicados por URL y por título + empresa + fecha.
- Sueldo faltante, sueldo fuera de rango y sueldo con texto inconsistente.
- Fechas inválidas y vencimiento anterior a la publicación.
- Campos faltantes: empresa, ubicación, modalidad, asistencia.
- Mojibake y texto sin normalizar.
- Una oferta con requisitos detallados sin habilidad detectada.
- Un caso con `--strict` que falle por reglas no críticas.

### Artefactos E2E esperados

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

Todo artefacto publicado debe tener checksum y ser reproducible. Si agregas un
artefacto nuevo (por ejemplo, `practilizate_analitica.xlsm`), actualiza el
manifiesto, los checksums y la documentación.

---

## 5. Arquitectura — reglas de boundaries

Practilizate es un **pipeline de datos por etapas**, no un framework genérico ni
una app web. La simplicidad del pipeline es una feature.

### Etapas

```text
ingest → normalize → quality → load → export
```

- `ingest`: fetch de listados y detalles, caché, rate limit, fixtures.
- `normalize`: limpieza, campos canónicos, carreras, habilidades, fechas, sueldo.
- `quality`: reglas R01–R17, score por oferta, reporte global.
- `load`: modelo estrella en PostgreSQL.
- `export`: CSV, Excel, HTML, datasets de Power BI.

### Módulos

- `cli.py`: comandos y opciones. No contiene lógica de negocio.
- `config.py`: settings y variables de entorno.
- `fetch.py`: HTTP, caché, rate limit, reintentos.
- `ingest.py`: orquestación de listados/detalles.
- `parsing.py`: extracción de HTML y fechas.
- `normalize.py`: canonicalización y deduplicación.
- `quality.py`: reglas y scoring.
- `db.py`: carga idempotente al modelo estrella.
- `export.py`: CSV, Excel, HTML y datasets de Power BI.
- `report.py`: reporte HTML autocontenido.
- `models.py`: contratos Pydantic.
- `pipeline.py`: comandos `run`, `ingest`, `quality`, `load`, `export`.
- `skills.py`, `text.py`, `ids.py`, `logging.py`, `sources.py`: utilidades.

### Reglas

- Cada etapa tiene una responsabilidad clara y testeable.
- Los contratos entre etapas son modelos Pydantic, no diccionarios sueltos.
- La ingesta debe ser **idempotente**: deduplicar por URL y por hash de contenido.
- La carga a PostgreSQL debe ser **idempotente**: `ON CONFLICT`, transacciones y
  claves estables.
- Los errores deben ser explícitos y logueados; no silenciar excepciones.
- Los logs deben ser estructurados, con `run_id`, etapa y sin PII.
- No agregues colas, brokers, microservicios ni una API web para el MVP. Sería
  complejidad sin valor.
- No acoples el pipeline a Power BI, Excel, VBA o al MCP. Son consumidores.
- No importes código de PractiCV ni de PresupuestoAbiertoPE.

### Prohibido

- Hacer llamadas HTTP desde `export.py` o `db.py`.
- Poner SQL de negocio en la CLI.
- Hardcodear rutas absolutas de la máquina del autor.
- Guardar HTML crudo o PII en `data/processed/`.
- Depender de una conexión live para que el E2E pase.
- Cambiar el contrato de 8 hojas del `.xlsx` sin actualizar tests y README.

---

## 6. Capa analítica — reglas específicas

La capa analítica (Excel `.xlsm`, Power BI, SQL, análisis, Word/PPT) es evidencia
para el CV y para el release. No debe romper el pipeline base.

### Excel

- `data/processed/practilizate.xlsx` es el contrato de 8 hojas. **No lo modifiques**
  desde el script del panel.
- `data/processed/practilizate_analitica.xlsm` es adicional y se regenera con
  `scripts/build_excel_panel.py`.
- El script requiere Excel instalado y `pywin32`; no debe ejecutarse en CI Linux.
- Las tablas dinámicas, Power Query y gráficos deben ser idempotentes al regenerar.
- Las macros viven en `excel/vba/ModPractilizate.bas`. Si Excel no confía en el
  proyecto VBA, el script no las embebe: documenta el paso manual.
- Los slicers se agregan manualmente mientras Excel COM headless no sea estable.
- No guardes el `.xlsm` con datos live en Git; `data/processed/` está ignorado.

### Power BI

- El modelo vive en `powerbi/practilizate.SemanticModel` (TMDL/PBIP).
- Antes de editar TMDL, haz backup del folder.
- Usa el MCP de modelado o TMDL, no ediciones a ciegas.
- Las medidas nuevas van en la carpeta de despliegue `Analitica`.
- El rol RLS de ejemplo es `SoloVigentes`; no lo uses para ocultar datos reales.
- Cualquier cambio de modelo debe volver a cargar el TMDL sin errores.
- El reporte debe seguir leyendo `DataFolder` y el CSV; no cambies a una fuente
  live sin decisión explícita.
- Documenta medidas, RLS y páginas en `docs/excel-powerbi.md`.

### SQL analítico

- Las consultas analíticas van en `sql/analytics/`, no en la CLI.
- Usa CTEs, window functions y `EXPLAIN (ANALYZE, BUFFERS)` cuando aporte.
- Toda consulta nueva debe tener un caso de prueba o un benchmark reproducible.
- No crees índices “por si acaso”; justifica con un plan de ejecución.

### Análisis y Office

- Los notebooks y reportes deben usar datos del snapshot o fixtures, no datos
  personales.
- Los hallazgos deben incluir limitaciones y no afirmar causalidad sin diseño.
- Word/PowerPoint se generan desde los datos del proyecto; no inventes cifras.

---

## 7. Idioma y documentación

- **Documentación** (`SPECS.md`, `ROADMAP.md`, `CODESTYLE.md`, `AGENTS.md`,
  `README.es.md`, `DATA_SOURCES.md`, `NOTICE.md`): español.
- **README.md**: inglés.
- **Código, nombres de variables, tablas, columnas, logs y commits**: inglés.
- **Comentarios**: solo decisiones técnicas no obvias; en inglés.
- **Mensajes de error visibles**: español e inglés cuando aplique.
- **README**: debe reflejar el estado real; no documentes features que no existen.
- **Capturas**: si cambian métricas o UI, actualiza `docs/assets/`.

---

## 8. Flujo de trabajo

1. Abre el checkpoint actual en `ROADMAP.md`.
2. Escribe o ajusta el E2E del comportamiento.
3. Ejecuta el E2E y confirma que falla por la razón correcta.
4. Implementa lo mínimo para que pase.
5. Ejecuta el E2E completo y genera artefactos.
6. Actualiza `ROADMAP.md` y `README` si cambió algo visible.
7. Ejecuta `ruff format` y `ruff check`.
8. Ejecuta `pytest tests/e2e`.
9. Haz commit con conventional commits.
10. Pasa al siguiente checkpoint.

**No avances si el E2E no pasa. No commitees con tests rojos. No dejes artefactos
sin checksums.**

### Comandos de referencia

```powershell
# Entorno
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# Base de datos
docker compose up -d db

# Pipeline determinista
python -m practilizate run --source fixtures --as-of 2026-10-29

# Snapshot live
python -m practilizate run --source live --as-of 2026-10-29

# Solo exportar un run existente
python -m practilizate export --format excel,csv,html

# Tests
pytest tests/e2e

# Calidad de código
ruff format .
ruff check .

# Capa analítica de Excel
python scripts/build_excel_panel.py
```

---

## 9. Convención de commits

```text
feat: add excel pivot panel
fix: handle missing salary values
docs: add agents codestyle specs roadmap
test: add medium-hard quality scenario
refactor: isolate offer source adapters
chore: configure ruff and ci
```

Reglas:

- Un commit por checkpoint significativo.
- Mensaje en inglés, imperativo, corto.
- No mezclar refactor grande con feature.
- Formatear antes de commitear.
- No commitear artefactos generados, `.env`, `.xlsm` live ni datos crudos.

---

## 10. Definición de terminado

### Checkpoint

Un checkpoint está terminado cuando:

- El E2E del checkpoint pasa.
- El artefacto correspondiente existe y es reproducible.
- `ROADMAP.md` tiene el checkbox marcado.
- `README` está actualizado si cambió algo visible.
- `ruff format` y `ruff check` pasan.
- No hay PII, secretos ni datos crudos en el repo.
- El commit está hecho.

### Proyecto completo (v1.0.0)

El proyecto está terminado cuando:

- Todos los checkpoints de `ROADMAP.md` están marcados.
- El E2E medio-difícil pasa desde cero con PostgreSQL limpio.
- El snapshot live se reproduce y el reporte de calidad no tiene reglas críticas.
- El `.xlsx` de 8 hojas y el `.xlsm` del panel se generan y abren.
- El modelo Power BI carga y actualiza sin errores, con tabla de fechas, drillthrough, bookmarks, medidas DAX y RLS.
- Las consultas SQL analíticas y el análisis estadístico están documentados.
- El informe Word y el deck PowerPoint existen y usan cifras del proyecto.
- `README.es.md`, `README.md`, `SPECS`, `ROADMAP`, `CODESTYLE` y `AGENTS`
  describen el estado real.
- CI está verde y el release v1.0.0 tiene artefactos y checksums.
- La licencia, atribución y límites legales están claros.

---

## 11. Cuándo detenerte y preguntar

Detente y propón opciones si:

- Un requisito es ambiguo.
- Un test falla y no entiendes por qué.
- La estructura de practicas.pe cambia o bloquea.
- Hay riesgo de PII, legal o de seguridad.
- Necesitas romper un boundary de arquitectura.
- Una decisión afecta el alcance de v1.0.0.
- Excel COM o Power BI no se pueden validar en el entorno.

No sigas “a ciegas” para parecer productivo. Es mejor una pausa corta que un
commit malo.

# Panel analítico — Excel + Power BI

Este documento describe la capa analítica de Practilizate. No reemplaza al
pipeline: lo complementa con evidencia concreta para defender niveles
**Analítica** en Excel, Power BI, SQL y análisis de datos.

## 1. Excel con tablas dinámicas

El pipeline sigue generando `data/processed/practilizate.xlsx` con las 8 hojas
originales. La capa analítica produce un workbook adicional:

```text
data/processed/practilizate_analitica.xlsm
```

### Qué agrega

- `Skills_Long`: una fila por oferta-habilidad, a partir de la columna
  `Habilidades` (separada por `;`).
- `Carreras_Long`: una fila por oferta-carrera, a partir de la columna
  `Carreras`.
- `Dashboard`:
  - 5 KPI cards: ofertas, vigentes, por vencer, subvención promedio y calidad
    promedio.
  - 3 tablas dinámicas:
    - `PT_Empresas`: ofertas por empresa.
    - `PT_Estado`: ofertas por estado y modalidad.
    - `PT_Skills`: habilidades más pedidas.
- `Segmentaciones`: 3 slicers conectados a `PT_Empresas`, `PT_Estado` y
  `PT_Skills`; el filtro se propaga a las tres tablas dinámicas.
- `Graficos`: 3 gráficos conectados a las tablas dinámicas.
- Power Query:
  - `Ofertas_PQ`: conexión a la tabla `Datos`.
  - `Skills_PQ`: conexión a `Skills_Long`.
- Módulo VBA embebido y documentado en `excel/vba/ModPractilizate.bas`:
  - `RefrescarTodo`
  - `ExportarDashboardPDF`
  - `LimpiarFiltros`
  - `FiltrarVigentes`
  - `ActualizarPortada`

### Cómo generarlo

```powershell
# Requiere Excel instalado y pywin32 en el Python que ejecuta el script.
python scripts/build_excel_panel.py
```

Salida esperada:

```text
OK: ...\data\processed\practilizate_analitica.xlsm
OK: ...\artifacts\analytics\excel_panel.json
sheets=13 pivots=3 queries=2 slicers=3 charts=3 vba=True
```

### Macros VBA

El script habilita temporalmente `AccessVBOM` en el registro de Office,
importa `excel/vba/ModPractilizate.bas`, guarda el `.xlsm` y restaura el valor
anterior. El resultado queda verificado en `artifacts/analytics/excel_panel.json`
(`vba_embedded: true`). Si la política de la máquina bloquea la importación, el
`.bas` sigue disponible para importarlo a mano:

1. Abre `practilizate_analitica.xlsm`.
2. `Alt + F11` → `Archivo` → `Importar archivo...`.
3. Selecciona `excel/vba/ModPractilizate.bas`.
4. Guarda como `.xlsm`.

### Slicers

El build crea las tres segmentaciones en la hoja `Segmentaciones` y las conecta
a sus tablas dinámicas. `artifacts/analytics/excel_panel.json` registra
`pivots=3`, `slicers=3`, `queries=2`, `charts=3` y `vba_embedded=true`.

## 2. Power BI con DAX

El modelo `powerbi/practilizate.SemanticModel` tiene 34 medidas, 15 en la
carpeta `Analitica`:

| Medida | Técnica DAX |
|---|---|
| `Ranking Empresas` | `RANKX`, `ALL` |
| `Subvención Mediana` | `MEDIAN` |
| `Subvención Percentil 90` | `PERCENTILE.INC` |
| `% Vigentes` | `DIVIDE` |
| `Ofertas Top 10 Empresas` | `CALCULATE`, `TOPN`, `ALL` |
| `Calidad Percentil 10` | `PERCENTILE.INC` |
| `Empresas con Subvención` | `CALCULATE`, `DISTINCTCOUNT`, `NOT ISBLANK` |
| `Brecha Subvención vs Mediana` | medidas compuestas |
| `Ofertas YTD` | `TOTALYTD` |
| `Ofertas Mes Anterior` | `DATEADD` |
| `Variación MoM` | `DIVIDE`, `DATEADD` |
| `Ofertas Últimos 3 Meses` | `DATESINPERIOD` |
| `Subvención Mediana YTD` | `DATESYTD` |
| `% Ofertas con Subvención` | `DIVIDE`, `CALCULATE` |
| `Ofertas por Vencimiento` | `USERELATIONSHIP` |

El modelo incluye una tabla `Calendario` calculada con `SELECTCOLUMNS` y
`dataCategory: Time`, relaciones activa/inactiva con `published_at` y
`deadline_at`, el rol RLS `SoloVigentes` y dos bookmarks (`Resumen ejecutivo`,
`Rendimiento`). El reporte tiene 8 páginas: seis de análisis, una de detalle por
empresa con drillthrough y una de rendimiento con el benchmark de SQL.

### Cómo verificarlo

1. Abre `powerbi/practilizate.pbip` en Power BI Desktop.
2. Confirma que el modelo carga y actualiza el CSV sin errores.
3. En el panel de campos, busca la carpeta `Analitica`.
4. En `Modelado > Ver como`, prueba el rol `SoloVigentes`.
5. Haz clic derecho en una empresa del gráfico y abre `Detalle por empresa`.
6. Abre el panel de bookmarks y alterna `Resumen ejecutivo` / `Rendimiento`.

### Estado

Todo lo anterior está implementado y validado abriendo el PBIP en Power BI
Desktop: el reporte renderiza 389 ofertas, 83 empresas, 65 carreras, 24
habilidades y 97.7% de calidad.

## 3. Evidencia para el CV

Con estos artefactos puedes defender:

- “Automaticé un libro Excel con Power Query, 3 tablas dinámicas y 3 gráficos
  para analizar 389 ofertas de prácticas.”
- “Implementé 34 medidas DAX (RANKX, PERCENTILE.INC, TOPN, DIVIDE, TOTALYTD,
  DATEADD, DATESINPERIOD), una tabla de fechas, drillthrough, bookmarks y RLS
  en un modelo Power BI.”
- “Generé un `.xlsm` con 3 tablas dinámicas, 3 gráficos, 3 slicers, 2 consultas
  Power Query y macros VBA embebidas.”
- “Separé habilidades y carreras en tablas largas para habilitar análisis
  multivalor sin duplicar ofertas.”
- “Documenté el benchmark de SQL y el análisis estadístico con sus límites.”

## 4. Regeneración y archivos

```text
scripts/build_excel_panel.py       # genera el .xlsm
excel/vba/ModPractilizate.bas         # macros para importar
docs/excel-powerbi.md        # este documento
data/processed/practilizate_analitica.xlsm
powerbi/practilizate.SemanticModel/definition/tables/Ofertas.tmdl
powerbi/practilizate.SemanticModel/definition/roles/SoloVigentes.tmdl
```

El `.xlsx` original no se modifica y sigue siendo el artefacto que validan los
tests E2E.

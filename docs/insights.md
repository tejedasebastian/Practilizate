# Hallazgos del mercado de prácticas

**Snapshot:** 2026-10-30 · **Ofertas:** 389 · **Empresas:** 83 · **Carreras:** 65 · **Habilidades:** 24

Análisis exploratorio del snapshot público de practicas.pe. No es un panel
longitudinal ni un experimento: las asociaciones son descriptivas y no
implican causalidad.

## Resumen

- La subvención mediana es **S/ 1,230** (IC 95% S/ 1,230–S/ 1,230), con **156** ofertas que declaran monto (40.1%).
- **Excel** aparece en 179 ofertas y **Power BI** en 102; son las habilidades técnicas más transversales del snapshot.
- **58.4%** de las ofertas se concentra en 10 empresas; el Gini es 0.63 y el número efectivo de empresas 12.9.
- **330** ofertas están por vencer (7 días o menos), **30** siguen vigentes y **29** ya vencieron; la mediana de días para vencer es 4.

![Distribución de subvención](../artifacts/analytics/salary_distribution.png)

## Subvención

| Métrica | Valor |
|---|---:|
| Ofertas con monto | 156 |
| Media | S/ 1,253 |
| Mediana | S/ 1,230 |
| P25 / P75 | S/ 1,230 / S/ 1,230 |
| P90 | S/ 1,500 |
| Desviación estándar | S/ 94 |
| Moda | S/ 1,230 (76.9%) |
| Outliers IQR | 36 (23.1%) |

La media supera a la mediana, señal de una cola derecha. Por eso el dashboard
usa mediana y percentiles, no solo el promedio. La subvención está fuertemente
estandarizada: 76.9% de las ofertas declara exactamente
S/ 1,230; por eso el intervalo bootstrap de la mediana colapsa.

### Por asistencia

| Asistencia | Ofertas | Mediana | Media |
|---|---:|---:|---:|
| Híbrido | 5 | S/ 1,130 | S/ 1,170 |
| Presencial | 151 | S/ 1,230 | S/ 1,256 |

Contraste Mann-Whitney entre **Híbrido** y **Presencial**: U=158.5, p=0.003. El grupo más pequeño es **Híbrido** (n=5); el resultado es exploratorio.

Kruskal-Wallis de subvención entre carreras con al menos 5 ofertas: H=33.12, p=0.001, 13 grupos. Las celdas son pequeñas; no se usa para afirmar diferencias salariales causales.

## Habilidades

| # | Habilidad | Ofertas |
|---:|---|---:|
| 1 | Excel | 179 |
| 2 | Power BI | 102 |
| 3 | Contabilidad | 78 |
| 4 | Comunicación | 48 |
| 5 | SQL | 42 |
| 6 | Python | 36 |
| 7 | Automatización | 35 |
| 8 | SAP | 25 |
| 9 | Estadística | 21 |
| 10 | Redes | 15 |

![Habilidades más solicitadas](../artifacts/analytics/skill_demand.png)

La tabla carrera × habilidad (top 6 × top 8) tiene chi-cuadrado=328.3, p=0.0000, V de Cramér=0.25. El 10% de las celdas esperadas tiene menos de 5 casos, así que la prueba es solo una señal exploratoria.

## Concentración de empresas

- Top 10: **58.4%** de las ofertas.
- HHI: **0.078**; número efectivo: **12.9**.
- Gini: **0.63**.

| # | Empresa | Ofertas |
|---:|---|---:|
| 1 | SUNAT | 94 |
| 2 | CLARO | 30 |
| 3 | CAJA HUANCAYO | 20 |
| 4 | SIS | 17 |
| 5 | SANNA | 13 |
| 6 | MAPFRE | 12 |
| 7 | CORPORACIÓN PRIMAX | 12 |
| 8 | INDECOPI | 12 |
| 9 | BANCO CENTRAL DE RESERVA(BCRP) | 9 |
| 10 | CENCOSUD | 8 |

![Concentración de empresas](../artifacts/analytics/company_concentration.png)

## Serie semanal y pronóstico

- Semanas observadas: **16**.
- Última semana: **171** ofertas.
- Media de las últimas 4 semanas: **66**.
- Pronóstico lineal próximas 2 semanas: **72** y **78**.
- Backtest (4 semanas): MAE=51.1 vs baseline naive=56.5.

![Serie semanal](../artifacts/analytics/weekly_trend.png)

El pronóstico es una referencia lineal, no un modelo de producción. La última
semana concentra una parte importante del snapshot y el backtest solo cubre
cuatro semanas; cualquier extrapolación debe leerse con cautela.

## Calidad

- Quality score medio: **97.7%**; mediana: **100.0%**.
- Ofertas con score ≥ 90%: **97.4%**.
- Mediana con subvención: **94.1%**; sin subvención: **100.0%**.
- Mann-Whitney: U=13970.0, p=0.0000.

![Calidad y subvención](../artifacts/analytics/quality_by_salary.png)

## Vencimientos

| Estado | Ofertas |
|---|---:|
| expiring_soon | 330 |
| active | 30 |
| expired | 29 |

## Limitaciones

- Una sola fecha de corte: no hay serie histórica de ofertas ni de subvenciones.
- La subvención faltante no es aleatoria; comparar con y sin monto puede sesgar.
- Una oferta puede pertenecer a varias carreras y habilidades, por lo que las
  pruebas de asociación son exploratorias, no independientes.
- El pronóstico lineal se valida con cuatro semanas; no captura estacionalidad.
- Los avisos son datos públicos de terceros; no se verifica su veracidad.

## Reproducibilidad

```powershell
python scripts/run_market_analysis.py
pytest tests/e2e
```

El JSON con todas las cifras está en `artifacts/analytics/insights.json`; las
figuras y la notebook se regeneran con el mismo comando.

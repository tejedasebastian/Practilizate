# SQL analytics

Resultados generados por `scripts/run_sql_analytics.py` contra el snapshot
`practilizate`. Todas las cifras provienen del modelo estrella; no
hay valores escritos a mano.

## Cobertura

| Métrica | Valor |
|---|---:|
| Ofertas | 389 |
| Empresas | 83 |
| Carreras | 65 |
| Habilidades | 24 |
| Ofertas con subvención | 156 |

## Ranking de empresas

| # | Empresa | Ofertas | Vigentes | Calidad | Participación |
|---:|---|---:|---:|---:|---:|
| 1 | SUNAT | 94 | 0 | 95.1% | 24.2% |
| 2 | CLARO | 30 | 0 | 99.0% | 7.7% |
| 3 | CAJA HUANCAYO | 20 | 0 | 93.8% | 5.1% |
| 4 | SIS | 17 | 0 | 99.3% | 4.4% |
| 5 | SANNA | 13 | 0 | 99.5% | 3.3% |
| 6 | CORPORACIÓN PRIMAX | 12 | 0 | 98.4% | 3.1% |
| 7 | INDECOPI | 12 | 12 | 100.0% | 3.1% |
| 8 | MAPFRE | 12 | 0 | 100.0% | 3.1% |
| 9 | BANCO CENTRAL DE RESERVA(BCRP) | 9 | 0 | 95.1% | 2.3% |
| 10 | CENCOSUD | 8 | 0 | 100.0% | 2.1% |

## Habilidades más pedidas

| # | Habilidad | Ofertas | Participación |
|---:|---|---:|---:|
| 1 | Excel | 179 | 46.0% |
| 2 | Power BI | 102 | 26.2% |
| 3 | Contabilidad | 78 | 20.1% |
| 4 | Comunicación | 48 | 12.3% |
| 5 | SQL | 42 | 10.8% |
| 6 | Python | 36 | 9.2% |
| 7 | Automatización | 35 | 9.0% |
| 8 | SAP | 25 | 6.4% |
| 9 | Estadística | 21 | 5.4% |
| 10 | Redes | 15 | 3.9% |

## Subvención por modalidad

| Modalidad | Asistencia | Ofertas | Promedio | Mediana |
|---|---|---:|---:|---:|
| Preprofesional | Híbrido | 5 | S/ 1,170 | S/ 1,130 |
| Preprofesional | Presencial | 150 | S/ 1,256 | S/ 1,230 |
| Profesional | Presencial | 1 | S/ 1,230 | S/ 1,230 |

## Serie semanal

| Semana | Ofertas | Media móvil 4 semanas | Acumulado |
|---|---:|---:|---:|
| 2026-07-13 | 1 | 1.0 | 1 |
| 2026-07-20 | 2 | 1.5 | 3 |
| 2026-07-27 | 2 | 1.67 | 5 |
| 2026-08-03 | 13 | 4.5 | 18 |
| 2026-08-10 | 2 | 4.75 | 20 |
| 2026-08-17 | 1 | 4.5 | 21 |
| 2026-08-24 | 13 | 7.25 | 34 |
| 2026-08-31 | 16 | 8.0 | 50 |
| 2026-09-07 | 4 | 8.5 | 54 |
| 2026-09-14 | 18 | 12.75 | 72 |
| 2026-09-21 | 32 | 17.5 | 104 |
| 2026-09-28 | 19 | 18.25 | 123 |
| 2026-10-05 | 1 | 17.5 | 124 |
| 2026-10-12 | 29 | 20.25 | 153 |
| 2026-10-19 | 65 | 28.5 | 218 |
| 2026-10-26 | 171 | 66.5 | 389 |

## Duplicados auditables

El snapshot contiene **17** grupos de título + empresa + vencimiento repetidos. Se mantienen visibles para auditoría; no se borran.

## Benchmark del índice

La tabla base tiene pocas filas, por lo que PostgreSQL prefiere un scan
secuencial. El benchmark replica la tabla 1,000 veces en una tabla temporal
para comparar el plan antes y después del índice compuesto:

```text
Limit  (cost=10174.40..10176.73 rows=20 width=12) (actual time=50.479..55.048 rows=20 loops=1)
  Buffers: shared hit=2418 read=896
  ->  Gather Merge  (cost=10174.40..37691.92 rows=235848 width=12) (actual time=50.477..55.042 rows=20 loops=1)
        Workers Planned: 2
        Workers Launched: 2
        Buffers: shared hit=2418 read=896
        ->  Sort  (cost=9174.37..9469.18 rows=117924 width=12) (actual time=45.271..45.272 rows=20 loops=3)
              Sort Key: deadline_at
              Sort Method: top-N heapsort  Memory: 25kB
              Buffers: shared hit=2418 read=896
              Worker 0:  Sort Method: top-N heapsort  Memory: 25kB
              Worker 1:  Sort Method: top-N heapsort  Memory: 25kB
              ->  Parallel Seq Scan on bench_fact_ofertas  (cost=0.00..6036.46 rows=117924 width=12) (actual time=0.062..37.427 rows=110000 loops=3)
                    Filter: ((deadline_at >= '2026-10-29'::date) AND (deadline_at <= '2026-11-10'::date) AND (status = 'expiring_soon'::text))
                    Rows Removed by Filter: 19667
                    Buffers: shared hit=2304 read=896
Planning:
  Buffers: shared hit=11
Planning Time: 0.142 ms
Execution Time: 55.119 ms

Limit  (cost=0.42..1.62 rows=20 width=12) (actual time=0.049..0.058 rows=20 loops=1)
  Buffers: shared hit=4 read=3
  ->  Index Scan using ix_bench_status_deadline on bench_fact_ofertas  (cost=0.42..16921.64 rows=281658 width=12) (actual time=0.048..0.056 rows=20 loops=1)
        Index Cond: ((status = 'expiring_soon'::text) AND (deadline_at >= '2026-10-29'::date) AND (deadline_at <= '2026-11-10'::date))
        Buffers: shared hit=4 read=3
Planning:
  Buffers: shared hit=18 read=1
Planning Time: 0.268 ms
Execution Time: 0.075 ms

```

## Tiempos

| Consulta | Filas | Tiempo (ms) |
|---|---:|---:|
| `company_ranking` | 83 | 3.65 |
| `salary_stats` | 16 | 5.41 |
| `salary_by_modality` | 3 | 1.95 |
| `weekly_trend` | 16 | 1.48 |
| `skill_demand` | 24 | 2.23 |
| `duplicate_candidates` | 17 | 2.71 |
| `quality_by_company` | 83 | 3.09 |
| `status_share` | 3 | 1.07 |
| `company_metrics` | 83 | 1.24 |
| `ranking_function` | 46 | 2.46 |

## Limitaciones

- Es un snapshot de un día; no mide estacionalidad ni causalidad.
- La subvención solo existe en una parte de las ofertas y se acota a S/ 12,000.
- El benchmark usa una tabla sintética para evaluar el índice; no cambia el
  modelo ni las tablas del pipeline.

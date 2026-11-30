-- Performance benchmark for the deadline query.
-- The base snapshot has 389 rows, so PostgreSQL correctly prefers a sequential
-- scan. To show the effect of an index we replicate the fact table 1,000 times
-- in a throwaway table and compare the plan before and after the composite
-- index. The table is dropped at the end; nothing in the model is modified.

drop table if exists bench_fact_ofertas;

create table bench_fact_ofertas as
select
    f.offer_id * 100000 + g.series as offer_id,
    f.status,
    f.deadline_at,
    f.company_id
from fact_ofertas f
cross join generate_series(1, 1000) as g (series);

analyze bench_fact_ofertas;

explain (analyze, buffers, format text)
select offer_id, deadline_at
from bench_fact_ofertas
where status = 'expiring_soon'
  and deadline_at between date '2026-10-29' and date '2026-11-10'
order by deadline_at
limit 20;

create index ix_bench_status_deadline
    on bench_fact_ofertas (status, deadline_at);

analyze bench_fact_ofertas;

explain (analyze, buffers, format text)
select offer_id, deadline_at
from bench_fact_ofertas
where status = 'expiring_soon'
  and deadline_at between date '2026-10-29' and date '2026-11-10'
order by deadline_at
limit 20;

drop table if exists bench_fact_ofertas;

-- Materialized views for dashboard reads.

drop materialized view if exists mv_company_metrics;

create materialized view mv_company_metrics as
select
    e.name as company,
    count(*)::int as offers,
    count(*) filter (where f.status = 'active')::int as active_offers,
    count(*) filter (where f.salary_amount is not null)::int as offers_with_salary,
    round(avg(f.salary_amount) filter (where f.salary_amount between 1 and 12000), 2)
        as average_salary,
    round(avg(f.quality_score), 4) as avg_quality
from fact_ofertas f
join dim_empresa e on e.company_id = f.company_id
group by e.name;

create unique index ux_mv_company_metrics_company
    on mv_company_metrics (company);


drop materialized view if exists mv_dashboard_ofertas;

create materialized view mv_dashboard_ofertas as
select *
from v_dashboard_ofertas;

create unique index ux_mv_dashboard_ofertas_offer
    on mv_dashboard_ofertas (offer_id);

create index ix_mv_dashboard_ofertas_company
    on mv_dashboard_ofertas (company);

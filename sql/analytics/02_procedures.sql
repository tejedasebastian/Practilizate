-- Reusable ranking function and refresh procedure.

create or replace function fn_company_ranking(min_offers integer default 1)
returns table (
    rank integer,
    company text,
    offers integer,
    active_offers integer,
    avg_quality numeric,
    share numeric
)
language sql
stable
as $$
    with company_offers as (
        select
            coalesce(e.name, 'Sin empresa') as company,
            count(*)::int as offers,
            count(*) filter (where f.status = 'active')::int as active_offers,
            round(avg(f.quality_score), 4) as avg_quality
        from fact_ofertas f
        left join dim_empresa e on e.company_id = f.company_id
        group by coalesce(e.name, 'Sin empresa')
    ),
    ranked as (
        select
            dense_rank() over (order by offers desc, company) as position,
            company,
            offers,
            active_offers,
            avg_quality,
            offers::numeric / sum(offers) over () as share
        from company_offers
        where offers >= min_offers
    )
    select
        position::integer,
        company,
        offers,
        active_offers,
        avg_quality,
        round(share, 4)
    from ranked
    order by position, company;
$$;


create or replace procedure sp_refresh_company_metrics()
language plpgsql
as $$
begin
    refresh materialized view concurrently mv_company_metrics;
end;
$$;


create or replace procedure sp_refresh_dashboard_snapshot()
language plpgsql
as $$
begin
    refresh materialized view concurrently mv_company_metrics;
    refresh materialized view concurrently mv_dashboard_ofertas;
end;
$$;

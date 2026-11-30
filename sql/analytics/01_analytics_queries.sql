-- Analytics views for the Practilizate star schema.
-- They are read-only and can be recreated at any time.

create or replace view v_company_ranking as
with company_offers as (
    select
        coalesce(e.company_id, 0) as company_id,
        coalesce(e.name, 'Sin empresa') as company,
        count(*)::int as offers,
        count(*) filter (where f.status = 'active')::int as active_offers,
        round(avg(f.quality_score), 4) as avg_quality
    from fact_ofertas f
    left join dim_empresa e on e.company_id = f.company_id
    group by coalesce(e.company_id, 0), coalesce(e.name, 'Sin empresa')
),
ranked as (
    select
        rank() over (order by offers desc, company) as rank,
        company_id,
        company,
        offers,
        active_offers,
        avg_quality,
        offers::numeric / sum(offers) over () as share
    from company_offers
)
select
    rank,
    company_id,
    company,
    offers,
    active_offers,
    avg_quality,
    round(share, 4) as share
from ranked
order by rank;


create or replace view v_salary_stats as
with salary_offers as (
    select
        c.name as career,
        f.salary_amount
    from fact_ofertas f
    join bridge_oferta_carrera bc on bc.offer_id = f.offer_id
    join dim_carrera c on c.career_id = bc.career_id
    where f.salary_amount is not null
      and f.salary_amount between 1 and 12000
)
select
    career,
    count(*)::int as offers_with_salary,
    round(avg(salary_amount), 2) as average_salary,
    percentile_cont(0.25) within group (order by salary_amount) as p25,
    percentile_cont(0.50) within group (order by salary_amount) as p50,
    percentile_cont(0.75) within group (order by salary_amount) as p75,
    percentile_cont(0.90) within group (order by salary_amount) as p90,
    min(salary_amount) as minimum_salary,
    max(salary_amount) as maximum_salary
from salary_offers
group by career
having count(*) >= 3
order by career;


create or replace view v_salary_by_modality as
with salary_offers as (
    select
        coalesce(m.name, 'Sin modalidad') as modality,
        coalesce(a.name, 'Sin asistencia') as attendance,
        f.salary_amount
    from fact_ofertas f
    left join dim_modalidad m on m.modality_id = f.modality_id
    left join dim_asistencia a on a.attendance_id = f.attendance_id
    where f.salary_amount is not null
      and f.salary_amount between 1 and 12000
)
select
    modality,
    attendance,
    count(*)::int as offers_with_salary,
    round(avg(salary_amount), 2) as average_salary,
    percentile_cont(0.50) within group (order by salary_amount) as median_salary
from salary_offers
group by modality, attendance
order by modality, attendance;


create or replace view v_weekly_trend as
with weekly as (
    select
        date_trunc('week', published_at)::date as week_start,
        count(*)::int as offers
    from fact_ofertas
    where published_at is not null
    group by 1
)
select
    week_start,
    offers,
    round(avg(offers) over (order by week_start rows between 3 preceding and current row), 2)
        as rolling_4w,
    sum(offers) over (order by week_start) as cumulative_offers
from weekly
order by week_start;


create or replace view v_skill_demand as
with skill_offers as (
    select
        h.name as skill,
        count(distinct bh.offer_id)::int as offers
    from bridge_oferta_habilidad bh
    join dim_habilidad h on h.skill_id = bh.skill_id
    group by h.name
),
ranked as (
    select
        dense_rank() over (order by offers desc, skill) as rank,
        skill,
        offers,
        offers::numeric / (select count(*) from fact_ofertas) as share
    from skill_offers
)
select
    rank,
    skill,
    offers,
    round(share, 4) as share
from ranked
order by rank;


create or replace view v_duplicate_candidates as
select
    lower(trim(f.title)) as normalized_title,
    coalesce(e.name, '') as company,
    f.deadline_at,
    count(*)::int as duplicate_count,
    string_agg(f.offer_id::text, ', ' order by f.offer_id) as offer_ids
from fact_ofertas f
left join dim_empresa e on e.company_id = f.company_id
group by 1, 2, 3
having count(*) > 1
order by duplicate_count desc, normalized_title;


create or replace view v_quality_by_company as
select
    e.name as company,
    count(*)::int as offers,
    round(avg(f.quality_score), 4) as avg_quality,
    round(min(f.quality_score), 4) as min_quality,
    count(*) filter (where f.quality_score < 0.9)::int as low_quality_offers
from fact_ofertas f
join dim_empresa e on e.company_id = f.company_id
group by e.name
order by avg_quality asc, offers desc;


create or replace view v_status_share as
select
    status,
    count(*)::int as offers,
    round(count(*)::numeric / sum(count(*)) over (), 4) as share
from fact_ofertas
group by status
order by offers desc;

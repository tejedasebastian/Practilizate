-- Audit trail for status changes in the fact table.
-- The trigger keeps the offer history without blocking the pipeline.

create table if not exists audit_fact_ofertas (
    audit_id bigserial primary key,
    offer_id bigint not null,
    action text not null check (action in ('INSERT', 'UPDATE', 'DELETE')),
    old_status text,
    new_status text,
    changed_at timestamptz not null default now(),
    changed_by text not null default current_user
);

create index if not exists ix_audit_fact_ofertas_offer
    on audit_fact_ofertas (offer_id, changed_at desc);

create or replace function fn_audit_fact_ofertas()
returns trigger
language plpgsql
as $$
begin
    if tg_op = 'INSERT' then
        insert into audit_fact_ofertas (offer_id, action, old_status, new_status)
        values (new.offer_id, 'INSERT', null, new.status);
        return new;
    elsif tg_op = 'UPDATE' then
        if old.status is distinct from new.status then
            insert into audit_fact_ofertas (offer_id, action, old_status, new_status)
            values (new.offer_id, 'UPDATE', old.status, new.status);
        end if;
        return new;
    elsif tg_op = 'DELETE' then
        insert into audit_fact_ofertas (offer_id, action, old_status, new_status)
        values (old.offer_id, 'DELETE', old.status, null);
        return old;
    end if;
    return null;
end;
$$;

drop trigger if exists trg_audit_fact_ofertas on fact_ofertas;

create trigger trg_audit_fact_ofertas
after insert or update or delete on fact_ofertas
for each row
execute function fn_audit_fact_ofertas();

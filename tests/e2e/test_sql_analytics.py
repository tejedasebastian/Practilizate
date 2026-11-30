from __future__ import annotations

import re
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine

REPO_ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = REPO_ROOT / "sql" / "analytics"


def statements(path: Path) -> list[str]:
    """Split a SQL file without breaking dollar-quoted function bodies."""
    sql = path.read_text(encoding="utf-8")
    sql = re.sub(r"--[^\n]*", "", sql)
    parts: list[str] = []
    buffer: list[str] = []
    dollar_tag: str | None = None
    for line in sql.splitlines(keepends=True):
        if dollar_tag is None:
            match = re.search(r"\$[a-zA-Z_]*\$", line)
            if match:
                dollar_tag = match.group(0)
            if ";" in line:
                head, _, tail = line.partition(";")
                buffer.append(head)
                statement = "".join(buffer).strip()
                if statement:
                    parts.append(statement)
                buffer = [tail] if tail.strip() else []
                continue
        else:
            if dollar_tag in line:
                dollar_tag = None
        buffer.append(line)
    tail = "".join(buffer).strip()
    if tail:
        parts.append(tail)
    return parts


def execute_file(connection, name: str) -> None:
    for statement in statements(SQL_DIR / name):
        connection.execute(text(statement))


@pytest.fixture(scope="module")
def analytics_schema(e2e_db: Engine):
    with e2e_db.begin() as connection:
        execute_file(connection, "01_analytics_queries.sql")
        execute_file(connection, "02_procedures.sql")
        execute_file(connection, "03_triggers_audit.sql")
        execute_file(connection, "04_materialized_view.sql")
    yield e2e_db


def test_company_ranking_is_ordered_and_complete(analytics_schema: Engine) -> None:
    with analytics_schema.connect() as connection:
        rows = connection.execute(
            text("select rank, company, offers, share from v_company_ranking order by rank")
        ).all()
        total = connection.execute(text("select count(*) from fact_ofertas")).scalar_one()

    assert rows
    assert [row.rank for row in rows] == list(range(1, len(rows) + 1))
    assert sum(row.offers for row in rows) == total
    assert all(rows[index].offers >= rows[index + 1].offers for index in range(len(rows) - 1))
    assert abs(sum(float(row.share) for row in rows) - 1.0) < 0.01


def test_salary_stats_and_skill_demand(analytics_schema: Engine) -> None:
    with analytics_schema.connect() as connection:
        salary = (
            connection.execute(text("select * from v_salary_stats order by career"))
            .mappings()
            .all()
        )
        skills = (
            connection.execute(text("select * from v_skill_demand order by rank")).mappings().all()
        )

    assert salary
    assert skills
    for row in salary:
        assert row["p25"] <= row["p50"] <= row["p75"] <= row["p90"]
    assert [row["rank"] for row in skills] == list(range(1, len(skills) + 1))
    assert skills[0]["offers"] >= skills[-1]["offers"]


def test_duplicate_candidates_are_auditable(analytics_schema: Engine) -> None:
    with analytics_schema.connect() as connection:
        rows = connection.execute(text("select * from v_duplicate_candidates")).mappings().all()

    assert all(row["duplicate_count"] > 1 for row in rows)


def test_audit_trigger_records_insert_and_update(analytics_schema: Engine) -> None:
    with analytics_schema.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text(
                    "insert into fact_ofertas "
                    "(offer_id, title, salary_amount, published_at, deadline_at, status, url, "
                    "quality_score) values "
                    "(:id, 'Oferta de prueba', 800, '2026-10-01', '2026-11-01', "
                    "'active', 'https://example.test/audit', 0.9)"
                ),
                {"id": 999_999_999},
            )
            connection.execute(
                text("update fact_ofertas set status = 'expired' where offer_id = :id"),
                {"id": 999_999_999},
            )
            audit = connection.execute(
                text(
                    "select action, old_status, new_status from audit_fact_ofertas "
                    "where offer_id = :id order by audit_id"
                ),
                {"id": 999_999_999},
            ).all()
        finally:
            transaction.rollback()

    assert [row.action for row in audit] == ["INSERT", "UPDATE"]
    assert audit[1].old_status == "active"
    assert audit[1].new_status == "expired"


def test_materialized_view_and_ranking_function(analytics_schema: Engine) -> None:
    with analytics_schema.begin() as connection:
        connection.execute(text("refresh materialized view mv_company_metrics"))
    with analytics_schema.connect() as connection:
        companies = (
            connection.execute(
                text("select * from mv_company_metrics order by offers desc limit 5")
            )
            .mappings()
            .all()
        )
        ranked = (
            connection.execute(text("select * from fn_company_ranking(2) order by rank limit 10"))
            .mappings()
            .all()
        )

    assert companies
    assert companies[0]["offers"] >= companies[-1]["offers"]
    assert ranked
    assert all(row["offers"] >= 2 for row in ranked)


def test_sql_files_are_documented() -> None:
    expected = {
        "01_analytics_queries.sql",
        "02_procedures.sql",
        "03_triggers_audit.sql",
        "04_materialized_view.sql",
        "05_performance.sql",
    }
    assert expected <= {path.name for path in SQL_DIR.glob("*.sql")}
    for name in expected:
        content = (SQL_DIR / name).read_text(encoding="utf-8")
        assert content.strip()

"""Run the Practilizate analytics SQL and write reproducible evidence.

The script applies the read-only views, the ranking function, the audit trigger,
and the materialized views to the target database, then exports the results,
timings, and the before/after index benchmark.

Usage:
    python scripts/run_sql_analytics.py
    python scripts/run_sql_analytics.py --database-url postgresql+psycopg://...
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = PROJECT_ROOT / "sql" / "analytics"
DEFAULT_URL = "postgresql+psycopg://practilizate:practilizate@localhost:5433/practilizate"
DEFAULT_OUTPUT = PROJECT_ROOT / "artifacts" / "analytics"
DOC_PATH = PROJECT_ROOT / "docs" / "sql-analytics.md"


def _split_sql(sql: str) -> list[str]:
    """Split semicolon-delimited SQL, preserving dollar-quoted bodies."""
    parts: list[str] = []
    buffer: list[str] = []
    dollar_tag: str | None = None
    sql = re.sub(r"--[^\n]*", "", sql)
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


def _jsonable(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def _rows(connection: Connection, sql: str) -> tuple[list[dict[str, Any]], float]:
    started = time.perf_counter()
    result = connection.execute(text(sql)).mappings().all()
    elapsed = (time.perf_counter() - started) * 1000
    return [{key: _jsonable(value) for key, value in row.items()} for row in result], elapsed


def _apply_files(connection: Connection) -> list[str]:
    applied: list[str] = []
    for name in (
        "01_analytics_queries.sql",
        "02_procedures.sql",
        "03_triggers_audit.sql",
        "04_materialized_view.sql",
    ):
        for statement in _split_sql((SQL_DIR / name).read_text(encoding="utf-8")):
            connection.exec_driver_sql(statement)
        applied.append(name)
    return applied


VIEWS = {
    "company_ranking": (
        "select rank, company, offers, active_offers, avg_quality, share "
        "from v_company_ranking order by rank"
    ),
    "salary_stats": "select * from v_salary_stats order by career",
    "salary_by_modality": ("select * from v_salary_by_modality order by modality, attendance"),
    "weekly_trend": "select * from v_weekly_trend order by week_start",
    "skill_demand": "select * from v_skill_demand order by rank",
    "duplicate_candidates": (
        "select * from v_duplicate_candidates order by duplicate_count desc, normalized_title"
    ),
    "quality_by_company": "select * from v_quality_by_company order by avg_quality asc",
    "status_share": "select * from v_status_share order by offers desc",
    "company_metrics": "select * from mv_company_metrics order by offers desc",
    "ranking_function": "select * from fn_company_ranking(2) order by rank",
}

SUMMARY_QUERIES = {
    "offers": "select count(*) from fact_ofertas",
    "companies": "select count(*) from dim_empresa",
    "careers": "select count(*) from dim_carrera",
    "skills": "select count(*) from dim_habilidad",
    "offers_with_salary": "select count(*) from fact_ofertas where salary_amount is not null",
}


def _benchmark(connection: Connection) -> dict[str, Any]:
    statements = _split_sql((SQL_DIR / "05_performance.sql").read_text(encoding="utf-8"))
    plans: list[list[str]] = []
    timings: list[float] = []
    for statement in statements:
        started = time.perf_counter()
        if statement.lstrip().lower().startswith("explain"):
            rows = connection.exec_driver_sql(statement).all()
            plans.append([row[0] for row in rows])
        else:
            connection.exec_driver_sql(statement)
        timings.append((time.perf_counter() - started) * 1000)
    return {
        "statements": len(statements),
        "plans": plans,
        "timings_ms": [round(value, 2) for value in timings],
    }


def _write_checksums(directory: Path) -> str:
    entries = []
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.name == "checksums.sha256":
            continue
        entries.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
    payload = "\n".join(entries) + "\n"
    (directory / "checksums.sha256").write_text(payload, encoding="utf-8", newline="\n")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _markdown(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# SQL analytics",
        "",
        "Resultados generados por `scripts/run_sql_analytics.py` contra el snapshot",
        f"`{payload['database']}`. Todas las cifras provienen del modelo estrella; no",
        "hay valores escritos a mano.",
        "",
        "## Cobertura",
        "",
        "| Métrica | Valor |",
        "|---|---:|",
        f"| Ofertas | {summary['offers']:,} |",
        f"| Empresas | {summary['companies']:,} |",
        f"| Carreras | {summary['careers']:,} |",
        f"| Habilidades | {summary['skills']:,} |",
        f"| Ofertas con subvención | {summary['offers_with_salary']:,} |",
        "",
        "## Ranking de empresas",
        "",
        "| # | Empresa | Ofertas | Vigentes | Calidad | Participación |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for row in payload["views"]["company_ranking"][:10]:
        lines.append(
            f"| {row['rank']} | {row['company']} | {row['offers']} | "
            f"{row['active_offers']} | {row['avg_quality']:.1%} | {row['share']:.1%} |"
        )
    lines += [
        "",
        "## Habilidades más pedidas",
        "",
        "| # | Habilidad | Ofertas | Participación |",
        "|---:|---|---:|---:|",
    ]
    for row in payload["views"]["skill_demand"][:10]:
        lines.append(f"| {row['rank']} | {row['skill']} | {row['offers']} | {row['share']:.1%} |")
    lines += [
        "",
        "## Subvención por modalidad",
        "",
        "| Modalidad | Asistencia | Ofertas | Promedio | Mediana |",
        "|---|---|---:|---:|---:|",
    ]
    for row in payload["views"]["salary_by_modality"]:
        lines.append(
            f"| {row['modality']} | {row['attendance']} | {row['offers_with_salary']} | "
            f"S/ {row['average_salary']:,.0f} | S/ {row['median_salary']:,.0f} |"
        )
    lines += [
        "",
        "## Serie semanal",
        "",
        "| Semana | Ofertas | Media móvil 4 semanas | Acumulado |",
        "|---|---:|---:|---:|",
    ]
    for row in payload["views"]["weekly_trend"]:
        lines.append(
            f"| {row['week_start']} | {row['offers']} | {row['rolling_4w']} | "
            f"{row['cumulative_offers']} |"
        )
    lines += [
        "",
        "## Duplicados auditables",
        "",
        f"El snapshot contiene **{len(payload['views']['duplicate_candidates'])}** grupos "
        "de título + empresa + vencimiento repetidos. Se mantienen visibles para "
        "auditoría; no se borran.",
        "",
        "## Benchmark del índice",
        "",
        "La tabla base tiene pocas filas, por lo que PostgreSQL prefiere un scan",
        "secuencial. El benchmark replica la tabla 1,000 veces en una tabla temporal",
        "para comparar el plan antes y después del índice compuesto:",
        "",
        "```text",
    ]
    for plan in payload["benchmark"]["plans"]:
        lines.extend(plan)
        lines.append("")
    lines += [
        "```",
        "",
        "## Tiempos",
        "",
        "| Consulta | Filas | Tiempo (ms) |",
        "|---|---:|---:|",
    ]
    for name, timing in payload["timings_ms"].items():
        rows = payload["row_counts"][name]
        lines.append(f"| `{name}` | {rows} | {timing:.2f} |")
    lines += [
        "",
        "## Limitaciones",
        "",
        "- Es un snapshot de un día; no mide estacionalidad ni causalidad.",
        "- La subvención solo existe en una parte de las ofertas y se acota a S/ 12,000.",
        "- El benchmark usa una tabla sintética para evaluar el índice; no cambia el",
        "  modelo ni las tablas del pipeline.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-url",
        default=os.environ.get("DATABASE_URL", DEFAULT_URL),
        help="SQLAlchemy URL of the target database.",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    engine = create_engine(args.database_url)
    payload: dict[str, Any] = {
        "database": args.database_url.rsplit("/", 1)[-1],
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "summary": {},
        "views": {},
        "row_counts": {},
        "timings_ms": {},
        "benchmark": {},
    }
    with engine.begin() as connection:
        payload["applied_files"] = _apply_files(connection)
        for name, sql in SUMMARY_QUERIES.items():
            payload["summary"][name] = connection.execute(text(sql)).scalar_one()

    with engine.connect() as connection:
        for name, sql in VIEWS.items():
            rows, elapsed = _rows(connection, sql)
            payload["views"][name] = rows
            payload["row_counts"][name] = len(rows)
            payload["timings_ms"][name] = round(elapsed, 2)

    with engine.connect() as connection:
        payload["benchmark"] = _benchmark(connection)

    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "sql_analytics.json"
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
        newline="\n",
    )
    DOC_PATH.write_text(_markdown(payload), encoding="utf-8", newline="\n")
    checksum = _write_checksums(output_dir)
    print(f"OK: {json_path}")
    print(f"OK: {DOC_PATH}")
    print(
        f"offers={payload['summary']['offers']} companies={payload['summary']['companies']} "
        f"skills={payload['summary']['skills']} checksum={checksum[:12]}"
    )
    engine.dispose()


if __name__ == "__main__":
    main()

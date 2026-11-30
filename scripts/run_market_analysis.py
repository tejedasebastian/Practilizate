"""Statistical analysis of the Practilizate snapshot.

The script reads ``data/processed/dashboard_dataset.csv``, computes descriptive
statistics and exploratory tests, writes figures and ``docs/insights.md``, and
executes the companion notebook.

Usage:
    python scripts/run_market_analysis.py
"""

from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import nbformat
import numpy as np
import pandas as pd
from nbclient import NotebookClient
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "dashboard_dataset.csv"
OUTPUT_DIR = PROJECT_ROOT / "artifacts" / "analytics"
DOC_PATH = PROJECT_ROOT / "docs" / "insights.md"
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "03_market_analysis.ipynb"

NAVY = "#1F3864"
BLUE = "#2E75B6"
TEAL = "#2A9D8F"
AMBER = "#BF8F00"
RED = "#C00000"
GREY = "#6B7280"
LIGHT = "#EAF2FB"
SEED = 42


def load_dataset(path: Path = DATA_PATH) -> pd.DataFrame:
    frame = pd.read_csv(path, parse_dates=["published_at", "deadline_at", "source_fetched_at"])
    frame["has_salary"] = frame["salary_amount"].notna()
    frame["careers_list"] = frame["careers"].fillna("").apply(_split_values)
    frame["skills_list"] = frame["skills"].fillna("").apply(_split_values)
    return frame


def _split_values(value: str) -> list[str]:
    return [part.strip() for part in str(value).split(";") if part.strip()]


def _salary_frame(frame: pd.DataFrame) -> pd.DataFrame:
    return frame[frame["salary_amount"].between(1, 12000)].copy()


def _bootstrap_median(values: np.ndarray, iterations: int = 2000) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    medians = np.array(
        [np.median(rng.choice(values, size=len(values), replace=True)) for _ in range(iterations)]
    )
    return float(np.percentile(medians, 2.5)), float(np.percentile(medians, 97.5))


def _gini(values: np.ndarray) -> float:
    ordered = np.sort(values)
    total = ordered.sum()
    if total == 0:
        return 0.0
    cumulative = np.concatenate([[0.0], np.cumsum(ordered) / total])
    x = np.concatenate([[0.0], np.arange(1, len(ordered) + 1) / len(ordered)])
    return float(1 - 2 * np.trapezoid(cumulative, x))


def _top_counts(counts: pd.Series, limit: int = 10) -> list[tuple[str, int]]:
    return [(str(name), int(value)) for name, value in counts.head(limit).items()]


def compute_insights(frame: pd.DataFrame) -> dict[str, Any]:
    salary = _salary_frame(frame)
    total = len(frame)
    companies = frame["company"].dropna().nunique()
    careers = sorted({career for values in frame["careers_list"] for career in values})
    skills = sorted({skill for values in frame["skills_list"] for skill in values})

    salary_values = salary["salary_amount"].to_numpy()
    q1, q3 = np.percentile(salary_values, [25, 75])
    iqr = q3 - q1
    outliers = salary_values[(salary_values < q1 - 1.5 * iqr) | (salary_values > q3 + 1.5 * iqr)]
    median_ci = _bootstrap_median(salary_values)

    quality_with = frame.loc[frame["has_salary"], "quality_score"].dropna().to_numpy()
    quality_without = frame.loc[~frame["has_salary"], "quality_score"].dropna().to_numpy()
    quality_test = stats.mannwhitneyu(quality_with, quality_without, alternative="two-sided")

    attendance_groups = {
        str(name): group["salary_amount"].to_numpy()
        for name, group in salary.groupby("attendance")
        if len(group) >= 3
    }
    attendance_test = None
    if len(attendance_groups) >= 2:
        labels = list(attendance_groups)
        test = stats.mannwhitneyu(
            attendance_groups[labels[0]], attendance_groups[labels[1]], alternative="two-sided"
        )
        attendance_test = {
            "groups": labels,
            "u": float(test.statistic),
            "p_value": float(test.pvalue),
            "n": {label: len(values) for label, values in attendance_groups.items()},
        }

    salary_careers = salary.explode("careers_list")
    career_groups = [
        group["salary_amount"].to_numpy()
        for career, group in salary_careers.groupby("careers_list")
        if len(group) >= 5 and str(career).strip()
    ]
    career_test = None
    if len(career_groups) >= 2:
        test = stats.kruskal(*career_groups)
        career_test = {
            "groups": len(career_groups),
            "h": float(test.statistic),
            "p_value": float(test.pvalue),
        }

    skills_series = pd.Series([skill for values in frame["skills_list"] for skill in values])
    skill_offers = skills_series.value_counts()
    skill_top = _top_counts(skill_offers, 10)

    career_counts = pd.Series(
        [career for values in frame["careers_list"] for career in values]
    ).value_counts()
    top_careers = _top_counts(career_counts, 6)
    career_sets = {
        career: set(
            frame.loc[
                frame["careers_list"].apply(lambda values, career=career: career in values),
                "offer_id",
            ]
        )
        for career, _ in top_careers
    }
    top_skill_names = [name for name, _ in skill_top[:8]]
    skill_sets = {
        skill: set(
            frame.loc[
                frame["skills_list"].apply(lambda values, skill=skill: skill in values),
                "offer_id",
            ]
        )
        for skill in top_skill_names
    }
    matrix = np.array(
        [
            [len(career_sets[career] & skill_sets[skill]) for skill in top_skill_names]
            for career, _ in top_careers
        ]
    )
    if matrix.sum() and matrix.shape[0] > 1 and matrix.shape[1] > 1:
        chi2, p_value, dof, expected = stats.chi2_contingency(matrix, correction=False)
        cramer_v = math.sqrt(chi2 / (matrix.sum() * (min(matrix.shape) - 1)))
        small_cells = float((expected < 5).mean())
        association = {
            "chi2": float(chi2),
            "p_value": float(p_value),
            "dof": int(dof),
            "cramer_v": float(cramer_v),
            "expected_below_5_share": small_cells,
            "careers": [career for career, _ in top_careers],
            "skills": top_skill_names,
            "matrix": matrix.tolist(),
        }
    else:
        association = None

    company_counts = frame["company"].dropna().value_counts()
    shares = company_counts / company_counts.sum()
    hhi = float((shares**2).sum())
    top10_share = float(shares.head(10).sum())

    weekly = (
        frame.dropna(subset=["published_at"])
        .set_index("published_at")
        .resample("W-MON", label="left", closed="left")
        .size()
        .astype(int)
    )
    weekly = weekly[weekly.index <= frame["published_at"].max()]
    weekly_values = weekly.to_numpy(dtype=float)
    forecast = _forecast_weekly(weekly_values)
    backtest = _backtest_weekly(weekly_values)

    deadline_days = frame["days_to_deadline"].dropna()
    status_counts = frame["status"].value_counts()

    return {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "snapshot": {
            "path": str(DATA_PATH.relative_to(PROJECT_ROOT)),
            "as_of": str(frame["source_fetched_at"].max()),
            "offers": total,
            "companies": int(companies),
            "careers": len(careers),
            "skills": len(skills),
            "offers_with_salary": len(salary),
            "salary_coverage": float(len(salary) / total),
        },
        "salary": {
            "count": len(salary_values),
            "mean": float(np.mean(salary_values)),
            "median": float(np.median(salary_values)),
            "mode": float(pd.Series(salary_values).mode().iloc[0]),
            "modal_share": float((salary_values == pd.Series(salary_values).mode().iloc[0]).mean()),
            "std": float(np.std(salary_values, ddof=1)),
            "p25": float(q1),
            "p75": float(q3),
            "p90": float(np.percentile(salary_values, 90)),
            "min": float(np.min(salary_values)),
            "max": float(np.max(salary_values)),
            "median_ci95": [median_ci[0], median_ci[1]],
            "outliers": len(outliers),
            "outlier_share": float(len(outliers) / len(salary_values)),
            "by_attendance": {
                str(name): {
                    "n": len(group),
                    "median": float(group["salary_amount"].median()),
                    "mean": float(group["salary_amount"].mean()),
                }
                for name, group in salary.groupby("attendance")
            },
            "attendance_test": attendance_test,
            "career_test": career_test,
        },
        "quality": {
            "mean": float(frame["quality_score"].mean()),
            "median": float(frame["quality_score"].median()),
            "share_ge_90": float((frame["quality_score"] >= 0.9).mean()),
            "with_salary_median": float(np.median(quality_with)),
            "without_salary_median": float(np.median(quality_without)),
            "mann_whitney_u": float(quality_test.statistic),
            "mann_whitney_p": float(quality_test.pvalue),
        },
        "skills": {
            "top": skill_top,
            "association": association,
            "power_bi_offers": int(skill_offers.get("Power BI", 0)),
            "excel_offers": int(skill_offers.get("Excel", 0)),
        },
        "companies": {
            "count": int(company_counts.size),
            "top10": _top_counts(company_counts, 10),
            "top10_share": top10_share,
            "hhi": hhi,
            "effective_number": float(1 / hhi),
            "gini": _gini(company_counts.to_numpy(dtype=float)),
        },
        "weekly": {
            "weeks": len(weekly),
            "last_4_mean": float(np.mean(weekly_values[-4:])),
            "last_value": float(weekly_values[-1]),
            "forecast_next_2": [round(value, 2) for value in forecast],
            "backtest_mae": backtest["mae"],
            "baseline_mae": backtest["baseline_mae"],
            "backtest_weeks": backtest["weeks"],
        },
        "deadlines": {
            "status": {str(name): int(value) for name, value in status_counts.items()},
            "median_days_to_deadline": float(deadline_days.median()),
            "within_7_days": int(deadline_days.between(0, 7).sum()),
            "active": int(status_counts.get("active", 0)),
            "expiring_soon": int(status_counts.get("expiring_soon", 0)),
            "expired": int(status_counts.get("expired", 0)),
        },
    }


def _forecast_weekly(values: np.ndarray) -> np.ndarray:
    if len(values) < 4:
        return np.array([values[-1] if len(values) else 0.0] * 2)
    x = np.arange(len(values))
    slope, intercept = np.polyfit(x, values, 1)
    future = np.array([len(values), len(values) + 1])
    return np.clip(slope * future + intercept, 0, None)


def _backtest_weekly(values: np.ndarray) -> dict[str, Any]:
    if len(values) < 8:
        return {"mae": None, "baseline_mae": None, "weeks": 0}
    train = values[:-4]
    test = values[-4:]
    x = np.arange(len(train))
    slope, intercept = np.polyfit(x, train, 1)
    predictions = np.clip(slope * np.arange(len(train), len(train) + 4) + intercept, 0, None)
    mae = float(np.mean(np.abs(predictions - test)))
    baseline = float(np.mean(np.abs(np.full(4, train[-1]) - test)))
    return {"mae": mae, "baseline_mae": baseline, "weeks": 4}


def _style_axes(axis) -> None:
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.grid(axis="y", color="#E5E7EB", linewidth=0.8)
    axis.set_axisbelow(True)
    axis.tick_params(colors=GREY, labelsize=9)


def save_figures(frame: pd.DataFrame, insights: dict[str, Any]) -> list[str]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    figures: list[str] = []
    salary = _salary_frame(frame)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=160)
    axes[0].hist(salary["salary_amount"], bins=18, color=BLUE, edgecolor="white")
    axes[0].axvline(insights["salary"]["median"], color=AMBER, linewidth=2, linestyle="--")
    axes[0].set_title("Distribución de subvención mensual", loc="left", fontweight="bold")
    axes[0].set_xlabel("Soles por mes")
    axes[0].set_ylabel("Ofertas")
    _style_axes(axes[0])
    groups = [
        group["salary_amount"].to_numpy()
        for _, group in salary.groupby("attendance")
        if len(group) >= 3
    ]
    labels = [str(name) for name, group in salary.groupby("attendance") if len(group) >= 3]
    axes[1].boxplot(
        groups,
        tick_labels=labels,
        patch_artist=True,
        boxprops={"facecolor": LIGHT, "edgecolor": NAVY},
        medianprops={"color": AMBER, "linewidth": 2},
    )
    axes[1].set_title("Subvención por asistencia", loc="left", fontweight="bold")
    axes[1].set_ylabel("Soles por mes")
    _style_axes(axes[1])
    fig.tight_layout()
    path = OUTPUT_DIR / "salary_distribution.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    figures.append(path.name)

    skill_names = [name for name, _ in insights["skills"]["top"]][::-1]
    skill_values = [value for _, value in insights["skills"]["top"]][::-1]
    fig, axis = plt.subplots(figsize=(9, 4.6), dpi=160)
    axis.barh(skill_names, skill_values, color=TEAL)
    for index, value in enumerate(skill_values):
        axis.text(value + 2, index, str(value), va="center", fontsize=9, color=NAVY)
    axis.set_title("Habilidades más solicitadas", loc="left", fontweight="bold")
    axis.set_xlabel("Ofertas que mencionan la habilidad")
    _style_axes(axis)
    fig.tight_layout()
    path = OUTPUT_DIR / "skill_demand.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    figures.append(path.name)

    weekly = (
        frame.dropna(subset=["published_at"])
        .set_index("published_at")
        .resample("W-MON", label="left", closed="left")
        .size()
        .astype(int)
    )
    weekly = weekly[weekly.index <= frame["published_at"].max()]
    values = weekly.to_numpy(dtype=float)
    rolling = pd.Series(values).rolling(4, min_periods=1).mean().to_numpy()
    forecast = _forecast_weekly(values)
    future = pd.date_range(weekly.index[-1] + pd.DateOffset(days=7), periods=2, freq="W-MON")
    fig, axis = plt.subplots(figsize=(10, 4.4), dpi=160)
    axis.bar(weekly.index, values, width=5, color=LIGHT, edgecolor=BLUE, label="Ofertas")
    axis.plot(weekly.index, rolling, color=NAVY, linewidth=2, label="Media móvil 4 semanas")
    axis.plot(
        [weekly.index[-1], *future],
        [values[-1], *forecast],
        color=AMBER,
        linewidth=2,
        linestyle="--",
        marker="o",
        label="Tendencia lineal 2 semanas",
    )
    axis.set_title("Ofertas publicadas por semana", loc="left", fontweight="bold")
    axis.set_ylabel("Ofertas")
    _style_axes(axis)
    axis.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    path = OUTPUT_DIR / "weekly_trend.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    figures.append(path.name)

    counts = frame["company"].dropna().value_counts().sort_values()
    cumulative = np.cumsum(counts.to_numpy(dtype=float)) / counts.sum()
    x = np.arange(1, len(counts) + 1) / len(counts)
    fig, axis = plt.subplots(figsize=(7, 4.4), dpi=160)
    axis.plot([0, *x], [0, *cumulative], color=NAVY, linewidth=2, label="Lorenz")
    axis.plot([0, 1], [0, 1], color=GREY, linestyle="--", linewidth=1, label="Igualdad")
    axis.fill_between([0, *x], [0, *cumulative], [0, *x], color=LIGHT)
    axis.set_title(
        f"Concentración de ofertas por empresa (Gini {insights['companies']['gini']:.2f})",
        loc="left",
        fontweight="bold",
    )
    axis.set_xlabel("Empresas (ordenadas de menor a mayor)")
    axis.set_ylabel("Participación acumulada")
    _style_axes(axis)
    axis.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    path = OUTPUT_DIR / "company_concentration.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    figures.append(path.name)

    fig, axis = plt.subplots(figsize=(7, 4.2), dpi=160)
    data = [
        frame.loc[~frame["has_salary"], "quality_score"].dropna(),
        frame.loc[frame["has_salary"], "quality_score"].dropna(),
    ]
    axis.boxplot(
        data,
        tick_labels=["Sin subvención", "Con subvención"],
        patch_artist=True,
        boxprops={"facecolor": LIGHT, "edgecolor": NAVY},
        medianprops={"color": AMBER, "linewidth": 2},
    )
    axis.set_title("Calidad por disponibilidad de subvención", loc="left", fontweight="bold")
    axis.set_ylabel("Quality score")
    _style_axes(axis)
    fig.tight_layout()
    path = OUTPUT_DIR / "quality_by_salary.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    figures.append(path.name)
    return figures


def _money(value: float) -> str:
    return f"S/ {value:,.0f}"


def _pct(value: float) -> str:
    return f"{value:.1%}"


def build_markdown(insights: dict[str, Any]) -> str:
    snapshot = insights["snapshot"]
    salary = insights["salary"]
    quality = insights["quality"]
    companies = insights["companies"]
    weekly = insights["weekly"]
    deadlines = insights["deadlines"]
    association = insights["skills"]["association"]
    attendance_test = salary["attendance_test"]
    career_test = salary["career_test"]

    lines = [
        "# Hallazgos del mercado de prácticas",
        "",
        f"**Snapshot:** {snapshot['as_of'][:10]} · **Ofertas:** {snapshot['offers']} · "
        f"**Empresas:** {snapshot['companies']} · **Carreras:** {snapshot['careers']} · "
        f"**Habilidades:** {snapshot['skills']}",
        "",
        "Análisis exploratorio del snapshot público de practicas.pe. No es un panel",
        "longitudinal ni un experimento: las asociaciones son descriptivas y no",
        "implican causalidad.",
        "",
        "## Resumen",
        "",
        f"- La subvención mediana es **{_money(salary['median'])}** "
        f"(IC 95% {_money(salary['median_ci95'][0])}–{_money(salary['median_ci95'][1])}), "
        f"con **{salary['count']}** ofertas que declaran monto ({_pct(snapshot['salary_coverage'])}).",
        f"- **Excel** aparece en {insights['skills']['excel_offers']} ofertas y **Power BI** "
        f"en {insights['skills']['power_bi_offers']}; son las habilidades técnicas más "
        "transversales del snapshot.",
        f"- **{companies['top10_share']:.1%}** de las ofertas se concentra en 10 empresas; "
        f"el Gini es {companies['gini']:.2f} y el número efectivo de empresas "
        f"{companies['effective_number']:.1f}.",
        f"- **{deadlines['expiring_soon']}** ofertas están por vencer (7 días o menos), "
        f"**{deadlines['active']}** siguen vigentes y **{deadlines['expired']}** ya vencieron; "
        f"la mediana de días para vencer es {deadlines['median_days_to_deadline']:.0f}.",
        "",
        "![Distribución de subvención](../artifacts/analytics/salary_distribution.png)",
        "",
        "## Subvención",
        "",
        "| Métrica | Valor |",
        "|---|---:|",
        f"| Ofertas con monto | {salary['count']} |",
        f"| Media | {_money(salary['mean'])} |",
        f"| Mediana | {_money(salary['median'])} |",
        f"| P25 / P75 | {_money(salary['p25'])} / {_money(salary['p75'])} |",
        f"| P90 | {_money(salary['p90'])} |",
        f"| Desviación estándar | {_money(salary['std'])} |",
        f"| Moda | {_money(salary['mode'])} ({_pct(salary['modal_share'])}) |",
        f"| Outliers IQR | {salary['outliers']} ({_pct(salary['outlier_share'])}) |",
        "",
        "La media supera a la mediana, señal de una cola derecha. Por eso el dashboard",
        "usa mediana y percentiles, no solo el promedio. La subvención está fuertemente",
        f"estandarizada: {_pct(salary['modal_share'])} de las ofertas declara exactamente",
        f"{_money(salary['mode'])}; por eso el intervalo bootstrap de la mediana colapsa.",
        "",
        "### Por asistencia",
        "",
        "| Asistencia | Ofertas | Mediana | Media |",
        "|---|---:|---:|---:|",
    ]
    for name, values in sorted(salary["by_attendance"].items()):
        lines.append(
            f"| {name} | {values['n']} | {_money(values['median'])} | {_money(values['mean'])} |"
        )
    if attendance_test:
        small_group = min(attendance_test["n"], key=attendance_test["n"].get)
        lines += [
            "",
            f"Contraste Mann-Whitney entre **{attendance_test['groups'][0]}** y "
            f"**{attendance_test['groups'][1]}**: U={attendance_test['u']:.1f}, "
            f"p={attendance_test['p_value']:.3f}. El grupo más pequeño es "
            f"**{small_group}** (n={attendance_test['n'][small_group]}); el resultado "
            "es exploratorio.",
        ]
    if career_test:
        lines += [
            "",
            f"Kruskal-Wallis de subvención entre carreras con al menos 5 ofertas: "
            f"H={career_test['h']:.2f}, p={career_test['p_value']:.3f}, "
            f"{career_test['groups']} grupos. Las celdas son pequeñas; no se usa para "
            "afirmar diferencias salariales causales.",
        ]
    lines += [
        "",
        "## Habilidades",
        "",
        "| # | Habilidad | Ofertas |",
        "|---:|---|---:|",
    ]
    for index, (name, value) in enumerate(insights["skills"]["top"], start=1):
        lines.append(f"| {index} | {name} | {value} |")
    lines += [
        "",
        "![Habilidades más solicitadas](../artifacts/analytics/skill_demand.png)",
        "",
    ]
    if association:
        lines += [
            f"La tabla carrera × habilidad (top 6 × top 8) tiene chi-cuadrado="
            f"{association['chi2']:.1f}, p={association['p_value']:.4f}, "
            f"V de Cramér={association['cramer_v']:.2f}. "
            f"El {association['expected_below_5_share']:.0%} de las celdas esperadas "
            "tiene menos de 5 casos, así que la prueba es solo una señal exploratoria.",
            "",
        ]
    lines += [
        "## Concentración de empresas",
        "",
        f"- Top 10: **{companies['top10_share']:.1%}** de las ofertas.",
        f"- HHI: **{companies['hhi']:.3f}**; número efectivo: **{companies['effective_number']:.1f}**.",
        f"- Gini: **{companies['gini']:.2f}**.",
        "",
        "| # | Empresa | Ofertas |",
        "|---:|---|---:|",
    ]
    for index, (name, value) in enumerate(companies["top10"], start=1):
        lines.append(f"| {index} | {name} | {value} |")
    lines += [
        "",
        "![Concentración de empresas](../artifacts/analytics/company_concentration.png)",
        "",
        "## Serie semanal y pronóstico",
        "",
        f"- Semanas observadas: **{weekly['weeks']}**.",
        f"- Última semana: **{weekly['last_value']:.0f}** ofertas.",
        f"- Media de las últimas 4 semanas: **{weekly['last_4_mean']:.0f}**.",
        f"- Pronóstico lineal próximas 2 semanas: "
        f"**{weekly['forecast_next_2'][0]:.0f}** y **{weekly['forecast_next_2'][1]:.0f}**.",
        f"- Backtest (4 semanas): MAE={weekly['backtest_mae']:.1f} vs "
        f"baseline naive={weekly['baseline_mae']:.1f}.",
        "",
        "![Serie semanal](../artifacts/analytics/weekly_trend.png)",
        "",
        "El pronóstico es una referencia lineal, no un modelo de producción. La última",
        "semana concentra una parte importante del snapshot y el backtest solo cubre",
        "cuatro semanas; cualquier extrapolación debe leerse con cautela.",
        "",
        "## Calidad",
        "",
        f"- Quality score medio: **{quality['mean']:.1%}**; mediana: **{quality['median']:.1%}**.",
        f"- Ofertas con score ≥ 90%: **{quality['share_ge_90']:.1%}**.",
        f"- Mediana con subvención: **{quality['with_salary_median']:.1%}**; sin subvención: "
        f"**{quality['without_salary_median']:.1%}**.",
        f"- Mann-Whitney: U={quality['mann_whitney_u']:.1f}, p={quality['mann_whitney_p']:.4f}.",
        "",
        "![Calidad y subvención](../artifacts/analytics/quality_by_salary.png)",
        "",
        "## Vencimientos",
        "",
        "| Estado | Ofertas |",
        "|---|---:|",
    ]
    for name, value in sorted(deadlines["status"].items(), key=lambda item: -item[1]):
        lines.append(f"| {name} | {value} |")
    lines += [
        "",
        "## Limitaciones",
        "",
        "- Una sola fecha de corte: no hay serie histórica de ofertas ni de subvenciones.",
        "- La subvención faltante no es aleatoria; comparar con y sin monto puede sesgar.",
        "- Una oferta puede pertenecer a varias carreras y habilidades, por lo que las",
        "  pruebas de asociación son exploratorias, no independientes.",
        "- El pronóstico lineal se valida con cuatro semanas; no captura estacionalidad.",
        "- Los avisos son datos públicos de terceros; no se verifica su veracidad.",
        "",
        "## Reproducibilidad",
        "",
        "```powershell",
        "python scripts/run_market_analysis.py",
        "pytest tests/e2e",
        "```",
        "",
        "El JSON con todas las cifras está en `artifacts/analytics/insights.json`; las",
        "figuras y la notebook se regeneran con el mismo comando.",
        "",
    ]
    return "\n".join(lines)


def build_notebook() -> None:
    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    notebook = nbformat.v4.new_notebook()
    notebook.cells = [
        nbformat.v4.new_markdown_cell(
            "# Análisis del mercado de prácticas\n\n"
            "Notebook reproducible sobre el snapshot público de Practilizate. "
            "Las cifras se recalculan desde `data/processed/dashboard_dataset.csv`."
        ),
        nbformat.v4.new_code_cell(
            "import sys\n"
            "from pathlib import Path\n"
            "sys.path.insert(0, str(Path.cwd()))\n"
            "from scripts.run_market_analysis import compute_insights, load_dataset\n"
            "frame = load_dataset()\n"
            "insights = compute_insights(frame)\n"
            "frame[['offer_id', 'company', 'salary_amount', 'attendance', 'status']].head()"
        ),
        nbformat.v4.new_markdown_cell("## Cobertura y subvención"),
        nbformat.v4.new_code_cell(
            "import pandas as pd\npd.DataFrame([insights['snapshot'], insights['salary']]).T"
        ),
        nbformat.v4.new_markdown_cell("## Habilidades y empresas"),
        nbformat.v4.new_code_cell("insights['skills']['top'], insights['companies']['top10']"),
        nbformat.v4.new_markdown_cell("## Serie semanal"),
        nbformat.v4.new_code_cell("insights['weekly']"),
        nbformat.v4.new_markdown_cell(
            "## Figuras\n\nLas figuras se generan en `artifacts/analytics/`."
        ),
        nbformat.v4.new_code_cell(
            "from IPython.display import Image\n"
            "Image(filename='artifacts/analytics/salary_distribution.png')"
        ),
        nbformat.v4.new_code_cell("Image(filename='artifacts/analytics/weekly_trend.png')"),
        nbformat.v4.new_markdown_cell(
            "## Lectura\n\n"
            "La subvención es asimétrica: la mediana es más robusta que la media. "
            "La concentración de empresas y la presión de vencimientos son los "
            "hallazgos más estables. Las pruebas de asociación son exploratorias "
            "porque una oferta puede tener varias carreras y habilidades."
        ),
    ]
    nbformat.write(notebook, NOTEBOOK_PATH, version=4)


def execute_notebook() -> None:
    notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
    client = NotebookClient(
        notebook,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(PROJECT_ROOT)}},
    )
    client.execute()
    nbformat.write(notebook, NOTEBOOK_PATH, version=4)


def main() -> None:
    frame = load_dataset()
    insights = compute_insights(frame)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    insights["figures"] = save_figures(frame, insights)
    (OUTPUT_DIR / "insights.json").write_text(
        json.dumps(insights, ensure_ascii=False, indent=2),
        encoding="utf-8",
        newline="\n",
    )
    DOC_PATH.write_text(build_markdown(insights), encoding="utf-8", newline="\n")
    build_notebook()
    execute_notebook()
    print(f"OK: {OUTPUT_DIR / 'insights.json'}")
    print(f"OK: {DOC_PATH}")
    print(f"OK: {NOTEBOOK_PATH}")
    print(
        f"offers={insights['snapshot']['offers']} "
        f"salary_median={insights['salary']['median']:.0f} "
        f"gini={insights['companies']['gini']:.2f}"
    )


if __name__ == "__main__":
    main()

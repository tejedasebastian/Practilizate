"""Build a portable release bundle with checksums.

The bundle contains the generated artifacts, documentation, PBIP project, and
analytics evidence. Raw source data and secrets are never copied.

Usage:
    python scripts/package_release.py
"""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from practilizate import __version__

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DIST = PROJECT_ROOT / "dist"
BUNDLE = DIST / f"practilizate-v{__version__}"

TOP_LEVEL_FILES = [
    "README.es.md",
    "README.md",
    "SPECS.md",
    "ROADMAP.md",
    "CODESTYLE.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "RELEASE_NOTES.md",
    "DATA_SOURCES.md",
    "NOTICE.md",
    "LICENSE",
]

SAMPLE_DIR = PROJECT_ROOT / "artifacts" / "e2e"
PANEL_SAMPLE = PROJECT_ROOT / "artifacts" / "release-sample" / "practilizate-panel-synthetic.xlsm"

SAMPLE_FILES = [
    ("practilizate.xlsx", "practilizate-synthetic.xlsx"),
    ("practilizate.html", "practilizate-synthetic.html"),
    ("dashboard_dataset.csv", "dashboard_dataset-synthetic.csv"),
    ("offer_careers.csv", "offer_careers-synthetic.csv"),
    ("offer_skills.csv", "offer_skills-synthetic.csv"),
    ("quality_rules.csv", "quality_rules-synthetic.csv"),
    ("run_metadata.csv", "run_metadata-synthetic.csv"),
    ("dim_idioma.csv", "dim_idioma.csv"),
    ("dim_estado.csv", "dim_estado.csv"),
]


def _copy_file(source: Path, destination: Path) -> None:
    if not source.is_file():
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def _copy_tree(source: Path, destination: Path, ignore=()) -> None:
    if not source.is_dir():
        return
    shutil.copytree(
        source,
        destination,
        ignore=shutil.ignore_patterns(*ignore),
        dirs_exist_ok=True,
    )


def _checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_bundle() -> dict:
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)

    for name in TOP_LEVEL_FILES:
        _copy_file(PROJECT_ROOT / name, BUNDLE / name)

    for source_name, target_name in SAMPLE_FILES:
        source = SAMPLE_DIR / source_name
        if not source.is_file():
            raise FileNotFoundError(
                f"Missing synthetic sample {source}. Run `pytest tests/e2e` first."
            )
        _copy_file(source, BUNDLE / "artifacts" / target_name)
    _copy_file(
        PANEL_SAMPLE,
        BUNDLE / "artifacts" / "practilizate-panel-synthetic.xlsm",
    )

    _copy_tree(PROJECT_ROOT / "docs", BUNDLE / "docs", ignore=(".gitkeep",))
    _copy_tree(PROJECT_ROOT / "sql" / "analytics", BUNDLE / "sql" / "analytics")
    _copy_tree(PROJECT_ROOT / "notebooks", BUNDLE / "notebooks")
    _copy_tree(
        PROJECT_ROOT / "artifacts" / "analytics",
        BUNDLE / "artifacts" / "analytics",
        ignore=("checksums.sha256",),
    )
    _copy_tree(
        PROJECT_ROOT / "powerbi" / "practilizate.Report", BUNDLE / "powerbi" / "practilizate.Report"
    )
    _copy_tree(
        PROJECT_ROOT / "powerbi" / "practilizate.SemanticModel",
        BUNDLE / "powerbi" / "practilizate.SemanticModel",
        ignore=(".pbi",),
    )
    _copy_file(
        PROJECT_ROOT / "powerbi" / "practilizate.pbip",
        BUNDLE / "powerbi" / "practilizate.pbip",
    )

    files = sorted(path for path in BUNDLE.rglob("*") if path.is_file())
    manifest = []
    for path in files:
        manifest.append(
            {
                "path": path.relative_to(BUNDLE).as_posix(),
                "size_bytes": path.stat().st_size,
                "sha256": _checksum(path),
            }
        )
    manifest_path = BUNDLE / "MANIFEST.json"
    manifest_path.write_text(
        json.dumps(
            {
                "name": "Practilizate",
                "version": __version__,
                "generated_at": "2026-11-30",
                "file_count": len(manifest) + 1,
                "files": manifest,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
        newline="\n",
    )
    checksum_lines = [f"{item['sha256']}  {item['path']}" for item in manifest]
    checksum_lines.append(f"{_checksum(manifest_path)}  MANIFEST.json")
    (BUNDLE / "MANIFEST.sha256").write_text(
        "\n".join(checksum_lines) + "\n", encoding="utf-8", newline="\n"
    )

    zip_path = DIST / f"practilizate-v{__version__}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(BUNDLE.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(DIST))

    return {
        "bundle": str(BUNDLE.relative_to(PROJECT_ROOT)),
        "zip": str(zip_path.relative_to(PROJECT_ROOT)),
        "files": len(manifest) + 1,
        "zip_size": zip_path.stat().st_size,
    }


def main() -> None:
    result = build_bundle()
    print(f"OK: {result['bundle']}")
    print(f"OK: {result['zip']}")
    print(f"files={result['files']} zip_size={result['zip_size']}")


if __name__ == "__main__":
    main()

"""Create a clean public release archive from an explicit allowlist.

Excludes raw datasets, local virtual environments, and Python caches while
bundling reproducible code, bilingual reports, charts, aggregate tables, and
Power BI semantic layer artifacts.
"""

from __future__ import annotations

from pathlib import Path
import zipfile

ROOT: Path = Path(__file__).resolve().parents[1]
TARGET: Path = ROOT.parent / "global-disaster-analysis-public.zip"

ALLOWLIST_PATTERNS: list[str] = [
    "LICENSE",
    "README.md",
    "README.en.md",
    "requirements.txt",
    "requirements-tested.txt",
    ".gitignore",
    "docs/*.md",
    "powerbi/*",
    "src/*.py",
    "tools/*.py",
    "tests/*.py",
    "notebooks/*.ipynb",
    "reports/*.md",
    "reports/*.json",
    "reports/tables/*.csv",
    "reports/bi/*.csv",
    "reports/figures/*.png",
    "reports/figures/*.html",
    "data/raw/.gitkeep",
]


def build_public_archive(target: Path = TARGET) -> Path:
    """Package allowlisted repository files into a public ZIP archive.

    Args:
        target: Output path for the generated ZIP archive.

    Returns:
        Path to the created ZIP file.
    """
    files = sorted(
        {
            p
            for pattern in ALLOWLIST_PATTERNS
            for p in ROOT.glob(pattern)
            if p.is_file()
        }
    )
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path(ROOT.name) / path.relative_to(ROOT))
    print(f"Public archive: {target.name} ({len(files)} files)")
    return target


if __name__ == "__main__":
    build_public_archive()

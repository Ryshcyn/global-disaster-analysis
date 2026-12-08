"""Command-line entry point for the end-to-end disaster analysis pipeline.

Usage:
    python -m src.run --input data/raw/1970-2021_DISASTERS.csv --output reports
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from .analysis import load_data, prepare, source_fingerprint, summarize, tables
from .bi_export import export_star_schema
from .visuals import make_figures

ROOT: Path = Path(__file__).resolve().parents[1]


def run(
    input_path: str | Path,
    output: str | Path = ROOT / "reports",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Execute the full ETL, aggregation, BI export, and charting pipeline.

    Args:
        input_path: Path to the raw historical disaster CSV file.
        output: Directory where summary JSON, aggregate CSV tables, Power BI
            star-schema tables, and figures will be written. Defaults to
            ``<repo>/reports``.

    Returns:
        A 2-tuple ``(df, summary)`` containing the cleaned DataFrame and the
        reconciled summary KPI dictionary.
    """
    output_dir = Path(output)
    raw = load_data(input_path)
    df = prepare(raw)

    summary = summarize(df)
    summary["input_rows"] = len(raw)
    summary["excluded_outside_window"] = len(raw) - len(df)
    summary["input_sha256"] = source_fingerprint(input_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    tables_dir = output_dir / "tables"
    tables_dir.mkdir(exist_ok=True)

    for name, table in tables(df).items():
        table.to_csv(tables_dir / f"{name}.csv", index=(name == "type_continent"))

    # Export aggregated Power BI star schema (no raw row-level loss records).
    export_star_schema(df, output_dir / "bi")

    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    make_figures(df, output_dir / "figures")
    return df, summary


def main() -> None:
    """Parse CLI arguments and run the analysis pipeline."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data/raw/1970-2021_DISASTERS.csv",
        help="Path to the raw historical disaster CSV file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "reports",
        help="Output directory for generated tables, figures, and BI exports.",
    )
    args = parser.parse_args()
    if not args.input.exists():
        parser.error(
            "Input CSV not found. Follow docs/DATA.md; raw data is not distributed."
        )
    _, result = run(args.input, args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

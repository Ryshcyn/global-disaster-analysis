"""Core data loading, validation, and statistical aggregation routines.

This module enforces strict analytical hygiene for historical EM-DAT/Kaggle
disaster snapshots:
- Country-level impact records (``Dis No``) are validated for uniqueness and
  ISO country-suffix consistency without collapsing cross-border events.
- Unknown human and economic impacts remain ``NaN`` (never zero-filled).
- Record counts use ``size`` rather than ``count`` so unnamed events are never
  silently dropped.
- A single fixed analysis window (1970-2020) is applied across all downstream
  tables, visuals, BI exports, and reports.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

START_YEAR: int = 1970
END_YEAR: int = 2020  # Fixed common window; 2021 completeness is unverified.
DAMAGE: str = "Total Damages ('000 US$)"
IMPACTS: list[str] = ["Total Deaths", "Total Affected", DAMAGE]
REQUIRED: list[str] = [
    "Dis No",
    "Year",
    "Country",
    "ISO",
    "Continent",
    "Disaster Type",
    "Start Month",
    *IMPACTS,
]


def load_data(path: str | Path) -> pd.DataFrame:
    """Load the raw historical disaster CSV and verify required columns.

    Args:
        path: Path to the legacy disaster CSV file (e.g.,
            ``data/raw/1970-2021_DISASTERS.csv``).

    Returns:
        Raw ``pandas.DataFrame`` containing all columns from the input file.

    Raises:
        ValueError: If one or more columns listed in ``REQUIRED`` are missing.
    """
    raw = pd.read_csv(path)
    missing = set(REQUIRED) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing required legacy columns: {sorted(missing)}")
    return raw


def prepare(
    raw: pd.DataFrame,
    start: int = START_YEAR,
    end: int = END_YEAR,
) -> pd.DataFrame:
    """Clean, validate, and filter raw disaster records to the analysis window.

    Applies whitespace normalization, strict numeric parsing, fixed-window year
    filtering, country-impact ID uniqueness and ISO-suffix validation, impact
    non-negativity checks, and calendar-month validation. Derived fields
    (``Event_ID``, ``Decade``, ``Month_Invalid``) are appended for downstream
    aggregation and reconciliation.

    Args:
        raw: Unprocessed DataFrame returned by :func:`load_data`.
        start: Inclusive start year of the analysis window. Defaults to ``1970``.
        end: Inclusive end year of the analysis window. Defaults to ``2020``.

    Returns:
        Cleaned and validated DataFrame reset to a contiguous integer index.

    Raises:
        ValueError: If numeric fields contain unparseable non-null strings, if
            ``Year`` is incomplete or non-integer, if the filtered window is
            empty, if ``Dis No`` is null/duplicated/malformed, if grouping keys
            are missing, if ``Dis No`` country suffixes disagree with ``ISO``,
            or if impact values are negative or non-finite.
    """
    df = raw.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip().replace("", pd.NA)

    for col in ["Year", "Start Month", *IMPACTS]:
        original = df[col]
        df[col] = pd.to_numeric(original, errors="coerce")
        if (original.notna() & df[col].isna()).any():
            raise ValueError(f"Unparseable numeric values in {col}")

    if df["Year"].isna().any() or ((df["Year"] % 1) != 0).any():
        raise ValueError("Year must be a complete integer field")

    df = df[df["Year"].between(start, end)].copy()
    if df.empty:
        raise ValueError("No records in the selected analysis window")

    if df["Dis No"].isna().any() or df["Dis No"].duplicated().any():
        raise ValueError("Country-impact record IDs must be present and unique")

    if df[["Country", "ISO", "Continent", "Disaster Type"]].isna().any().any():
        raise ValueError("Missing grouping identifiers; review before analysis")

    if not df["Dis No"].str.match(r"^\d{4}-\d{4}-[A-Z]{3}$").all():
        raise ValueError("Unexpected legacy country-impact ID format")

    if not (df["Dis No"].str[-3:] == df["ISO"]).all():
        raise ValueError("Record ID country suffix differs from ISO")

    for col in IMPACTS:
        if ((df[col] < 0) | (df[col].notna() & ~np.isfinite(df[col]))).any():
            raise ValueError(f"Negative or infinite impact in {col}")

    month = df["Start Month"]
    valid_month = month.between(1, 12) & month.eq(month.round())
    df["Month_Invalid"] = month.notna() & ~valid_month
    df["Start Month"] = month.where(valid_month)
    df["Year"] = df["Year"].astype(int)
    df["Event_ID"] = df["Dis No"].str.rsplit("-", n=1).str[0]
    # Calendar month is globally meaningful; no hemisphere-based season assumption.
    df["Decade"] = (df["Year"] // 10) * 10
    return df.reset_index(drop=True)


def group_metrics(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Compute record counts, observed impact sums, and coverage rates by group.

    Uses ``size`` to count every country-impact record (including unnamed
    events) and ``sum(min_count=1)`` so groups with zero observed impact values
    yield ``NaN`` rather than a misleading zero total.

    Args:
        df: Cleaned DataFrame returned by :func:`prepare`.
        keys: Grouping column name(s), e.g. ``["Year"]`` or ``["Country", "ISO"]``.

    Returns:
        Aggregated DataFrame with columns for grouping keys, ``records``,
        ``damage_observed``, ``reported_damage_thousand_usd``,
        ``deaths_observed``, ``reported_deaths``, ``damage_coverage_pct``, and
        ``deaths_coverage_pct``.
    """
    return (
        df.groupby(keys, dropna=False)
        .agg(
            records=("Dis No", "size"),
            damage_observed=(DAMAGE, "count"),
            reported_damage_thousand_usd=(DAMAGE, lambda s: s.sum(min_count=1)),
            deaths_observed=("Total Deaths", "count"),
            reported_deaths=("Total Deaths", lambda s: s.sum(min_count=1)),
        )
        .reset_index()
        .assign(
            damage_coverage_pct=lambda x: x["damage_observed"] / x["records"] * 100,
            deaths_coverage_pct=lambda x: x["deaths_observed"] / x["records"] * 100,
        )
    )


def pareto(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Calculate the Pareto concentration curve for observed economic losses.

    Only records with non-null economic loss values enter the denominator
    (observed zeros are retained; missing values are excluded).

    Args:
        df: DataFrame containing the ``DAMAGE`` column.

    Returns:
        A 2-tuple ``(curve, stats)`` where:
        - ``curve`` is a DataFrame with columns ``rank``, ``record_share_pct``,
          and ``damage_share_pct``.
        - ``stats`` is a dictionary with ``observed_records``, ``top_records``
          (minimum count reaching 80% of reported loss, or ``None`` if total
          loss is zero/absent), and ``top_share_pct``.
    """
    values = df[DAMAGE].dropna().sort_values(ascending=False).to_numpy()
    if not len(values) or values.sum() <= 0:
        return (
            pd.DataFrame(columns=["rank", "record_share_pct", "damage_share_pct"]),
            {
                "observed_records": len(values),
                "top_records": None,
                "top_share_pct": None,
            },
        )
    cumulative = values.cumsum() / values.sum()
    count = int(np.searchsorted(cumulative, 0.8)) + 1
    ranks = np.arange(1, len(values) + 1)
    curve = pd.DataFrame(
        {
            "rank": ranks,
            "record_share_pct": ranks / len(values) * 100,
            "damage_share_pct": cumulative * 100,
        }
    )
    stats = {
        "observed_records": len(values),
        "top_records": count,
        "top_share_pct": count / len(values) * 100,
    }
    return curve, stats


def summarize(df: pd.DataFrame) -> dict[str, Any]:
    """Build a top-level summary dictionary of key dataset and quality KPIs.

    Args:
        df: Cleaned DataFrame returned by :func:`prepare`.

    Returns:
        Dictionary containing study window bounds, record and event counts,
        country count, missingness percentages, month-quality counts, total
        reported nominal damage (in USD trillions), and Pareto statistics.
    """
    _, concentration = pareto(df)
    return {
        "start_year": int(df["Year"].min()),
        "end_year": int(df["Year"].max()),
        "records": len(df),
        "distinct_event_ids": int(df["Event_ID"].nunique()),
        "countries": int(df["ISO"].nunique()),
        "damage_missing_pct": float(df[DAMAGE].isna().mean() * 100),
        "deaths_missing_pct": float(df["Total Deaths"].isna().mean() * 100),
        "month_unknown_records": int(df["Start Month"].isna().sum()),
        "invalid_month_records": int(df["Month_Invalid"].sum()),
        "reported_damage_trillion_usd": float(df[DAMAGE].sum(min_count=1) / 1e9),
        "pareto": concentration,
    }


def source_fingerprint(path: str | Path) -> str:
    """Compute the SHA-256 hex digest of an input file for reproducibility.

    Args:
        path: Path to the file to hash.

    Returns:
        64-character lowercase hexadecimal SHA-256 digest string.
    """
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Generate all standard analytical summary tables from the cleaned dataset.

    Args:
        df: Cleaned DataFrame returned by :func:`prepare`.

    Returns:
        Dictionary mapping table names (``annual``, ``countries``, ``types``,
        ``continents``, ``monthly``, ``quality``, ``type_continent``) to their
        corresponding aggregated DataFrames.
    """
    quality = pd.DataFrame(
        {
            "field": IMPACTS + ["Start Month"],
            "observed": [int(df[c].notna().sum()) for c in IMPACTS + ["Start Month"]],
            "missing": [int(df[c].isna().sum()) for c in IMPACTS + ["Start Month"]],
            "missing_pct": [float(df[c].isna().mean() * 100) for c in IMPACTS + ["Start Month"]],
        }
    )
    monthly = (
        df.dropna(subset=["Start Month"])
        .groupby("Start Month")
        .size()
        .reindex(range(1, 13), fill_value=0)
        .rename("records")
        .rename_axis("month")
        .reset_index()
    )
    return {
        "annual": group_metrics(df, ["Year"]),
        "countries": group_metrics(df, ["Country", "ISO"]),
        "types": group_metrics(df, ["Disaster Type"]),
        "continents": group_metrics(df, ["Continent"]),
        "monthly": monthly,
        "quality": quality,
        "type_continent": pd.crosstab(df["Disaster Type"], df["Continent"]),
    }

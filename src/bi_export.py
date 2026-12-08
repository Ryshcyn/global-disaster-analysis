"""Power BI star-schema export utilities.

Transforms the validated disaster dataset into a clean, BI-ready Star Schema
(three dimension tables and one aggregated fact table) designed for direct
ingestion into Power BI Desktop via Power Query.

All monetary and human-impact totals are exported at the aggregated
``(Year, ISO, Disaster Type)`` grain rather than row-level event granularity,
preserving data-redistribution boundaries while enabling dynamic slicing,
drill-downs, and DAX coverage-aware KPIs.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .analysis import DAMAGE


def build_star_schema(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Construct Power BI star-schema dimension and fact tables.

    Args:
        df: Cleaned DataFrame returned by :func:`src.analysis.prepare`.

    Returns:
        Dictionary containing four DataFrames:
        - ``dim_calendar``: Year-level calendar dimension with decade labels
          and 5-year period buckets.
        - ``dim_geography``: Unique country/territory dimension keyed by ``ISO``
          with ``Country`` and ``Continent`` attributes.
        - ``dim_disaster_type``: Unique hazard dimension keyed by
          ``disaster_type_id`` with high-level hazard category groupings.
        - ``fact_disaster_summary``: Aggregated fact table at the
          ``(Year, ISO, disaster_type_id)`` grain with record counts, observed
          counts, and coverage-safe impact sums (preserving ``NaN`` when all
          records in a slice are missing).
    """
    years = sorted(df["Year"].unique())
    dim_calendar = pd.DataFrame({"year": years})
    dim_calendar["decade_start"] = (dim_calendar["year"] // 10) * 10
    dim_calendar["decade_label"] = dim_calendar["decade_start"].apply(
        lambda d: f"{d}s"
    )
    dim_calendar["is_complete_decade"] = dim_calendar["year"] < 2020

    dim_geography = (
        df[["ISO", "Country", "Continent"]]
        .drop_duplicates(subset=["ISO"])
        .sort_values(["Continent", "Country"])
        .rename(columns={"ISO": "iso", "Country": "country", "Continent": "continent"})
        .reset_index(drop=True)
    )

    hydro_meteo = {"Flood", "Storm", "Extreme temperature", "Drought", "Wildfire", "Landslide", "Glacial lake outburst"}
    geophysical = {"Earthquake", "Volcanic activity", "Mass movement (dry)"}
    biological = {"Epidemic", "Insect infestation", "Animal accident"}

    def _hazard_group(dtype: str) -> str:
        if dtype in hydro_meteo:
            return "Hydro-Meteorological & Climatological"
        if dtype in geophysical:
            return "Geophysical"
        if dtype in biological:
            return "Biological"
        return "Other / Extra-Terrestrial"

    types_sorted = sorted(df["Disaster Type"].unique())
    dim_disaster_type = pd.DataFrame(
        {
            "disaster_type_id": range(1, len(types_sorted) + 1),
            "disaster_type": types_sorted,
            "hazard_group": [_hazard_group(t) for t in types_sorted],
        }
    )
    type_id_map = dict(
        zip(dim_disaster_type["disaster_type"], dim_disaster_type["disaster_type_id"])
    )

    fact = (
        df.groupby(["Year", "ISO", "Disaster Type"], dropna=False)
        .agg(
            records=("Dis No", "size"),
            distinct_events=("Event_ID", "nunique"),
            damage_observed=(DAMAGE, "count"),
            reported_damage_thousand_usd=(DAMAGE, lambda s: s.sum(min_count=1)),
            deaths_observed=("Total Deaths", "count"),
            reported_deaths=("Total Deaths", lambda s: s.sum(min_count=1)),
            affected_observed=("Total Affected", "count"),
            reported_affected=("Total Affected", lambda s: s.sum(min_count=1)),
        )
        .reset_index()
        .assign(disaster_type_id=lambda x: x["Disaster Type"].map(type_id_map))
        .rename(columns={"Year": "year", "ISO": "iso"})
        [
            [
                "year",
                "iso",
                "disaster_type_id",
                "records",
                "distinct_events",
                "damage_observed",
                "reported_damage_thousand_usd",
                "deaths_observed",
                "reported_deaths",
                "affected_observed",
                "reported_affected",
            ]
        ]
        .sort_values(["year", "iso", "disaster_type_id"])
        .reset_index(drop=True)
    )

    return {
        "dim_calendar": dim_calendar,
        "dim_geography": dim_geography,
        "dim_disaster_type": dim_disaster_type,
        "fact_disaster_summary": fact,
    }


def export_star_schema(df: pd.DataFrame, output_dir: str | Path) -> list[Path]:
    """Write Power BI star-schema CSV tables to ``output_dir``.

    Args:
        df: Cleaned DataFrame returned by :func:`src.analysis.prepare`.
        output_dir: Destination directory for exported CSV files.

    Returns:
        List of written CSV file paths.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    schema = build_star_schema(df)
    written: list[Path] = []
    for name, table in schema.items():
        target = out / f"{name}.csv"
        table.to_csv(target, index=False)
        written.append(target)
    return written

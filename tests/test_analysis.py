"""Unit and regression tests for data validation, metrics, and BI exports.

Verifies critical analytical invariants:
- Country-impact record counts include unnamed events (``size`` vs ``count``).
- Unknown impacts remain ``NaN`` and all-missing groups do not collapse to zero.
- Duplicate IDs and invalid years/months are properly handled or rejected.
- Power BI star-schema exports maintain referential integrity and null safety.
"""

from __future__ import annotations

import unittest

import pandas as pd

from src.analysis import DAMAGE, group_metrics, pareto, prepare
from src.bi_export import build_star_schema


def make_sample_raw() -> pd.DataFrame:
    """Create a minimal synthetic raw DataFrame covering key edge cases.

    Returns:
        Synthetic raw DataFrame with cross-border events, trailing whitespace,
        an out-of-window 2021 row, missing/invalid months, and missing vs. zero
        impact values.
    """
    return pd.DataFrame(
        {
            "Dis No": ["2020-0001-AAA", "2020-0001-BBB", "2021-0002-AAA"],
            "Year": [2020, 2020, 2021],
            "Country": ["A", "B", "A"],
            "ISO": ["AAA", "BBB", "AAA"],
            "Continent": ["X"] * 3,
            "Disaster Type": ["Storm ", "Storm", "Storm"],
            "Event Name": [None, "Named", None],
            "Start Month": [None, 13, 6],
            "Total Deaths": [None, 0, 1],
            "Total Affected": [None, 4, 3],
            DAMAGE: [None, 80, 20],
        }
    )


class MetricsTests(unittest.TestCase):
    """Regression test suite for core disaster analysis and BI export logic."""

    def test_window_grain_and_unknowns(self) -> None:
        """Verify window filtering, Event_ID derivation, whitespace trim, and month flags."""
        df = prepare(make_sample_raw())
        self.assertEqual(len(df), 2)
        self.assertEqual(df["Event_ID"].nunique(), 1)
        self.assertEqual(df["Disaster Type"].nunique(), 1)
        self.assertTrue(pd.isna(df.loc[0, "Total Deaths"]))
        self.assertEqual(df["Start Month"].isna().sum(), 2)
        self.assertEqual(df["Month_Invalid"].sum(), 1)

    def test_unnamed_records_count_and_unknown_sum(self) -> None:
        """Ensure unnamed records are counted and all-missing groups stay NaN."""
        df = prepare(make_sample_raw())
        result = group_metrics(df, ["Disaster Type"])
        self.assertEqual(result.loc[0, "records"], 2)
        self.assertEqual(result.loc[0, "damage_coverage_pct"], 50)
        result = group_metrics(df, ["Country"])
        self.assertTrue(
            pd.isna(
                result.loc[result["Country"] == "A", "reported_damage_thousand_usd"].iloc[0]
            )
        )

    def test_duplicate_ids_rejected(self) -> None:
        """Ensure duplicate country-impact IDs raise a ValueError."""
        raw = make_sample_raw()
        raw.loc[1, "Dis No"] = raw.loc[0, "Dis No"]
        with self.assertRaises(ValueError):
            prepare(raw)

    def test_pareto_unknown_excluded_zero_included(self) -> None:
        """Confirm Pareto denominator includes observed zeros and excludes nulls."""
        _, p = pareto(pd.DataFrame({DAMAGE: [80, 20, 0, None]}))
        self.assertEqual(p["observed_records"], 3)
        self.assertEqual(p["top_records"], 1)
        self.assertAlmostEqual(p["top_share_pct"], 100 / 3)

    def test_no_losses_has_no_threshold(self) -> None:
        """Confirm empty or all-zero loss inputs return no Pareto threshold."""
        for values in [[None, None], [0, 0]]:
            curve, p = pareto(pd.DataFrame({DAMAGE: values}))
            self.assertTrue(curve.empty)
            self.assertIsNone(p["top_records"])

    def test_star_schema_referential_integrity_and_null_safety(self) -> None:
        """Verify Power BI star schema foreign keys match dimensions and preserve NaN."""
        df = prepare(make_sample_raw())
        schema = build_star_schema(df)
        self.assertEqual(
            set(schema.keys()),
            {"dim_calendar", "dim_geography", "dim_disaster_type", "fact_disaster_summary"},
        )
        fact = schema["fact_disaster_summary"]
        self.assertTrue(set(fact["year"]).issubset(set(schema["dim_calendar"]["year"])))
        self.assertTrue(set(fact["iso"]).issubset(set(schema["dim_geography"]["iso"])))
        self.assertTrue(
            set(fact["disaster_type_id"]).issubset(
                set(schema["dim_disaster_type"]["disaster_type_id"])
            )
        )
        # Country AAA has only missing damage -> must remain NaN, not 0.
        aaa_row = fact[fact["iso"] == "AAA"].iloc[0]
        self.assertEqual(aaa_row["damage_observed"], 0)
        self.assertTrue(pd.isna(aaa_row["reported_damage_thousand_usd"]))


if __name__ == "__main__":
    unittest.main()

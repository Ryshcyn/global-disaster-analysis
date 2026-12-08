"""Global Disaster Analysis package.

Provides reproducible data validation, statistical aggregation, Power BI
star-schema exports, and publication-ready visualizations for historical
natural disaster records (1970-2020).
"""

from .analysis import (
    DAMAGE,
    END_YEAR,
    IMPACTS,
    REQUIRED,
    START_YEAR,
    group_metrics,
    load_data,
    pareto,
    prepare,
    source_fingerprint,
    summarize,
    tables,
)

__all__ = [
    "DAMAGE",
    "END_YEAR",
    "IMPACTS",
    "REQUIRED",
    "START_YEAR",
    "group_metrics",
    "load_data",
    "pareto",
    "prepare",
    "source_fingerprint",
    "summarize",
    "tables",
]

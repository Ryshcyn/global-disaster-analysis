"""Publication-grade static and interactive visualizations.

Produces a cohesive set of Matplotlib figures (200 DPI) and a self-contained
offline Plotly explorer using a unified editorial color palette, sans-serif
typography, insight-led titles, subtitles, and explicit methodology footnotes.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
import numpy as np
import pandas as pd
import plotly.express as px

from .analysis import pareto, summarize, tables

# Unified editorial palette
NAVY = "#1B365D"
SLATE_BLUE = "#3B6E9C"
LIGHT_BLUE = "#BFD7EA"
AMBER = "#D95F02"
TEAL = "#2A9D8F"
MUTED_GRAY = "#94A3B8"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
GRID_COLOR = "#E2E8F0"
CARD_BG = "#F8FAFC"
CARD_BORDER = "#CBD5E1"


def configure_theme() -> None:
    """Apply unified typography, spines, grid, and figure defaults to Matplotlib."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Avenir Next", "Arial", "DejaVu Sans"],
            "font.size": 10.5,
            "text.color": TEXT_DARK,
            "axes.labelcolor": TEXT_MUTED,
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.hashsalt": "disaster-analysis",
        }
    )


def _finalize_and_save(
    fig: plt.Figure,
    output: Path,
    name: str,
    title: str,
    subtitle: str,
    note: str,
    *,
    top: float = 0.84,
    bottom: float = 0.13,
    left: float = 0.09,
    right: float = 0.96,
    hspace: float | None = None,
) -> Path:
    """Apply consistent editorial header/footer layout and export a PNG figure.

    Args:
        fig: Matplotlib Figure to style and save.
        output: Target output directory.
        name: Base filename without extension.
        title: Primary insight-led headline.
        subtitle: Scope, metric, or time-window subtitle.
        note: Source and methodological boundary footnote.
        top: Top subplot margin fraction.
        bottom: Bottom subplot margin fraction.
        left: Left subplot margin fraction.
        right: Right subplot margin fraction.
        hspace: Optional vertical spacing between subplots.

    Returns:
        Path to the saved PNG file.
    """
    adjust_kwargs: dict[str, float] = {
        "top": top,
        "bottom": bottom,
        "left": left,
        "right": right,
    }
    if hspace is not None:
        adjust_kwargs["hspace"] = hspace
    fig.subplots_adjust(**adjust_kwargs)

    # Top accent bar
    fig.add_artist(
        plt.Line2D(
            [left, right],
            [0.975, 0.975],
            color=NAVY,
            linewidth=2.4,
            transform=fig.transFigure,
        )
    )
    fig.text(
        left,
        0.935,
        title,
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        va="top",
    )
    fig.text(
        left,
        0.892,
        subtitle,
        fontsize=10,
        color=TEXT_MUTED,
        va="top",
    )
    fig.text(
        left,
        0.025,
        f"Note: {note}",
        fontsize=8.5,
        color=TEXT_MUTED,
        va="bottom",
    )
    path = output / f"{name}.png"
    fig.savefig(path, dpi=200, metadata={"Software": "Global Disaster Analysis"})
    plt.close(fig)
    return path


def _make_executive_dashboard(
    df: pd.DataFrame,
    t: dict[str, pd.DataFrame],
    output: Path,
    window: str,
) -> Path:
    """Render an executive Power BI-style 1-page overview dashboard PNG.

    Combines four top-line KPI cards with four synchronized summary panels
    (annual trend, top hazard types, Pareto loss concentration, and annual
    loss vs. reporting coverage) to preview the Power BI Page 1 blueprint.

    Args:
        df: Cleaned DataFrame returned by :func:`src.analysis.prepare`.
        t: Dictionary of summary tables returned by :func:`src.analysis.tables`.
        output: Directory where the PNG will be saved.
        window: Formatted study window label (e.g. ``"1970–2020"``).

    Returns:
        Path to ``00_executive_dashboard.png``.
    """
    s = summarize(df)
    annual = t["annual"]
    types_top = t["types"].sort_values("records", ascending=False).head(6).iloc[::-1]
    curve, p = pareto(df)

    fig = plt.figure(figsize=(14, 9.2), facecolor="white")
    outer = gridspec.GridSpec(
        3,
        1,
        height_ratios=[0.16, 0.41, 0.43],
        hspace=0.36,
        top=0.86,
        bottom=0.10,
        left=0.06,
        right=0.92,
    )

    # Header bar
    fig.add_artist(
        plt.Line2D([0.06, 0.92], [0.975, 0.975], color=NAVY, linewidth=3.0, transform=fig.transFigure)
    )
    fig.text(
        0.06,
        0.952,
        f"Global Natural Disaster Analytics — Executive Overview ({window})",
        fontsize=16,
        fontweight="bold",
        color=TEXT_DARK,
        va="top",
    )
    fig.text(
        0.06,
        0.912,
        "Power BI Page 1 Blueprint  |  Country-level impact records, hazard mix, Pareto tail risk & reporting coverage",
        fontsize=10.5,
        color=TEXT_MUTED,
        va="top",
    )

    # Row 0: 4 KPI Cards
    kpi_gs = gridspec.GridSpecFromSubplotSpec(1, 4, subplot_spec=outer[0], wspace=0.14)
    kpis = [
        ("COUNTRY-IMPACT RECORDS", f"{s['records']:,}", f"{s['distinct_event_ids']:,} distinct events · {s['countries']} territories", NAVY),
        ("REPORTED NOMINAL LOSS", f"${s['reported_damage_trillion_usd']:.2f}T", f"Observed in {p['observed_records']:,} records (USD)", SLATE_BLUE),
        ("LOSS CONCENTRATION (80%)", f"{p['top_share_pct']:.1f}%", f"Top {p['top_records']:,} observed records drive 80% of loss", AMBER),
        ("ECONOMIC LOSS MISSINGNESS", f"{s['damage_missing_pct']:.1f}%", f"Deaths missing: {s['deaths_missing_pct']:.1f}% (never zero-filled)", TEAL),
    ]
    for idx, (label, val, sub, accent) in enumerate(kpis):
        ax_k = fig.add_subplot(kpi_gs[0, idx])
        ax_k.set_xlim(0, 1)
        ax_k.set_ylim(0, 1)
        ax_k.axis("off")
        rect = mpatches.FancyBboxPatch(
            (0.02, 0.05),
            0.96,
            0.90,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=CARD_BG,
            edgecolor=CARD_BORDER,
            linewidth=1.0,
        )
        ax_k.add_patch(rect)
        ax_k.plot([0.04, 0.96], [0.94, 0.94], color=accent, linewidth=3.2, solid_capstyle="round")
        ax_k.text(0.08, 0.78, label, fontsize=8.3, fontweight="bold", color=TEXT_MUTED, va="top")
        ax_k.text(0.08, 0.56, val, fontsize=20, fontweight="bold", color=accent, va="top")
        ax_k.text(0.08, 0.16, sub, fontsize=8.0, color=TEXT_MUTED, va="bottom")

    # Row 1: Annual Trend (left) + Top 6 Disaster Types (right)
    mid_gs = gridspec.GridSpecFromSubplotSpec(1, 2, subplot_spec=outer[1], wspace=0.22)
    ax1 = fig.add_subplot(mid_gs[0, 0])
    ax1.fill_between(annual["Year"], annual["records"], color=LIGHT_BLUE, alpha=0.45)
    ax1.plot(annual["Year"], annual["records"], color=NAVY, linewidth=2.1)
    peak_idx = int(annual["records"].idxmax())
    peak_yr, peak_val = int(annual.loc[peak_idx, "Year"]), int(annual.loc[peak_idx, "records"])
    ax1.scatter([peak_yr], [peak_val], color=AMBER, s=40, zorder=5)
    ax1.annotate(
        f"Peak: {peak_yr} ({peak_val:,})",
        xy=(peak_yr, peak_val),
        xytext=(peak_yr - 14, peak_val - 40),
        fontsize=8.8,
        fontweight="bold",
        color=AMBER,
        arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.1},
    )
    ax1.set_title("Annual Country-Impact Records", loc="left", fontsize=11.5, pad=8)
    ax1.set_ylabel("Records", fontsize=9.5)
    ax1.set_ylim(0, peak_val * 1.16)
    ax1.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)

    ax2 = fig.add_subplot(mid_gs[0, 1])
    bar_colors = [NAVY if dtype in {"Flood", "Storm"} else SLATE_BLUE for dtype in types_top["Disaster Type"]]
    ax2.barh(types_top["Disaster Type"], types_top["records"], color=bar_colors, height=0.68)
    ax2.bar_label(ax2.containers[0], padding=4, fmt="{:,.0f}", fontsize=8.8, color=TEXT_DARK)
    ax2.set_title("Top 6 Disaster Types (Flood & Storm = 63.1%)", loc="left", fontsize=11.5, pad=8)
    ax2.set_xlim(0, types_top["records"].max() * 1.18)
    ax2.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.8)

    # Row 2: Pareto Concentration (left) + Annual Reported Loss & Coverage (right)
    bot_gs = gridspec.GridSpecFromSubplotSpec(1, 2, subplot_spec=outer[2], wspace=0.22)
    ax3 = fig.add_subplot(bot_gs[0, 0])
    if len(curve):
        x_p = np.r_[0, curve["record_share_pct"]]
        y_p = np.r_[0, curve["damage_share_pct"]]
        ax3.fill_between(x_p, y_p, color=LIGHT_BLUE, alpha=0.35)
        ax3.plot(x_p, y_p, color=NAVY, linewidth=2.2)
        ax3.axhline(80, color=TEXT_MUTED, linestyle="--", linewidth=0.9)
        ax3.axvline(p["top_share_pct"], color=AMBER, linestyle=":", linewidth=1.6)
        ax3.scatter([p["top_share_pct"]], [80], color=AMBER, s=42, zorder=5)
        ax3.annotate(
            f"{p['top_share_pct']:.1f}% ({p['top_records']:,} records)\ndrive 80% of reported loss",
            xy=(p["top_share_pct"], 80),
            xytext=(24, 46),
            fontsize=8.8,
            fontweight="bold",
            color=AMBER,
            arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.1},
        )
    ax3.set_title("Pareto Concentration of Observed Economic Loss", loc="left", fontsize=11.5, pad=8)
    ax3.set_xlabel("Share of observed-loss records (largest first)", fontsize=9)
    ax3.set_ylabel("Cumulative loss share", fontsize=9)
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 104)
    ax3.xaxis.set_major_formatter(PercentFormatter())
    ax3.yaxis.set_major_formatter(PercentFormatter())
    ax3.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)

    ax4 = fig.add_subplot(bot_gs[0, 1])
    loss_b = annual["reported_damage_thousand_usd"] / 1e6
    ax4.bar(annual["Year"], loss_b, color=SLATE_BLUE, alpha=0.82, width=0.78, label="Reported Loss (USD B)")
    ax4.set_title("Annual Reported Loss (Bars) vs. Coverage % (Line)", loc="left", fontsize=11.5, pad=8)
    ax4.set_ylabel("Reported loss (USD B)", fontsize=9, color=SLATE_BLUE)
    ax4.set_ylim(0, loss_b.max() * 1.18)
    ax4.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)

    ax4_r = ax4.twinx()
    ax4_r.spines["top"].set_visible(False)
    ax4_r.spines["right"].set_color(AMBER)
    ax4_r.plot(annual["Year"], annual["damage_coverage_pct"], color=AMBER, linewidth=1.9, label="Loss Coverage (%)")
    ax4_r.set_ylabel("Loss coverage (%)", fontsize=9, color=AMBER)
    ax4_r.set_ylim(0, 100)
    ax4_r.yaxis.set_major_formatter(PercentFormatter())
    ax4_r.tick_params(axis="y", colors=AMBER)

    fig.text(
        0.06,
        0.015,
        "Source: Historical EM-DAT/Kaggle snapshot (1970–2020, n = 14,329 country-impact records). Nominal USD; missing impacts retained as unknown. "
        "Reproducible via `python -m src.run` & Power BI star schema (`reports/bi/`).",
        fontsize=8.3,
        color=TEXT_MUTED,
        va="bottom",
    )
    path = output / "00_executive_dashboard.png"
    fig.savefig(path, dpi=200, metadata={"Software": "Global Disaster Analysis"})
    plt.close(fig)
    return path


def make_figures(df: pd.DataFrame, output: str | Path) -> list[Path]:
    """Generate all static PNG charts and the offline interactive HTML ranking.

    Args:
        df: Cleaned DataFrame returned by :func:`src.analysis.prepare`.
        output: Directory path where figures will be written.

    Returns:
        List of generated PNG file paths (in sequential order).
    """
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    configure_theme()

    t = tables(df)
    window = f"{df['Year'].min()}–{df['Year'].max()}"
    files: list[Path] = []

    # 00: Executive Overview Dashboard Preview
    files.append(_make_executive_dashboard(df, t, output_dir, window))

    # 01: Annual Country-Impact Records
    annual = t["annual"]
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.fill_between(annual["Year"], annual["records"], color=LIGHT_BLUE, alpha=0.45)
    ax.plot(annual["Year"], annual["records"], color=NAVY, linewidth=2.3, label="Annual records")
    rolling_5y = annual["records"].rolling(5, min_periods=3).mean()
    ax.plot(
        annual["Year"],
        rolling_5y,
        color=AMBER,
        linewidth=1.8,
        linestyle="--",
        label="5-year rolling average",
    )
    peak_idx = int(annual["records"].idxmax())
    peak_yr = int(annual.loc[peak_idx, "Year"])
    peak_val = int(annual.loc[peak_idx, "records"])
    ax.scatter([peak_yr], [peak_val], color=AMBER, s=48, zorder=5)
    ax.annotate(
        f"Window peak: {peak_yr} ({peak_val:,} records)",
        xy=(peak_yr, peak_val),
        xytext=(peak_yr - 15, peak_val + 25),
        fontsize=9.5,
        fontweight="bold",
        color=AMBER,
        arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.2},
    )
    ax.set(xlabel="Year", ylabel="Country-impact records", ylim=(0, peak_val * 1.18))
    ax.set_xticks([1970, 1980, 1990, 2000, 2010, 2020])
    ax.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "01_annual_records",
            f"Recorded Disaster Impacts Peaked in {peak_yr} Before Stabilizing",
            f"Annual country-level disaster impact records with 5-year rolling mean | {window} (n = {len(df):,})",
            "Counts reflect both hazard occurrence and historical reporting coverage; no causal attribution.",
        )
    )

    # 02: Disaster Type Mix
    types = t["types"].sort_values("records")
    flood_storm_share = (
        types.set_index("Disaster Type").loc[["Flood", "Storm"], "records"].sum() / len(df) * 100
    )
    fig, ax = plt.subplots(figsize=(10.5, 6.8))
    colors = [
        NAVY if dtype in {"Flood", "Storm"} else SLATE_BLUE
        for dtype in types["Disaster Type"]
    ]
    ax.barh(types["Disaster Type"], types["records"], color=colors, height=0.72)
    ax.bar_label(ax.containers[0], padding=5, fmt="{:,.0f}", fontsize=9.2, color=TEXT_DARK)
    ax.set(xlabel="Country-impact records", xlim=(0, types["records"].max() * 1.15))
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "02_disaster_types",
            f"Floods and Storms Account for {flood_storm_share:.1f}% of All Recorded Impacts",
            f"Country-impact records by disaster type (all categories retained) | {window}",
            "Every record is counted, including unnamed events. Categories retain the legacy snapshot taxonomy.",
            left=0.22,
            top=0.86,
            bottom=0.11,
        )
    )

    # 03: Missing Data by Field
    quality = t["quality"].copy()
    quality["label"] = [
        "Total Deaths",
        "Total Affected",
        "Economic Loss",
        "Start Month",
    ]
    quality = quality.sort_values("missing_pct")
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    bar_cols = [AMBER if v >= 50 else SLATE_BLUE for v in quality["missing_pct"]]
    ax.barh(quality["label"], quality["missing_pct"], color=bar_cols, height=0.58)
    ax.set(xlabel="Missing share of country-impact records", xlim=(0, 100))
    ax.xaxis.set_major_formatter(PercentFormatter())
    ax.bar_label(
        ax.containers[0],
        labels=[f"{x:.2f}%" for x in quality["missing_pct"]],
        padding=6,
        fontsize=10,
        fontweight="bold",
        color=TEXT_DARK,
    )
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "03_missingness",
            "Two-Thirds of Records Lack Economic Loss Data",
            f"Share of missing values across core analytical fields | {window} (n = {len(df):,})",
            "Unknown impacts are preserved as missing values; missingness never implies zero damage or zero casualties.",
            left=0.16,
            bottom=0.15,
        )
    )

    # 04: Pareto Loss Concentration
    curve, p = pareto(df)
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    if len(curve):
        x_vals = np.r_[0, curve["record_share_pct"]]
        y_vals = np.r_[0, curve["damage_share_pct"]]
        ax.fill_between(x_vals, y_vals, color=LIGHT_BLUE, alpha=0.4)
        ax.plot(x_vals, y_vals, color=NAVY, linewidth=2.4)
        ax.axhline(80, color=TEXT_MUTED, linestyle="--", linewidth=1.0)
        ax.axvline(p["top_share_pct"], color=AMBER, linestyle=":", linewidth=1.8)
        ax.scatter([p["top_share_pct"]], [80], color=AMBER, s=55, zorder=5)
        ax.annotate(
            f"Top {p['top_records']:,} records ({p['top_share_pct']:.2f}%)\ncontribute 80% of reported loss",
            xy=(p["top_share_pct"], 80),
            xytext=(24, 52),
            fontsize=10,
            fontweight="bold",
            color=AMBER,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF7ED", "edgecolor": AMBER, "lw": 0.9},
            arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.3},
        )
    ax.set(
        xlabel="Share of records with observed economic loss (ranked largest first)",
        ylabel="Cumulative share of reported loss",
        xlim=(0, 100),
        ylim=(0, 104),
    )
    ax.xaxis.set_major_formatter(PercentFormatter())
    ax.yaxis.set_major_formatter(PercentFormatter())
    ax.grid(axis="both", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "04_loss_concentration",
            f"Extreme Tail Risk: {p['top_share_pct']:.1f}% of Observed Records Drive 80% of Losses",
            f"Pareto cumulative concentration curve of reported economic damages | {window}",
            f"Denominator: {p['observed_records']:,} records with observed loss; missing-loss records excluded. Nominal USD.",
        )
    )

    # 05: Annual Reported Loss & Data Coverage
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.4), sharex=True)
    loss_b = annual["reported_damage_thousand_usd"] / 1e6
    axes[0].fill_between(annual["Year"], loss_b, color=LIGHT_BLUE, alpha=0.45)
    axes[0].plot(annual["Year"], loss_b, color=NAVY, linewidth=2.2)
    top2 = annual.nlargest(2, "reported_damage_thousand_usd").sort_values("Year")
    offsets = [(-9.5, 22), (-4.0, 56)]
    for (_, row), (dx, dy) in zip(top2.iterrows(), offsets):
        yr = int(row["Year"])
        val = row["reported_damage_thousand_usd"] / 1e6
        axes[0].scatter([yr], [val], color=AMBER, s=42, zorder=5)
        axes[0].annotate(
            f"{yr}: ${val:,.0f}B",
            xy=(yr, val),
            xytext=(yr + dx, val + dy),
            fontsize=9,
            fontweight="bold",
            color=AMBER,
            arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.0},
        )
    axes[0].set(ylabel="Reported loss (USD billions)", ylim=(0, loss_b.max() * 1.28))
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x:,.0f}B"))

    axes[1].fill_between(annual["Year"], annual["damage_coverage_pct"], color="#FED7AA", alpha=0.4)
    axes[1].plot(annual["Year"], annual["damage_coverage_pct"], color=AMBER, linewidth=2.1)
    low_idx = int(annual["damage_coverage_pct"].idxmin())
    low_yr = int(annual.loc[low_idx, "Year"])
    low_val = float(annual.loc[low_idx, "damage_coverage_pct"])
    axes[1].scatter([low_yr], [low_val], color=NAVY, s=42, zorder=5)
    axes[1].annotate(
        f"Low coverage: {low_yr} ({low_val:.1f}%)",
        xy=(low_yr, low_val),
        xytext=(low_yr - 15, 68),
        fontsize=9,
        fontweight="bold",
        color=NAVY,
        arrowprops={"arrowstyle": "->", "color": NAVY, "lw": 1.0},
    )
    axes[1].set(ylabel="Records with loss data", xlabel="Year", ylim=(0, 100))
    axes[1].yaxis.set_major_formatter(PercentFormatter())
    axes[1].set_xticks([1970, 1980, 1990, 2000, 2010, 2020])
    for ax in axes:
        ax.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "05_loss_and_coverage",
            "Annual Loss Spikes Must Be Interpreted Alongside Reporting Coverage",
            f"Top: Nominal reported economic loss (USD billions)  |  Bottom: Annual loss reporting coverage | {window}",
            "Nominal USD without inflation or asset-exposure adjustment. Missing losses are excluded, so totals reflect reported amounts only.",
            top=0.84,
            bottom=0.12,
            hspace=0.16,
        )
    )

    # 06: Calendar Month Distribution
    monthly = t["monthly"]
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    top_months = set(monthly.nlargest(3, "records")["month"].tolist())
    m_colors = [NAVY if m in top_months else SLATE_BLUE for m in monthly["month"]]
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    ax.bar(monthly["month"], monthly["records"], color=m_colors, width=0.68)
    ax.bar_label(ax.containers[0], padding=4, fmt="{:,.0f}", fontsize=8.8, color=TEXT_DARK)
    ax.set(
        xlabel="Start calendar month",
        ylabel="Country-impact records",
        ylim=(0, monthly["records"].max() * 1.15),
    )
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels)
    ax.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "06_calendar_month",
            "January, July, and August Record the Highest Global Impact Counts",
            f"Recorded disaster impacts by calendar start month | {window} (valid-month n = {int(monthly['records'].sum()):,})",
            f"{int(df['Start Month'].isna().sum()):,} records without a valid start month excluded; no global season labels or date imputation.",
            bottom=0.14,
        )
    )

    # 07: Disaster Type × Continent Heatmap
    matrix = t["type_continent"]
    # Sort rows by total frequency descending for clearer visual hierarchy
    row_order = matrix.sum(axis=1).sort_values(ascending=False).index
    col_order = matrix.sum(axis=0).sort_values(ascending=False).index
    matrix = matrix.loc[row_order, col_order]

    fig, ax = plt.subplots(figsize=(11.2, 7.6))
    image = ax.imshow(matrix, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(len(matrix.columns)), matrix.columns, fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(matrix.index)), matrix.index, fontsize=9.5)
    midpoint = matrix.to_numpy().max() * 0.52
    for (i, j), value in np.ndenumerate(matrix.to_numpy()):
        ax.text(
            j,
            i,
            f"{value:,}",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold" if value >= 500 else "normal",
            color="white" if value > midpoint else TEXT_DARK,
        )
    cbar = fig.colorbar(image, ax=ax, label="Country-impact records", shrink=0.82, pad=0.02)
    cbar.outline.set_visible(False)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "07_type_continent",
            "Hazard Profiles Diverge Sharply Across Continents",
            f"Cross-tabulation of disaster type and continent (sorted by total frequency) | {window}",
            "Includes unnamed records. Zeros indicate no records in this snapshot, not proof of zero hazard.",
            left=0.22,
            right=0.95,
            top=0.87,
            bottom=0.09,
        )
    )

    # 08: Top 10 Countries (Static) & Top 20 Interactive Explorer (HTML)
    country = t["countries"].sort_values("records", ascending=False).head(20)
    top10 = country.head(10).sort_values("records")
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    c_colors = [NAVY if i >= 7 else SLATE_BLUE for i in range(len(top10))]
    ax.barh(top10["Country"], top10["records"], color=c_colors, height=0.68)
    ax.bar_label(ax.containers[0], padding=5, fmt="{:,.0f}", fontsize=9.5, color=TEXT_DARK)
    ax.set(xlabel="Country-impact records", xlim=(0, top10["records"].max() * 1.15))
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.8)
    files.append(
        _finalize_and_save(
            fig,
            output_dir,
            "08_country_records",
            "United States, China, and India Lead Global Record Counts",
            f"Top 10 countries or territories by recorded disaster impacts | {window}",
            "Absolute counts; not normalized for population, land area, asset exposure, or reporting coverage.",
            left=0.24,
            top=0.85,
            bottom=0.13,
        )
    )

    # Interactive HTML (offline-capable)
    country_plot = country.sort_values("records").copy()
    country_plot["reported_damage_billion_usd"] = (
        country_plot["reported_damage_thousand_usd"] / 1e6
    )
    fig_px = px.bar(
        country_plot,
        x="records",
        y="Country",
        orientation="h",
        color="damage_coverage_pct",
        color_continuous_scale=["#CBD5E1", SLATE_BLUE, NAVY],
        hover_data={
            "records": ":,",
            "damage_coverage_pct": ":.1f",
            "reported_damage_billion_usd": ":,.2f",
            "ISO": True,
        },
        title=f"Top 20 Countries by Recorded Disaster Impacts ({window}) — Colored by Loss Coverage %",
        labels={
            "records": "Country-impact records",
            "damage_coverage_pct": "Loss coverage (%)",
            "reported_damage_billion_usd": "Reported loss (USD billions)",
        },
    )
    fig_px.update_layout(
        template="plotly_white",
        font={"family": "Avenir Next, Arial, sans-serif", "color": TEXT_DARK},
        height=740,
        margin={"l": 165, "r": 40, "t": 80, "b": 90},
        annotations=[
            {
                "text": "Country totals reflect reporting coverage and exposure; they are not normalized risk rates. Hover for nominal loss (USD B) & coverage.",
                "x": 0,
                "y": -0.12,
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 11, "color": TEXT_MUTED},
            }
        ],
    )
    fig_px.write_html(
        output_dir / "08_country_explorer.html",
        include_plotlyjs=True,
        full_html=True,
        div_id="country-impact-ranking",
    )
    return files

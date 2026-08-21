"""ENSO forecast and diagnostic plotting helpers."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import MaxNLocator

from .analysis import PHASE_COLORS
from .base import normalise_text

_TYPE_COLORS = {
    "Dynamical": "steelblue",
    "Statistical": "darkorange",
    "Average": "black",
}
_DEFAULT_COLOR = "gray"


def plot_noaa_outlook(
    df: pd.DataFrame,
    init_month: str = "Aug",
    init_year: int = 2026,
    ax: Axes | None = None,
    save_path: str | Path | None = None,
) -> Axes:
    """Plot NOAA CPC Official ENSO Outlook RONI fan chart with percentile bands."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    else:
        fig = ax.figure

    season_col = "Season" if "Season" in df.columns else "season"
    seasons = df[season_col].tolist()
    x = np.arange(len(seasons))

    # Helper to parse percentile column
    def _col(name: str):
        for c in df.columns:
            if normalise_text(c) == normalise_text(name):
                return pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
        return np.zeros(len(seasons))

    p5 = _col("5%")
    p15 = _col("15%")
    p25 = _col("25%")
    p50 = _col("50%")
    p75 = _col("75%")
    p85 = _col("85%")
    p95 = _col("95%")

    # Shading bands
    ax.fill_between(x, p5, p95, color="#dbe5fc", alpha=0.9, label="5% to 95%\n(middle 90% range)")
    ax.fill_between(x, p15, p85, color="#a9c2f6", alpha=0.9, label="15% to 85%\n(middle 70% range)")
    ax.fill_between(x, p25, p75, color="#6b8ee8", alpha=0.9, label="25% to 75%\n(middle 50% range)")

    # Mean / 50% line
    ax.plot(x, p50, color="#000080", linewidth=1.2, label="Mean")

    # Aesthetics matching NOAA official graphics
    ax.set_xticks(x)
    ax.set_xticklabels(seasons, fontsize=15)
    ax.set_xlabel("Season", fontsize=15, labelpad=8)
    ax.set_ylabel("RONI value (°C)", fontsize=15, labelpad=8)
    ax.tick_params(axis="y", labelsize=14)

    ax.set_title(f"NOAA CPC Official ENSO Outlook (issued {init_month} {init_year})", fontsize=18, pad=25)
    ax.text(0.5, 1.02, "Relative Oceanic Niño Index (RONI)", transform=ax.transAxes, ha="center", fontsize=13)

    y_max = max(p95.max() if len(p95) else 3.5, 3.5)
    ax.set_ylim(bottom=0, top=y_max * 1.06)
    ax.grid(axis="y", linestyle="--", alpha=0.7, color="#cccccc")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(title=r"$\bf{Forecast\ Ranges:}$", fontsize=9, title_fontsize=9, loc="upper right", framealpha=0.92)
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return ax


def _extract_probability_series(df: pd.DataFrame, *keys: str) -> np.ndarray:
    """Extract numeric values from DataFrame by matching any candidate column name."""
    for k in keys:
        if k in df.columns:
            return pd.to_numeric(df[k], errors="coerce").fillna(0).to_numpy(dtype=float)
        for c in df.columns:
            if normalise_text(c) == normalise_text(k):
                return pd.to_numeric(df[c], errors="coerce").fillna(0).to_numpy(dtype=float)
    return np.zeros(len(df), dtype=float)


def plot_noaa_probabilities(
    df: pd.DataFrame,
    init_month: str = "Aug",
    init_year: int = 2026,
    ax: Axes | None = None,
    save_path: str | Path | None = None,
) -> Axes:
    """Plot Official NOAA CPC ENSO Probabilities clustered bar chart."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    else:
        fig = ax.figure

    season_col = "season" if "season" in df.columns else "Season"
    seasons = df[season_col].tolist()
    x = np.arange(len(seasons))
    width = 0.28

    p_la = _extract_probability_series(df, "p_lanina", "lanina", "la nina", "la niña")
    p_neu = _extract_probability_series(df, "p_neutral", "neutral")
    p_el = _extract_probability_series(df, "p_elnino", "elnino", "el nino", "el niño")

    ax.bar(x - width, p_la, width=width, color="#2979ff", edgecolor="#1a53ff", label="La Niña")
    ax.bar(x, p_neu, width=width, color="#cccccc", edgecolor="#999999", label="Neutral")
    ax.bar(x + width, p_el, width=width, color="#ff4c33", edgecolor="#d9381e", label="El Niño")

    ax.set_xticks(x)
    ax.set_xticklabels(seasons, fontsize=14)
    ax.set_xlabel("Season", fontsize=14, labelpad=8)
    ax.set_ylabel("Percent Chance (%)", fontsize=14, labelpad=8)
    ax.set_ylim(0, 100)
    ax.tick_params(axis="y", labelsize=13)

    ax.set_title(f"Official NOAA CPC ENSO Probabilities (issued {init_month} {init_year})", fontsize=18, pad=22)
    ax.text(
        0.5, 1.02,
        "based on -0.5°/+0.5°C thresholds in ERSSTv6 Relative Niño-3.4 index/RONI",
        transform=ax.transAxes, ha="center", fontsize=12,
    )

    ax.grid(axis="y", linestyle="-", alpha=0.3, color="#cccccc")
    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)

    handles, labels = ax.get_legend_handles_labels()
    # Order: El Nino, Neutral, La Nina (matching official NOAA graphic)
    order = [2, 1, 0]
    ax.legend([handles[i] for i in order], [labels[i] for i in order], fontsize=11, loc="upper right")
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return ax


def plot_noaa_strengths(
    df: pd.DataFrame,
    init_month: str = "Aug",
    init_year: int = 2026,
    ax: Axes | None = None,
    save_path: str | Path | None = None,
) -> Axes:
    """Plot NOAA CPC ENSO Strength Probabilities stacked bar chart."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(11, 6.5), dpi=150)
    else:
        fig = ax.figure

    season_col = "Season" if "Season" in df.columns else "season"
    seasons = df[season_col].tolist()
    x = np.arange(len(seasons))

    # Categories in column index order (1 to 9):
    # La Niña (Very Strong -> Strong -> Moderate -> Weak), Neutral, El Niño (Weak -> Moderate -> Strong -> Very Strong)
    categories = [
        ("Very Strong La Niña\nindex ≤ -2.0°C", 1, "<=-2.0", "#0000cc", "#000088", 1.0),
        ("Strong La Niña\n-1.5°C ≥ index > -2.0°C", 2, "-1.5>=index>-2.0", "#3366ff", "#0000cc", 1.0),
        ("Moderate La Niña\n-1.0°C ≥ index > -1.5°C", 3, "-1.0>=index>-1.5", "#809fff", "#0000ff", 1.0),
        ("Weak La Niña\n-0.5°C ≥ index > -1.0°C", 4, "-0.5>=index>-1.0", "#ffffff", "#0000ff", 1.5),
        ("Neutral\n−0.5°C < index < 0.5°C", 5, "-0.5<index<0.5", "#cccccc", "#999999", 1.0),
        ("Weak El Niño\n0.5°C ≤ index < 1.0°C", 6, "0.5<=index<1.0", "#ffffff", "#ff0000", 1.5),
        ("Moderate El Niño\n1.0°C ≤ index < 1.5°C", 7, "1.0<=index<1.5", "#ff9999", "#ff0000", 1.0),
        ("Strong El Niño\n1.5°C ≤ index < 2.0°C", 8, "1.5<=index<2.0", "#ff4d4d", "#cc0000", 1.0),
        ("Very Strong El Niño\nindex ≥ 2.0°C", 9, "index>=2.0", "#990000", "#660000", 1.0),
    ]

    norm_cols = {normalise_text(c): c for c in df.columns}
    has_10_cols = (df.shape[1] == 10)
    bottom = np.zeros(len(seasons))
    width = 0.38

    for label, col_idx, key, facecolor, edgecolor, lw in categories:
        vals = None
        if has_10_cols and col_idx < df.shape[1]:
            vals = pd.to_numeric(df.iloc[:, col_idx], errors="coerce").fillna(0).to_numpy(dtype=float)
        else:
            for n_key, orig_col in norm_cols.items():
                if normalise_text(key) in n_key:
                    vals = pd.to_numeric(df[orig_col], errors="coerce").fillna(0).to_numpy(dtype=float)
                    break
        if vals is None:
            vals = np.zeros(len(seasons))

        ax.bar(
            x, vals, bottom=bottom, width=width,
            facecolor=facecolor, edgecolor=edgecolor, linewidth=lw
        )
        bottom += vals

    ax.set_xticks(x)
    ax.set_xticklabels(seasons, fontsize=14)
    ax.set_xlabel("Season", fontsize=14, labelpad=8)
    ax.set_ylabel("Percent Chance (%)", fontsize=14, labelpad=8)
    ax.set_ylim(0, 100)
    ax.tick_params(axis="y", labelsize=13)

    ax.set_title(f"NOAA CPC ENSO Strength Probabilities (issued {init_month} {init_year})", fontsize=18, pad=22)
    ax.text(
        0.5, 1.02,
        "based on thresholds in ERSSTv6 Relative Niño-3.4 index/RONI",
        transform=ax.transAxes, ha="center", fontsize=12,
    )

    ax.grid(axis="y", linestyle="-", alpha=0.3, color="#cccccc")

    legend_patches = [
        mpatches.Patch(facecolor=fc, edgecolor=ec, linewidth=lw, label=lbl)
        for lbl, col_idx, key, fc, ec, lw in reversed(categories)
    ]
    ax.legend(handles=legend_patches, bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8.5, framealpha=0.95)

    note_text = (
        "Stronger events do not always\n"
        "mean bigger weather and climate\n"
        "impacts. Stronger events can\n"
        "make it more likely that certain\n"
        "impacts could occur."
    )
    ax.text(
        1.02, 0.05, note_text, transform=ax.transAxes, fontsize=8,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#ffffff", edgecolor="#aaaaaa"),
    )

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return ax


def plot_enso_predictions(
    df: pd.DataFrame,
    init_month: str,
    init_year: int,
    ax: Axes | None = None,
    save_path: str | Path | None = None,
    **kwargs,
) -> Axes:
    """Plot ENSO forecast predictions (IRI plume or NOAA outlook)."""
    # If given NOAA Outlook format with 5%..95% columns
    if "5%" in df.columns and "95%" in df.columns:
        return plot_noaa_outlook(df, init_month=init_month, init_year=init_year, ax=ax, save_path=save_path, **kwargs)

    if ax is None:
        fig, ax = plt.subplots(figsize=(11, 5), dpi=150)
    else:
        fig = ax.figure

    season_cols = [c for c in df.columns if c not in ("Model", "Type")]
    ax.axhline(0, color="gray", linewidth=0.8, linestyle=":", zorder=1)

    for _, row in df.iterrows():
        model_type = row.get("Type", "")
        is_avg = model_type == "Average" or str(row.get("Model", "")).endswith("AVG")
        color = _TYPE_COLORS.get(model_type, _DEFAULT_COLOR)
        vals = row[season_cols].to_numpy(dtype=float)

        ax.plot(
            season_cols,
            vals,
            color=color,
            linewidth=2.2 if is_avg else 0.8,
            linestyle="--" if is_avg else "-",
            alpha=1.0 if is_avg else 0.35,
            label=row["Model"] if is_avg else None,
            zorder=3 if is_avg else 2,
        )

    ax.set_title(f"ENSO Nino 3.4 Forecast — {init_month} {init_year}", fontsize=13)
    ax.set_xlabel("Season")
    ax.set_ylabel("SST Anomaly (°C)")
    ax.tick_params(axis="x", rotation=45)

    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, fontsize=9, loc="upper right")

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return ax


def plot_enso_forecast(
    df: pd.DataFrame,
    init_month: str = "Aug",
    init_year: int = 2026,
    product: str = "outlook",
    source: str = "noaa",
    ax: Axes | None = None,
    save_path: str | Path | None = None,
    **kwargs,
) -> Axes:
    """Master visualizer dispatching to the appropriate plot function."""
    prod = product.lower().strip()
    src = source.lower().strip()

    if src == "noaa":
        if prod in ("outlook", "roni_outlook"):
            return plot_noaa_outlook(df, init_month, init_year, ax=ax, save_path=save_path, **kwargs)
        elif prod in ("probabilities", "probs"):
            return plot_noaa_probabilities(df, init_month, init_year, ax=ax, save_path=save_path, **kwargs)
        elif prod in ("strengths", "strength_probs"):
            return plot_noaa_strengths(df, init_month, init_year, ax=ax, save_path=save_path, **kwargs)

    return plot_enso_predictions(df, init_month, init_year, ax=ax, save_path=save_path, **kwargs)


def plot_enso_phase_metric(
    merged_or_summary: pd.DataFrame,
    phase_summary: pd.DataFrame | None = None,
    *,
    value_col: str | None = None,
    weighted_value: float | None = None,
    unconditional_value: float | None = None,
    year_col: str = "year",
    metric_label: str = "Loss ratio (%)",
    scale: float = 1.0,
    title: str = "ENSO-Conditional Metric",
    figsize: tuple[float, float] | None = None,
    ax: Axes | None = None,
    save_path: str | Path | None = None,
    **kwargs,
) -> Axes | tuple:
    """Plot ENSO-conditional metric diagnostics.

    Supports either a single-panel bar chart (when given `phase_summary`) or
    a two-panel diagnostic with time series scatter (when given `merged` and `phase_summary`).
    """
    # Case 1: Only one summary DataFrame provided (single-panel bar chart)
    if phase_summary is None:
        summary_df = merged_or_summary
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize or (8, 5), dpi=150)
        else:
            fig = ax.figure

        phase_col = "enso_phase" if "enso_phase" in summary_df.columns else "phase"
        val_col = "value" if "value" in summary_df.columns else ("weighted_mean" if "weighted_mean" in summary_df.columns else summary_df.columns[1])
        
        phases = summary_df[phase_col].tolist()
        heights = summary_df[val_col].tolist()
        
        bars = ax.bar(
            phases, heights,
            color=[PHASE_COLORS.get(p, _DEFAULT_COLOR) for p in phases],
            edgecolor="black", linewidth=0.8, width=0.55,
        )
        if unconditional_value is not None:
            ax.axhline(unconditional_value, color="black", ls="--", lw=1.5,
                       label=f"Unconditional ({unconditional_value:.2f})")
        if weighted_value is not None:
            ax.axhline(weighted_value, color="red", ls="-", lw=2,
                       label=f"ENSO-weighted ({weighted_value:.2f})")

        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.2f}",
                    ha="center", va="bottom", fontsize=10)

        ax.set_ylabel(metric_label, fontsize=12)
        ax.set_title(title, fontsize=13, fontweight="bold")
        if unconditional_value is not None or weighted_value is not None:
            ax.legend(fontsize=9)
        ax.grid(axis="y", alpha=0.35)
        fig.tight_layout()
        if save_path:
            fig.savefig(save_path, bbox_inches="tight")
        return ax

    # Case 2: Two-panel diagnostic (merged + phase_summary)
    merged = merged_or_summary
    fig, axes = plt.subplots(1, 2, figsize=figsize or (16, 6))

    phases = phase_summary["enso_phase"].tolist() if "enso_phase" in phase_summary.columns else phase_summary["phase"].tolist()
    val_col = "value" if "value" in phase_summary.columns else ("weighted_mean" if "weighted_mean" in phase_summary.columns else phase_summary.columns[1])
    heights = phase_summary[val_col].tolist()
    bars = axes[0].bar(
        phases, heights,
        color=[PHASE_COLORS.get(p, _DEFAULT_COLOR) for p in phases],
        edgecolor="black", linewidth=0.8, width=0.55,
    )
    if unconditional_value is not None:
        axes[0].axhline(unconditional_value, color="black", ls="--", lw=1.5,
                        label=f"Unconditional ({unconditional_value:.2f})")
    if weighted_value is not None:
        axes[0].axhline(weighted_value, color="red", ls="-", lw=2,
                        label=f"ENSO-weighted ({weighted_value:.2f})")
    for bar, (_, row) in zip(bars, phase_summary.iterrows()):
        n_str = f"\n(n={int(row['n_years'])})" if "n_years" in row else ""
        axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                     f"{bar.get_height():.2f}{n_str}",
                     ha="center", va="bottom", fontsize=10)
    axes[0].set_ylabel(metric_label, fontsize=12)
    axes[0].set_title("By ENSO phase", fontsize=13, fontweight="bold")
    if unconditional_value is not None or weighted_value is not None:
        axes[0].legend(fontsize=9)
    axes[0].grid(axis="y", alpha=0.35)

    if value_col and value_col in merged.columns and year_col in merged.columns:
        ordered = merged.sort_values(year_col)
        axes[1].plot(ordered[year_col], ordered[value_col] * scale,
                     color="grey", lw=1, alpha=0.5, zorder=2)
        ph_col = "enso_phase" if "enso_phase" in ordered.columns else "phase"
        for _, row in ordered.iterrows():
            axes[1].scatter(row[year_col], row[value_col] * scale, s=110, zorder=3,
                            color=PHASE_COLORS.get(row[ph_col], _DEFAULT_COLOR),
                            edgecolor="black", lw=0.5, label=row[ph_col])
        if unconditional_value is not None:
            axes[1].axhline(unconditional_value, color="black", ls="--", lw=1.5,
                            label=f"Unconditional ({unconditional_value:.2f})")
        if weighted_value is not None:
            axes[1].axhline(weighted_value, color="red", ls="-", lw=2,
                            label=f"ENSO-weighted ({weighted_value:.2f})")
        handles, labels = axes[1].get_legend_handles_labels()
        seen = {}
        for h, l in zip(handles, labels):
            seen.setdefault(l, h)
        axes[1].legend(seen.values(), seen.keys(), fontsize=9)
        axes[1].set_xlabel("Year", fontsize=12)
        axes[1].set_ylabel(metric_label, fontsize=12)
        axes[1].set_title("By year, coloured by ENSO phase", fontsize=13, fontweight="bold")
        axes[1].xaxis.set_major_locator(MaxNLocator(integer=True))
        axes[1].grid(alpha=0.35)

    fig.suptitle(title, fontsize=14, fontweight="bold")
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig, axes

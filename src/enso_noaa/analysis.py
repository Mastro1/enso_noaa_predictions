"""ENSO phase classification and phase-conditional metric weighting.

Generic helpers shared by deal notebooks. The workflow is:

1. :func:`classify_enso_phases` — average RONI over the crop-season seasons and
   bin each historical year into La Nina / Neutral / El Nino.
2. :func:`forecast_phase_probs` — collapse the IRI probability table over the
   crop seasons into one probability per phase for the upcoming season.
3. :func:`phase_conditional_metric` — compute a per-phase summary of any yearly
   metric (loss ratio, burning cost, payout, ...), optionally exposure-weighted.
4. :func:`enso_weighted_value` — blend the phase-conditional metric using the
   forecast (or judgemental) phase probabilities, falling back to the
   unconditional value for phases with no history.

The metric is intentionally generic: pass ``value_col="lr"`` with
``weight_col="premium"`` for a premium-weighted loss ratio, or
``value_col="stoploss_payout_pct_gnpi"`` for a simple-mean payout.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

PHASES = ["El Nino", "Neutral", "La Nina"]

#: Display colours per phase (warm / neutral / cool).
PHASE_COLORS = {"El Nino": "#e8844a", "Neutral": "#7abd7e", "La Nina": "#4a90d9"}

#: Center calendar month (1=Jan .. 12=Dec) of each 3-month season *within its
#: RONI table row*. In the NOAA/CPC table, row Y column ``DJF`` is centered on
#: Jan Y (mean of Dec Y-1, Jan Y, Feb Y); reading a row DJF->NDJ gives seasons
#: centered Jan..Dec of that same calendar year Y.
SEASON_CENTER_MONTH = {
    "DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12,
}


def _season_year_offsets(crop_seasons: list[str]) -> dict[str, int]:
    """Row-offset per season so a *cross-year* crop window is assembled correctly.

    A crop window that straddles the Dec->Jan boundary (e.g. the austral summer
    ``["NDJ", "DJF", "JFM"]``) draws its late-calendar seasons (``NDJ``/``OND``,
    centered Nov/Dec) from the *previous* RONI row relative to its early-calendar
    seasons (``DJF``/``JFM``, centered Jan/Feb). The window is labelled by the
    year of its January, so the late seasons get offset ``-1`` (taken from row
    ``Y-1``) and the early ones ``0``.

    Non-wrapping windows (e.g. Ethiopian Meher ``["JAS","ASO","SON"]``) return
    all-zero offsets, leaving behaviour unchanged.
    """
    months = {s: SEASON_CENTER_MONTH[s] for s in crop_seasons}
    vals = sorted(months.values())
    if max(vals) - min(vals) <= 6:
        return {s: 0 for s in crop_seasons}  # contiguous within one calendar year

    # Wrap: split the sorted center months at their largest gap; the upper
    # cluster (late-calendar months, e.g. {11, 12}) belongs to the prior row.
    gaps = [(vals[i + 1] - vals[i], i) for i in range(len(vals) - 1)]
    _, split_idx = max(gaps)
    high_cluster = set(vals[split_idx + 1:])
    return {s: (-1 if m in high_cluster else 0) for s, m in months.items()}


def classify_enso_phases(
    roni_df: pd.DataFrame,
    crop_seasons: list[str],
    *,
    warm_threshold: float = 0.5,
    cool_threshold: float = -0.5,
    year_col: str | None = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Classify each crop year into an ENSO phase from its crop-window RONI mean.

    Cross-year windows are handled correctly: seasons centered late in the
    calendar (e.g. ``NDJ``) are pulled from the previous RONI row so the whole
    austral summer is assembled into a single label year (the year of its
    January). See :func:`_season_year_offsets`.

    Parameters
    ----------
    roni_df :
        Output of :func:`fetch_roni` (``year`` / ``Year`` + season columns).
    crop_seasons :
        3-month season codes spanning the crop window (e.g. austral summer
        ``["NDJ", "DJF", "JFM"]``; Ethiopian Meher ``["JAS", "ASO", "SON"]``).
    warm_threshold, cool_threshold :
        RONI cut-offs (degC) for El Nino / La Nina; Neutral lies in between.
    year_col :
        Name of the year column. If None, auto-detected from ``roni_df``.

    Returns
    -------
    pd.DataFrame
        Columns ``[year_col, 'roni_season', 'enso_phase']``. ``year_col`` is the
        crop-window label year (for a wrapping window, the year of its January).
        Only years with *all* crop seasons available are returned.
    """
    if "warm_thresh" in kwargs:
        warm_threshold = kwargs["warm_thresh"]
    if "cool_thresh" in kwargs:
        cool_threshold = kwargs["cool_thresh"]

    if year_col is None:
        if "year" in roni_df.columns:
            actual_year_col = "year"
        elif "Year" in roni_df.columns:
            actual_year_col = "Year"
        else:
            actual_year_col = "year"
    else:
        actual_year_col = year_col

    missing = [s for s in crop_seasons if s not in roni_df.columns]
    if missing:
        raise ValueError(f"crop_seasons {missing} not found in roni_df columns.")
    unknown = [s for s in crop_seasons if s not in SEASON_CENTER_MONTH]
    if unknown:
        raise ValueError(f"Unknown season code(s): {unknown}.")

    offsets = _season_year_offsets(crop_seasons)
    base = roni_df.set_index(actual_year_col)

    # Re-label each season column to the crop-window label year, then align.
    cols = []
    for s in crop_seasons:
        c = base[s].copy()
        c.index = c.index - offsets[s]   # row year y -> label year y - offset
        cols.append(c.rename(s))
    season_mat = pd.concat(cols, axis=1)
    season_mat = season_mat.dropna(how="any")  # require the full window

    roni_season = season_mat.mean(axis=1)
    phase = pd.cut(
        roni_season,
        bins=[-np.inf, cool_threshold, warm_threshold, np.inf],
        labels=["La Nina", "Neutral", "El Nino"],
    ).astype(str)
    res = {
        "year": roni_season.index.astype(int),
        "roni_season": roni_season.values,
        "enso_phase": phase.values,
        "phase": phase.values,
    }
    if actual_year_col != "year":
        res[actual_year_col] = roni_season.index.astype(int)
    return pd.DataFrame(res).sort_values("year").reset_index(drop=True)


def plume_to_phase_probs(
    plume_df: pd.DataFrame,
    *,
    warm_threshold: float = 0.5,
    cool_threshold: float = -0.5,
    models_only: bool = True,
) -> pd.DataFrame:
    """Derive a season x phase probability table from the IRI Nino 3.4 plume.

    The IRI page no longer serves the static probability table, so we rebuild
    equivalent probabilities from the model plume returned by
    :func:`pricing.enso.get_enso_predictions` (``model="all"``): for each
    forecast season, the probability of a phase is the fraction of models whose
    Nino 3.4 SST anomaly falls in that phase's bin.

    Parameters
    ----------
    plume_df :
        Output of ``get_enso_predictions(model="all")`` — columns ``Model``,
        ``Type``, then one column per forecast season.
    warm_threshold, cool_threshold :
        Nino 3.4 anomaly cut-offs (degC) for El Nino / La Nina.
    models_only :
        If True, drop the multi-model ``Average`` rows so each model counts once.

    Returns
    -------
    pd.DataFrame
        Columns ``['season', 'p_lanina', 'p_neutral', 'p_elnino']`` (percentages),
        i.e. the same schema as :func:`fetch_iri_forecast`, usable directly by
        :func:`forecast_phase_probs`.
    """
    df = plume_df.copy()
    if models_only and "Type" in df.columns:
        df = df[df["Type"] != "Average"]

    season_cols = [c for c in df.columns if c not in ("Model", "Type")]
    rows = []
    for season in season_cols:
        vals = pd.to_numeric(df[season], errors="coerce").dropna()
        n = len(vals)
        if n == 0:
            continue
        p_el = float((vals > warm_threshold).sum()) / n * 100.0
        p_la = float((vals < cool_threshold).sum()) / n * 100.0
        rows.append({
            "season": season,
            "p_lanina": round(p_la, 1),
            "p_neutral": round(100.0 - p_el - p_la, 1),
            "p_elnino": round(p_el, 1),
        })
    if not rows:
        raise ValueError("No usable season columns found in the plume DataFrame.")
    return pd.DataFrame(rows)


def forecast_phase_probs(
    prob_source: Any,
    crop_seasons: list[str],
) -> dict[str, float]:
    """Average ENSO phase probabilities over the crop seasons (as fractions).

    Parameters
    ----------
    prob_source : pd.DataFrame or ENSOForecastResult
        DataFrame or forecast result containing ``season``/``Season`` and
        ``p_lanina``, ``p_neutral``, ``p_elnino`` columns.
    crop_seasons : list[str]
        List of 3-letter seasons spanning the crop window (e.g. ``['DJF', 'JFM']``).

    Returns
    -------
    dict[str, float]
        Dict keyed by ``'El Nino' / 'Neutral' / 'La Nina'`` summing to ~1.0.
    """
    if hasattr(prob_source, "to_dataframe"):
        df = prob_source.to_dataframe()
    elif isinstance(prob_source, pd.DataFrame):
        df = prob_source.copy()
    else:
        raise TypeError(f"Expected pd.DataFrame or ENSOForecastResult, got {type(prob_source)}")

    season_col = "season" if "season" in df.columns else "Season"
    if season_col not in df.columns:
        raise ValueError(f"No season column found in forecast DataFrame (columns: {list(df.columns)})")

    sub = df[df[season_col].isin(crop_seasons)]
    if sub.empty:
        raise ValueError(
            f"None of the crop seasons {crop_seasons} are in the forecast "
            f"(available: {sorted(df[season_col].unique())})."
        )
    return {
        "El Nino": float(sub["p_elnino"].mean()) / 100.0,
        "Neutral": float(sub["p_neutral"].mean()) / 100.0,
        "La Nina": float(sub["p_lanina"].mean()) / 100.0,
    }


def phase_conditional_metric(
    yearly_df: pd.DataFrame,
    phase_df: pd.DataFrame,
    *,
    value_col: str,
    weight_col: str | None = None,
    year_col: str = "year",
    year_offset: int = 0,
) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Compute a phase-conditional summary of a yearly metric.

    Parameters
    ----------
    yearly_df :
        Per-year metrics (must contain ``year_col`` and ``value_col``; also
        ``weight_col`` if weighting).
    phase_df :
        Output of :func:`classify_enso_phases`.
    value_col :
        Metric to summarise (e.g. ``"lr"``, ``"stoploss_payout_pct_gnpi"``).
    weight_col :
        If given, the per-phase value is the weighted mean
        ``sum(value*weight) / sum(weight)`` (e.g. premium-weighted LR);
        otherwise a simple mean.
    year_col :
        Year column name in both frames.
    year_offset :
        Added to ``phase_df[year_col]`` before merging, to align a season-year
        convention with the RONI calendar year (e.g. ``+1`` if the treaty year
        labels the planting year while RONI uses the harvest year).

    Returns
    -------
    merged : pd.DataFrame
        ``yearly_df`` joined with ``enso_phase`` and ``roni_season``.
    summary : pd.DataFrame
        Per-phase ``['enso_phase', 'value', 'n_years']``.
    unconditional : float
        The same metric computed over all matched years.
    """
    ph = phase_df.copy()
    ydf = yearly_df.copy()

    ph_year = year_col if year_col in ph.columns else ("year" if "year" in ph.columns else ("Year" if "Year" in ph.columns else ph.columns[0]))
    ydf_year = year_col if year_col in ydf.columns else ("year" if "year" in ydf.columns else ("Year" if "Year" in ydf.columns else ydf.columns[0]))

    ph = ph.rename(columns={ph_year: "year"})
    ydf = ydf.rename(columns={ydf_year: "year"})

    ph["year"] = ph["year"] + year_offset
    merged = ydf.merge(
        ph[["year", "roni_season", "enso_phase"]], on="year", how="inner"
    )
    if merged.empty:
        raise ValueError(
            "No overlap between yearly_df years and ENSO-classified years "
            "(check year_offset / year conventions)."
        )

    def _agg(g: pd.DataFrame) -> float:
        if weight_col is not None:
            w = g[weight_col].sum()
            return float((g[value_col] * g[weight_col]).sum() / w) if w else np.nan
        return float(g[value_col].mean())

    summary = (
        merged.groupby("enso_phase")
        .apply(lambda g: pd.Series({"value": _agg(g), "n_years": len(g)}),
               include_groups=False)
        .reset_index()
    )
    summary["weighted_mean"] = summary["value"]
    summary["phase"] = summary["enso_phase"]

    if weight_col is not None:
        w_tot = merged[weight_col].sum()
        unconditional = float((merged[value_col] * merged[weight_col]).sum() / w_tot)
    else:
        unconditional = float(merged[value_col].mean())

    if year_col != "year":
        merged = merged.rename(columns={"year": year_col})

    return merged, summary, unconditional


def enso_weighted_value(
    phase_summary: pd.DataFrame,
    probs: dict[str, float],
    *,
    fallback: float | None = None,
) -> float:
    """Blend phase-conditional values by phase probabilities.

    Phases absent from ``phase_summary`` (no historical years) use ``fallback``
    (typically the unconditional metric). Probabilities are renormalised to sum
    to 1 in case the forecast seasons did not cover every phase.
    """
    values = {row["enso_phase"]: row["value"] for _, row in phase_summary.iterrows()}
    total_p = sum(probs.values())
    if total_p <= 0:
        raise ValueError("Phase probabilities must sum to a positive number.")
    if fallback is None:
        fallback = float(phase_summary["value"].mean()) if "value" in phase_summary.columns and not phase_summary["value"].empty else 0.0
    return float(sum(
        (p / total_p) * values.get(phase, fallback) for phase, p in probs.items()
    ))

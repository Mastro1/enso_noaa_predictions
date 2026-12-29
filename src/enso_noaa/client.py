"""Unified ENSO Client and functional facades."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .base import BaseENSOProvider, ENSOForecastResult
from .iri import IRIENSOProvider
from .noaa import NOAAENSOProvider


class ENSOClient:
    """Unified client for ENSO climate data and forecasts."""

    def __init__(self, source: str = "noaa") -> None:
        src = source.lower().strip()
        if src == "noaa":
            self.provider: BaseENSOProvider = NOAAENSOProvider()
        elif src == "iri":
            self.provider = IRIENSOProvider()
        else:
            raise ValueError(f"Unknown ENSO source {source!r}. Valid options: 'noaa', 'iri'.")
        self.source = src

    def get_forecast(
        self,
        product: str = "outlook",
        **kwargs: Any,
    ) -> ENSOForecastResult:
        """Fetch forecast from the configured provider."""
        return self.provider.fetch_forecast(product=product, **kwargs)

    def list_archive(self, product: str = "probabilities") -> list[tuple[int, int]]:
        """List the ``(year, month)`` NOAA CPC issuances available for ``get_forecast``."""
        noaa = self.provider if isinstance(self.provider, NOAAENSOProvider) else NOAAENSOProvider()
        return noaa.list_archive(product)

    def get_historical_roni(self) -> pd.DataFrame:
        """Fetch historical RONI observations from NOAA CPC."""
        noaa = self.provider if isinstance(self.provider, NOAAENSOProvider) else NOAAENSOProvider()
        return noaa.fetch_historical_roni()


# ---------------------------------------------------------------------------
# Functional Facades (Guarantees 100% Backward Compatibility)
# ---------------------------------------------------------------------------


def get_enso_predictions(
    source: str = "noaa",
    product: str = "outlook",
    model: str = "50%",
    percentile: str | None = None,
    year: int | None = None,
    month: int | None = None,
) -> tuple[pd.DataFrame, str, int]:
    """Fetch ENSO predictions / outlook from NOAA (default) or IRI.

    Parameters
    ----------
    source : str, default ``"noaa"``
        Data provider: ``"noaa"`` or ``"iri"``.
    product : str, default ``"outlook"``
        Forecast product: ``"outlook"``, ``"probabilities"``, or ``"strengths"``.
    model : str, default ``"50%"``
        Model / percentile name (e.g. ``"50%"``, ``"total_avg"``, ``"all"``, ``"raw"``).
    percentile : str, optional
        Specific percentile for NOAA Outlook (e.g. ``"95%"``, ``"5%"``). Overrides ``model``.
    year : int, optional
        Forecast / initialisation year.
    month : int, optional
        Forecast / initialisation month (1..12).

    Returns
    -------
    df : pd.DataFrame
        Forecast DataFrame.
    init_month : str
        3-letter issuance month (e.g. ``"Aug"``).
    init_year : int
        Issuance year.
    """
    client = ENSOClient(source=source)
    target_pct = percentile if percentile is not None else model

    if source.lower() == "noaa":
        result = client.get_forecast(product=product, year=year, month=month)
        if product.lower() in ("outlook", "roni_outlook"):
            if target_pct.lower() == "raw":
                return result.to_dataframe(), result.init_month, result.init_year
            if target_pct.lower() == "all":
                # Convert each percentile into a row
                df_raw = result.to_dataframe()
                season_col = "Season" if "Season" in df_raw.columns else "season"
                seasons = df_raw[season_col].tolist()
                pct_cols = [c for c in df_raw.columns if c != season_col]
                rows = []
                for p_col in pct_cols:
                    r: dict[str, Any] = {"Model": p_col, "Type": "Percentile"}
                    for s, val in zip(seasons, df_raw[p_col]):
                        r[s] = val
                    rows.append(r)
                return pd.DataFrame(rows), result.init_month, result.init_year
            # Return single-row DataFrame aligned with downstream loss models
            return result.get_percentile(target_pct), result.init_month, result.init_year
        return result.to_dataframe(), result.init_month, result.init_year

    # IRI source
    iri_res = client.get_forecast(product=product, model=model, year=year, month=month)
    return iri_res.to_dataframe(), iri_res.init_month, iri_res.init_year


def fetch_roni() -> pd.DataFrame:
    """Fetch historical RONI observations from NOAA CPC."""
    return NOAAENSOProvider().fetch_historical_roni()


def fetch_noaa_outlook(
    year: int | None = None, month: int | None = None
) -> tuple[pd.DataFrame, str, int]:
    """Fetch NOAA CPC Official ENSO Outlook table."""
    res = NOAAENSOProvider().fetch_outlook(year=year, month=month)
    return res.to_dataframe(), res.init_month, res.init_year


def fetch_noaa_probabilities(
    year: int | None = None, month: int | None = None
) -> tuple[pd.DataFrame, str, int]:
    """Fetch NOAA CPC Official ENSO Probabilities table."""
    res = NOAAENSOProvider().fetch_probabilities(year=year, month=month)
    return res.to_dataframe(), res.init_month, res.init_year


def fetch_noaa_strengths(
    year: int | None = None, month: int | None = None
) -> tuple[pd.DataFrame, str, int]:
    """Fetch NOAA CPC ENSO Strength Probabilities table."""
    res = NOAAENSOProvider().fetch_strengths(year=year, month=month)
    return res.to_dataframe(), res.init_month, res.init_year


def fetch_noaa_forecast(
    product: str = "outlook",
    year: int | None = None,
    month: int | None = None,
) -> tuple[pd.DataFrame, str, int]:
    """Fetch any NOAA forecast product."""
    res = NOAAENSOProvider().fetch_forecast(product=product, year=year, month=month)
    return res.to_dataframe(), res.init_month, res.init_year


def fetch_iri_forecast() -> tuple[pd.DataFrame, str]:
    """Fetch legacy IRI probability forecast table."""
    res = IRIENSOProvider().fetch_probability_table()
    return res.to_dataframe(), res.label


def save_enso_predictions(
    df: pd.DataFrame, path: str | Path | None = None
) -> Path:
    """Save ENSO predictions DataFrame to a CSV file."""
    if path is None:
        data_dir = Path(__file__).parent / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        path = data_dir / "enso_predictions.csv"
    resolved = Path(path).resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(resolved, index=False)
    return resolved

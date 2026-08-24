"""Base classes and domain objects for ENSO forecast providers."""

from __future__ import annotations

import abc
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd
import requests

if TYPE_CHECKING:
    import matplotlib.axes


def normalise_text(text: str) -> str:
    """Lower-case, strip diacritics and normalize punctuation for robust matching."""
    s = "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if unicodedata.category(c) != "Mn"
    )
    return (
        s.replace(" ", "")
        .replace("−", "-")
        .replace("—", "-")
        .replace("–", "-")
        .replace("°c", "")
        .replace("degc", "")
    )


@dataclass
class ENSOForecastResult:
    """Domain object containing forecast data, metadata, and convenience methods."""

    source: str
    product: str
    data: pd.DataFrame
    init_month: str
    init_year: int
    label: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dataframe(self) -> pd.DataFrame:
        """Return the underlying forecast DataFrame."""
        return self.data.copy()

    def get_percentile(self, percentile: str = "50%") -> pd.DataFrame:
        """Extract a specific percentile as a single-row DataFrame.

        Formatted with columns ``['Model', 'Type', '<Season1>', '<Season2>', ...]``
        for compatibility with downstream analysis models.

        Parameters
        ----------
        percentile : str, default ``"50%"``
            Percentile string (e.g. ``"5%"``, ``"50%"``, ``"95%"``, ``"mean"``).
        """
        df = self.data
        pct_clean = percentile.strip().lower()

        # If data is in Outlook format [Season, 5%, 15%, ..., 95%]
        if "Season" in df.columns or "season" in df.columns:
            season_col = "Season" if "Season" in df.columns else "season"
            # Match target column
            target_col = None
            if pct_clean in ("50%", "50", "median", "mean", "total_avg"):
                for col in ["50%", "50", "Mean", "mean"]:
                    if col in df.columns:
                        target_col = col
                        break
            else:
                for col in df.columns:
                    if col.replace("%", "").strip() == pct_clean.replace("%", "").strip():
                        target_col = col
                        break

            if target_col is None:
                avail = [c for c in df.columns if c != season_col]
                raise ValueError(
                    f"Percentile {percentile!r} not found in Outlook table. Available: {avail}"
                )

            seasons_list = df[season_col].tolist()
            values = pd.to_numeric(df[target_col], errors="coerce").tolist()
            row_dict: dict[str, Any] = {
                "Model": f"NOAA RONI {target_col}",
                "Type": "Percentile",
            }
            for s, v in zip(seasons_list, values):
                row_dict[s] = v
            return pd.DataFrame([row_dict])

        # If data is in standard Model / Type / Season row format (e.g. IRI plume)
        if "Model" in df.columns:
            if pct_clean in ("50%", "total_avg", "mean"):
                row = df[df["Model"].isin(["TOTAL AVG", "NOAA RONI 50%", "50%"])]
                if not row.empty:
                    return row.reset_index(drop=True)
            matched = df[df["Model"].astype(str).str.lower() == pct_clean]
            if not matched.empty:
                return matched.reset_index(drop=True)
            return df.iloc[[0]].reset_index(drop=True)

        raise ValueError(f"Cannot extract percentile from DataFrame with schema: {list(df.columns)}")

    def get_phase_probabilities(
        self, seasons: list[str] | None = None, **kwargs: Any
    ) -> dict[str, float] | pd.DataFrame:
        """Extract phase probabilities (La Nina / Neutral / El Nino).

        If ``seasons`` is provided, averages probabilities across those
        seasons and returns a dict summing to ~1.0. Otherwise returns the full
        per-season probability DataFrame.
        """
        from .analysis import forecast_phase_probs, plume_to_phase_probs

        target_seasons = seasons if seasons is not None else kwargs.get("crop_seasons")

        df = self.data.copy()
        norm_map = {normalise_text(c): c for c in df.columns}
        if "p_elnino" in df.columns:
            prob_df = df
        elif any("elnino" in k for k in norm_map) and any("lanina" in k for k in norm_map):
            el_col = next(orig for k, orig in norm_map.items() if "elnino" in k)
            neu_col = next(orig for k, orig in norm_map.items() if "neutral" in k)
            la_col = next(orig for k, orig in norm_map.items() if "lanina" in k)
            s_col = "Season" if "Season" in df.columns else ("season" if "season" in df.columns else df.columns[0])
            prob_df = pd.DataFrame({
                "season": df[s_col],
                "p_lanina": pd.to_numeric(df[la_col], errors="coerce"),
                "p_neutral": pd.to_numeric(df[neu_col], errors="coerce"),
                "p_elnino": pd.to_numeric(df[el_col], errors="coerce"),
            })
        elif self.product == "outlook" and "50%" in df.columns:
            raise ValueError("Direct phase probabilities are in product='probabilities'.")
        elif "Model" in df.columns:
            prob_df = plume_to_phase_probs(df)
        else:
            raise ValueError(f"Cannot extract phase probabilities from product {self.product!r}")

        if target_seasons is not None:
            return forecast_phase_probs(prob_df, target_seasons)
        return prob_df

    def plot(self, ax: matplotlib.axes.Axes | None = None, **kwargs) -> matplotlib.axes.Axes:
        """Plot the forecast chart using the appropriate visualizer."""
        from .plot import plot_enso_forecast

        return plot_enso_forecast(
            df=self.data,
            init_month=self.init_month,
            init_year=self.init_year,
            product=self.product,
            source=self.source,
            ax=ax,
            **kwargs,
        )

    def save(self, path: str | Path | None = None) -> Path:
        """Save the forecast DataFrame to a CSV file."""
        if path is None:
            data_dir = Path(__file__).parent / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            path = data_dir / f"enso_{self.source.lower()}_{self.product.lower()}.csv"
        resolved = Path(path).resolve()
        resolved.parent.mkdir(parents=True, exist_ok=True)
        self.data.to_csv(resolved, index=False)
        return resolved


class BaseENSOProvider(abc.ABC):
    """Abstract Base Class for ENSO forecast and climate data providers."""

    def __init__(self, timeout: int = 30, user_agent: str = "Mozilla/5.0") -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Provider name identifier (e.g. 'NOAA', 'IRI')."""
        ...

    @abc.abstractmethod
    def fetch_forecast(
        self, product: str = "outlook", **kwargs
    ) -> ENSOForecastResult:
        """Fetch forecast data and return an ENSOForecastResult."""
        ...

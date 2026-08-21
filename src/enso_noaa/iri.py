"""IRI / Columbia University ENSO forecast provider (legacy / fallback)."""

from __future__ import annotations

import datetime
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

from .base import BaseENSOProvider, ENSOForecastResult, normalise_text

_MONTHS_3 = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_SEASONS: dict[str, list[str]] = {
    "Jan": ["OND-OBS", "Dec-OBS", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON"],
    "Feb": ["NDJ-OBS", "Jan-OBS", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND"],
    "Mar": ["DJF-OBS", "Feb-OBS", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"],
    "Apr": ["JFM-OBS", "Mar-OBS", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF"],
    "May": ["FMA-OBS", "Apr-OBS", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM"],
    "Jun": ["MAM-OBS", "May-OBS", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM", "FMA"],
    "Jul": ["AMJ-OBS", "Jun-OBS", "JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM"],
    "Aug": ["MJJ-OBS", "Jul-OBS", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ"],
    "Sep": ["JJA-OBS", "Aug-OBS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ"],
    "Oct": ["JAS-OBS", "Sep-OBS", "SON", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA"],
    "Nov": ["ASO-OBS", "Oct-OBS", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS"],
    "Dec": ["SON-OBS", "Nov-OBS", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO"],
}

_MODEL_ALIASES: dict[str, str] = {
    "total_avg": "TOTAL AVG",
    "dynamical_avg": "DYNAMICAL AVG",
    "statistical_avg": "STATISTICAL AVG",
}

_AVG_NAME_MAP: dict[str, str] = {
    "combined avg": "TOTAL AVG",
    "total avg": "TOTAL AVG",
    "dyn average": "DYNAMICAL AVG",
    "dynamical avg": "DYNAMICAL AVG",
    "stat average": "STATISTICAL AVG",
    "statistical avg": "STATISTICAL AVG",
}

_TITLE_RE = re.compile(
    r"from\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{4})",
    re.IGNORECASE,
)

_DATA_DIR = Path(__file__).parent / "data"
_CACHE_PATH = _DATA_DIR / "enso_predictions.csv"


class IRIENSOProvider(BaseENSOProvider):
    """Provider for IRI / Columbia ENSO plume predictions and legacy tables."""

    PLUME_URL = "https://ensoforecast.iri.columbia.edu/figure4_options/{year}/{month}"
    PROB_TABLE_URL = (
        "https://iri.columbia.edu/our-expertise/climate/forecasts/enso/"
        "current/?enso_tab=enso-sst_table"
    )

    @property
    def name(self) -> str:
        return "IRI"

    def _categories(self, data: dict) -> list[str]:
        xaxis = data.get("xAxis")
        if isinstance(xaxis, list):
            xaxis = xaxis[0] if xaxis else {}
        return list((xaxis or {}).get("categories") or [])

    def _is_chart_chrome(self, name: str) -> bool:
        n = name.strip()
        if not n or n.endswith(":"):
            return True
        upper = n.upper()
        return upper == "OBSERVED" or upper.startswith("OBS-")

    def _xy_points(self, raw) -> dict[int, float]:
        out: dict[int, float] = {}
        if not raw:
            return out
        for i, pt in enumerate(raw):
            if isinstance(pt, dict):
                x, y = pt.get("x", i), pt.get("y")
            elif isinstance(pt, (list, tuple)):
                if len(pt) >= 2:
                    x, y = pt[0], pt[1]
                elif len(pt) == 1:
                    x, y = i, pt[0]
                else:
                    continue
            else:
                x, y = i, pt
            if x is None or y is None:
                continue
            try:
                out[int(x)] = float(y)
            except (TypeError, ValueError):
                continue
        return out

    def _is_plume_payload(self, data: dict) -> bool:
        if not isinstance(data, dict):
            return False
        if data.get("models"):
            return True
        cats = self._categories(data)
        series = data.get("series") or []
        if not cats or not series:
            return False
        return any(
            s.get("data") and not self._is_chart_chrome(s.get("name") or "")
            for s in series
        )

    def _title_month_year(self, data: dict) -> tuple[str, int] | None:
        title = ((data.get("title") or {}).get("text") or "")
        match = _TITLE_RE.search(title)
        if not match:
            return None
        return match.group(1).title()[:3], int(match.group(2))

    def _init_from_categories(self, data: dict) -> str | None:
        cats = self._categories(data)
        if len(cats) < 3:
            return None
        for month_name, seasons in _SEASONS.items():
            if cats == seasons or cats[:3] == seasons[:3]:
                return month_name
        return None

    def _init_from_payload(
        self, data: dict, fallback_month: str, fallback_year: int
    ) -> tuple[str, int]:
        titled = self._title_month_year(data)
        titled_year = titled[1] if titled else fallback_year
        from_axis = self._init_from_categories(data)
        if from_axis:
            return from_axis, titled_year
        if titled:
            return titled
        return fallback_month, fallback_year

    def _build_from_highcharts(self, data: dict) -> pd.DataFrame:
        categories = self._categories(data)
        forecast_seasons = [c for c in categories if not str(c).upper().endswith("-OBS")]

        model_rows: list[dict] = []
        avg_rows: dict[str, dict] = {}
        current_type: str | None = None

        for entry in data.get("series") or []:
            name = (entry.get("name") or "").strip()
            key = name.lower()

            if key == "dyn models:":
                current_type = "Dynamical"
                continue
            if key == "stat models:":
                current_type = "Statistical"
                continue
            if self._is_chart_chrome(name):
                continue

            pts = self._xy_points(entry.get("data"))
            if not pts:
                continue

            canonical = _AVG_NAME_MAP.get(key)
            row: dict = {
                "Model": canonical or name,
                "Type": "Average" if canonical else (current_type or "Other"),
            }
            for i, season in enumerate(categories):
                if season not in forecast_seasons:
                    continue
                row[season] = pts.get(i)

            if canonical:
                avg_rows[canonical] = row
            else:
                model_rows.append(row)

        ordered_avgs = [
            avg_rows[label]
            for label in ("TOTAL AVG", "DYNAMICAL AVG", "STATISTICAL AVG")
            if label in avg_rows
        ]
        df = pd.DataFrame(model_rows + ordered_avgs)
        if df.empty:
            raise ValueError("No usable model series found in the IRI Highcharts payload.")

        season_cols = [c for c in df.columns if c not in ("Model", "Type")]
        keep = [c for c in season_cols if df[c].notna().any()]
        return df[["Model", "Type"] + keep]

    def _load_cached_predictions(
        self, model: str = "total_avg"
    ) -> tuple[pd.DataFrame, str, int]:
        """Load locally cached plume CSV when live IRI fetch fails."""
        if not _CACHE_PATH.exists():
            raise RuntimeError(
                f"Live IRI ENSO forecast fetching is discontinued and no longer supported because "
                f"Columbia Climate School IRI is no longer publicly sharing plume data. "
                f"No local cache was found at {_CACHE_PATH}. "
                f"Please use NOAA CPC (source='noaa') as the operational provider."
            )
        df = pd.read_csv(_CACHE_PATH)
        forecast_cols = [c for c in df.columns if c not in ("Model", "Type")]
        init_month = "Unknown"
        for month_name, seasons in _SEASONS.items():
            expected = seasons[2:11]
            if forecast_cols == expected or forecast_cols == expected[:len(forecast_cols)]:
                init_month = month_name
                break
        init_year = datetime.datetime.fromtimestamp(_CACHE_PATH.stat().st_mtime).year

        print(
            f"[WARNING] Live IRI fetch failed (requires authentication). "
            f"Using local ENSO cache: {_CACHE_PATH} (inferred init: {init_month} {init_year})"
        )

        if model == "all":
            return df, init_month, init_year

        model_name = _MODEL_ALIASES.get(model, model)
        filtered = df[df["Model"] == model_name]
        if filtered.empty:
            return df.iloc[[0]].reset_index(drop=True), init_month, init_year
        return filtered.reset_index(drop=True), init_month, init_year

    def fetch_plume(
        self,
        model: str = "total_avg",
        year: int | None = None,
        month: int | None = None,
    ) -> ENSOForecastResult:
        """Fetch Nino 3.4 SST anomaly model plume predictions from IRI."""
        now = datetime.datetime.now()
        target_year = year if year is not None else now.year
        target_month = month if month is not None else now.month - 1

        last_error = "no response"
        try:
            for _ in range(4):
                month_name = _MONTHS_3[target_month]
                url = self.PLUME_URL.format(year=target_year, month=target_month)
                resp = self.session.get(url, timeout=self.timeout)
                if resp.status_code == 200:
                    payload = resp.json()
                    if self._is_plume_payload(payload):
                        init_month, init_year = self._init_from_payload(
                            payload, month_name, target_year
                        )
                        df_all = self._build_from_highcharts(payload)
                        if model == "all":
                            df_res = df_all
                        else:
                            m_alias = _MODEL_ALIASES.get(model, model)
                            df_res = df_all[df_all["Model"] == m_alias].reset_index(drop=True)
                            if df_res.empty:
                                df_res = df_all.iloc[[0]].reset_index(drop=True)
                        return ENSOForecastResult(
                            source=self.name,
                            product="plume",
                            data=df_res,
                            init_month=init_month,
                            init_year=init_year,
                            label=f"IRI ENSO Nino 3.4 Forecast ({init_month} {init_year})",
                        )
                target_month -= 1
                if target_month < 0:
                    target_month = 11
                    target_year -= 1
            raise ValueError("IRI plume endpoint returned no valid data.")
        except Exception as exc:
            last_error = str(exc)

        # Cache fallback
        df_cached, c_month, c_year = self._load_cached_predictions(model)
        return ENSOForecastResult(
            source=self.name,
            product="plume",
            data=df_cached,
            init_month=c_month,
            init_year=c_year,
            label=f"IRI ENSO Nino 3.4 Forecast [Cached] ({c_month} {c_year})",
            metadata={"cached": True, "error": last_error},
        )

    def fetch_probability_table(self) -> ENSOForecastResult:
        """Fetch legacy IRI probability forecast table if accessible."""
        resp = self.session.get(self.PROB_TABLE_URL, timeout=self.timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        target_table = None
        for tbl in soup.find_all("table"):
            first_tr = tbl.find("tr")
            if first_tr is None:
                continue
            header_text = normalise_text(
                " ".join(c.get_text(strip=True) for c in first_tr.find_all(["td", "th"]))
            )
            if "season" in header_text:
                target_table = tbl
                break
        if target_table is None:
            raise ValueError("Could not locate the IRI probability table.")

        header_tr = target_table.find("tr")
        norm_headers = [normalise_text(c.get_text(strip=True))
                        for c in header_tr.find_all(["td", "th"])]
        col_season = next((j for j, h in enumerate(norm_headers) if "season" in h), None)
        col_neutral = next((j for j, h in enumerate(norm_headers) if "neutral" in h), None)
        col_lanina = next((j for j, h in enumerate(norm_headers) if "la" in h and "ni" in h), None)
        col_elnino = next((j for j, h in enumerate(norm_headers) if "el" in h and "ni" in h), None)

        rows = []
        for tr in target_table.find_all("tr")[1:]:
            cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
            if not cells or col_season is None or col_season >= len(cells):
                continue
            season = cells[col_season].strip().upper()
            rows.append({
                "season": season,
                "p_lanina": float(cells[col_lanina]) if col_lanina is not None else np.nan,
                "p_neutral": float(cells[col_neutral]) if col_neutral is not None else np.nan,
                "p_elnino": float(cells[col_elnino]) if col_elnino is not None else np.nan,
            })

        df = pd.DataFrame(rows)
        title_tag = soup.find("title")
        label = title_tag.get_text(strip=True) if title_tag else "IRI ENSO forecast"
        return ENSOForecastResult(
            source=self.name,
            product="probabilities",
            data=df,
            init_month="Current",
            init_year=datetime.datetime.now().year,
            label=label,
        )

    def fetch_forecast(
        self, product: str = "plume", **kwargs
    ) -> ENSOForecastResult:
        """Dispatcher for IRI forecast products."""
        prod = product.lower().strip()
        if prod in ("plume", "outlook", "predictions"):
            return self.fetch_plume(
                model=kwargs.get("model", "total_avg"),
                year=kwargs.get("year"),
                month=kwargs.get("month"),
            )
        elif prod in ("probabilities", "probs"):
            return self.fetch_probability_table()
        else:
            raise ValueError(f"Unknown IRI product {product!r}.")

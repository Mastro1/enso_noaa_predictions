"""NOAA Climate Prediction Center (CPC) RONI forecast provider."""

from __future__ import annotations

import re
import warnings
from typing import Any

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

from .base import BaseENSOProvider, ENSOForecastResult, normalise_text

SEASON_COLS = [
    "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ",
    "JJA", "JAS", "ASO", "SON", "OND", "NDJ"
]
VALID_SEASONS = set(SEASON_COLS)

MONTH_MAP = {
    1: "01", 2: "02", 3: "03", 4: "04", 5: "05", 6: "06",
    7: "07", 8: "08", 9: "09", 10: "10", 11: "11", 12: "12",
}
MONTH_ABBR = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]


class NOAAENSOProvider(BaseENSOProvider):
    """Provider for NOAA CPC Relative Oceanic Nino Index (RONI) forecasts."""

    OUTLOOK_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/outlook/"
    PROBABILITIES_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/probabilities/"
    STRENGTHS_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/"
    ARCHIVES_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/archives/"
    RONI_HISTORICAL_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/"

    @property
    def name(self) -> str:
        return "NOAA"

    def _parse_issuance(self, soup: BeautifulSoup) -> tuple[str, int]:
        """Extract issuance month (e.g. 'Aug') and year (e.g. 2026) from <h2>."""
        for h2 in soup.find_all("h2"):
            text = h2.get_text(strip=True)
            m = re.search(r"Issued\s+([A-Za-z]+)\s+(\d{4})", text, re.IGNORECASE)
            if m:
                return m.group(1).title()[:3], int(m.group(2))
        return "Aug", 2026

    def _extract_season(self, th) -> str:
        """Extract 3-letter season code from table header cell."""
        abbr = th.find("abbr")
        if abbr and abbr.contents:
            text = str(abbr.contents[0]).strip()
        elif abbr:
            text = abbr.get_text(strip=True)
        else:
            text = th.get_text(strip=True)
        return text.split()[0].strip().upper()

    def _parse_table(self, table) -> pd.DataFrame:
        """Parse generic NOAA CPC table into a DataFrame."""
        header_tr = table.find("tr", class_="cell-headings") or table.find("tr")
        headers = [th.get_text(strip=True) for th in header_tr.find_all(["th", "td"])]

        rows = []
        for tr in table.find_all("tr"):
            if tr == header_tr or "cell-headings" in tr.get("class", []):
                continue
            th = tr.find("th")
            tds = tr.find_all("td")
            if not th and not tds:
                continue
            if th:
                season = self._extract_season(th)
                td_vals = [float(re.sub(r"[^\d.-]", "", td.get_text(strip=True))) for td in tds]
                rows.append([season] + td_vals)
            else:
                row_vals = [td.get_text(strip=True) for td in tds]
                rows.append(row_vals)

        if len(headers) == len(rows[0]) if rows else 0:
            return pd.DataFrame(rows, columns=headers)
        return pd.DataFrame(rows)

    def fetch_outlook(
        self,
        year: int | None = None,
        month: int | None = None,
    ) -> ENSOForecastResult:
        """Fetch NOAA CPC Official ENSO Outlook table (percentile forecasts).

        Parameters
        ----------
        year : int, optional
            Archive year. If None, fetches current live outlook.
        month : int, optional
            Archive month (1..12). If None, fetches current live outlook.

        Returns
        -------
        ENSOForecastResult
            Contains DataFrame with columns ``['Season', '5%', '15%', '25%', '50%', '75%', '85%', '95%']``.
        """
        if year is not None and month is not None:
            return self.fetch_archive(product="outlook", year=year, month=month)

        resp = self.session.get(self.OUTLOOK_URL, timeout=self.timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        init_month, init_year = self._parse_issuance(soup)
        table = soup.find("table", id="outlook-table") or soup.find("table")
        if table is None:
            raise ValueError(f"Could not locate the Outlook table at {self.OUTLOOK_URL}")

        header_tr = table.find("tr", class_="cell-headings") or table.find("tr")
        headers = [th.get_text(strip=True) for th in header_tr.find_all(["th", "td"])]

        rows = []
        for tr in table.find_all("tr"):
            if tr == header_tr or "cell-headings" in tr.get("class", []):
                continue
            th = tr.find("th")
            if not th:
                continue
            season = self._extract_season(th)
            tds = [float(td.get_text(strip=True)) for td in tr.find_all("td")]
            rows.append([season] + tds)

        df = pd.DataFrame(rows, columns=headers)
        return ENSOForecastResult(
            source=self.name,
            product="outlook",
            data=df,
            init_month=init_month,
            init_year=init_year,
            label=f"NOAA CPC Official ENSO Outlook ({init_month} {init_year})",
        )

    def fetch_probabilities(
        self,
        year: int | None = None,
        month: int | None = None,
    ) -> ENSOForecastResult:
        """Fetch NOAA CPC Official ENSO Probabilities table.

        Parameters
        ----------
        year, month : int, optional
            Archive year and month. If None, fetches current live forecast.

        Returns
        -------
        ENSOForecastResult
            Contains DataFrame with columns ``['season', 'p_lanina', 'p_neutral', 'p_elnino']``.
        """
        if year is not None and month is not None:
            return self.fetch_archive(product="probabilities", year=year, month=month)

        resp = self.session.get(self.PROBABILITIES_URL, timeout=self.timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        init_month, init_year = self._parse_issuance(soup)
        table = soup.find("table", id="probabilities-table") or soup.find("table")
        if table is None:
            raise ValueError(f"Could not locate the Probabilities table at {self.PROBABILITIES_URL}")

        rows = []
        for tr in table.find_all("tr"):
            if "cell-headings" in tr.get("class", []):
                continue
            th = tr.find("th")
            if not th:
                continue
            season = self._extract_season(th)
            tds = [float(td.get_text(strip=True)) for td in tr.find_all("td")]
            if len(tds) >= 3:
                rows.append({
                    "season": season,
                    "p_lanina": tds[0],
                    "p_neutral": tds[1],
                    "p_elnino": tds[2],
                })

        df = pd.DataFrame(rows)
        return ENSOForecastResult(
            source=self.name,
            product="probabilities",
            data=df,
            init_month=init_month,
            init_year=init_year,
            label=f"Official NOAA CPC ENSO Probabilities ({init_month} {init_year})",
        )

    def fetch_strengths(
        self,
        year: int | None = None,
        month: int | None = None,
    ) -> ENSOForecastResult:
        """Fetch NOAA CPC ENSO Strength Probabilities table.

        Parameters
        ----------
        year, month : int, optional
            Archive year and month. If None, fetches current live forecast.

        Returns
        -------
        ENSOForecastResult
            Contains DataFrame with Season and the 9 strength categories.
        """
        if year is not None and month is not None:
            return self.fetch_archive(product="strengths", year=year, month=month)

        resp = self.session.get(self.STRENGTHS_URL, timeout=self.timeout)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")

        init_month, init_year = self._parse_issuance(soup)
        table = soup.find("table", id="probabilities-table") or soup.find("table")
        if table is None:
            raise ValueError(f"Could not locate the Strengths table at {self.STRENGTHS_URL}")

        strength_cols = [
            "Season",
            "Index <= -2.0°C",
            "-1.5°C >= Index > -2.0°C",
            "-1.0°C >= Index > -1.5°C",
            "-0.5°C >= Index > -1.0°C",
            "-0.5°C < Index < 0.5°C",
            "0.5°C <= Index < 1.0°C",
            "1.0°C <= Index < 1.5°C",
            "1.5°C <= Index < 2.0°C",
            "Index >= 2.0°C",
        ]

        rows = []
        for tr in table.find_all("tr"):
            if "cell-headings" in tr.get("class", []):
                continue
            th = tr.find("th")
            if not th:
                continue
            season = self._extract_season(th)
            tds = [float(td.get_text(strip=True)) for td in tr.find_all("td")]
            if len(tds) == 9:
                rows.append([season] + tds)

        df = pd.DataFrame(rows, columns=strength_cols)
        return ENSOForecastResult(
            source=self.name,
            product="strengths",
            data=df,
            init_month=init_month,
            init_year=init_year,
            label=f"NOAA CPC ENSO Strength Probabilities ({init_month} {init_year})",
        )

    def fetch_archive(
        self,
        product: str,
        year: int,
        month: int,
    ) -> ENSOForecastResult:
        """Fetch historical forecast from NOAA CPC RONI archives."""
        prod_clean = product.lower().strip()
        month_str = MONTH_MAP.get(month, f"{month:02d}")

        params = {
            "type": "probabilities" if prod_clean == "outlook" else prod_clean,
            "month": month_str,
            "year": str(year),
        }
        if prod_clean == "outlook":
            warnings.warn(
                f"NOAA RONI archive endpoint currently does not store past 'outlook' tables; "
                f"fetching '{params['type']}' for {month_str}/{year} instead.",
                UserWarning,
            )

        resp = self.session.get(self.ARCHIVES_URL, params=params, timeout=self.timeout)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")

        init_month, init_year = self._parse_issuance(soup)

        table = soup.find("table", id="probabilities-table") or soup.find("table")
        if table is None:
            raise ValueError(
                f"No archived table found for type={prod_clean}, month={month_str}, year={year}."
            )

        rows = []
        for tr in table.find_all("tr"):
            if "cell-headings" in tr.get("class", []):
                continue
            th = tr.find("th")
            if not th:
                continue
            season = self._extract_season(th)
            tds = [float(td.get_text(strip=True)) for td in tr.find_all("td")]
            rows.append([season] + tds)

        if prod_clean == "probabilities" or (rows and len(rows[0]) == 4):
            df = pd.DataFrame({
                "season": [r[0] for r in rows],
                "p_lanina": [r[1] for r in rows],
                "p_neutral": [r[2] for r in rows],
                "p_elnino": [r[3] for r in rows],
            })
        elif prod_clean == "strengths" or (rows and len(rows[0]) == 10):
            strength_cols = [
                "Season",
                "Index <= -2.0°C",
                "-1.5°C >= Index > -2.0°C",
                "-1.0°C >= Index > -1.5°C",
                "-0.5°C >= Index > -1.0°C",
                "-0.5°C < Index < 0.5°C",
                "0.5°C <= Index < 1.0°C",
                "1.0°C <= Index < 1.5°C",
                "1.5°C <= Index < 2.0°C",
                "Index >= 2.0°C",
            ]
            df = pd.DataFrame(rows, columns=strength_cols)
        else:
            df = pd.DataFrame(rows)

        return ENSOForecastResult(
            source=self.name,
            product=prod_clean,
            data=df,
            init_month=init_month,
            init_year=init_year,
            label=f"NOAA CPC Archived ENSO {prod_clean.title()} ({init_month} {init_year})",
            metadata={"archived": True, "query_month": month, "query_year": year},
        )

    def fetch_forecast(
        self, product: str = "outlook", **kwargs
    ) -> ENSOForecastResult:
        """Dispatcher for NOAA forecast products."""
        prod = product.lower().strip()
        year = kwargs.get("year")
        month = kwargs.get("month")

        if prod in ("outlook", "roni_outlook"):
            return self.fetch_outlook(year=year, month=month)
        elif prod in ("probabilities", "probs", "phase_probs"):
            return self.fetch_probabilities(year=year, month=month)
        elif prod in ("strengths", "strength_probs"):
            return self.fetch_strengths(year=year, month=month)
        else:
            raise ValueError(
                f"Unknown NOAA product {product!r}. Valid options: 'outlook', 'probabilities', 'strengths'."
            )

    def fetch_historical_roni(self) -> pd.DataFrame:
        """Fetch historical RONI observations table from NOAA/CPC.

        Returns
        -------
        pd.DataFrame
            Columns ``['year', 'DJF', 'JFM', ..., 'NDJ']`` sorted by year.
        """
        resp = self.session.get(self.RONI_HISTORICAL_URL, timeout=self.timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        rows = []
        for tr in soup.find_all("tr"):
            ths = tr.find_all("th", recursive=False)
            tds = tr.find_all("td", recursive=False)
            if len(ths) != 1:
                continue
            year_text = ths[0].get_text(strip=True)
            if not re.match(r"^\d{4}$", year_text):
                continue
            vals = []
            for td in tds[:12]:
                try:
                    vals.append(float(td.get_text(strip=True)))
                except ValueError:
                    vals.append(np.nan)
            vals += [np.nan] * (12 - len(vals))
            rows.append([int(year_text)] + vals)

        if not rows:
            raise ValueError(
                "No RONI data rows found. The NOAA/CPC page structure may have changed."
            )

        return (
            pd.DataFrame(rows, columns=["year"] + SEASON_COLS)
            .sort_values("year")
            .drop_duplicates(subset="year")
            .reset_index(drop=True)
        )

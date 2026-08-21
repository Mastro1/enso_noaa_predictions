"""Fetch ENSO observational and forecast data from public sources.

This module provides data fetchers and re-exports from the OOP client:
- :func:`fetch_roni` — historical Relative Oceanic Nino Index (RONI) from NOAA/CPC.
- :func:`fetch_noaa_outlook` — official NOAA CPC RONI Outlook percentiles table.
- :func:`fetch_noaa_probabilities` — official NOAA CPC ENSO probabilities table.
- :func:`fetch_noaa_strengths` — official NOAA CPC ENSO strength probabilities table.
- :func:`fetch_noaa_forecast` — unified NOAA forecast dispatcher.
- :func:`fetch_iri_forecast` — legacy IRI ENSO probability table.
"""

from __future__ import annotations

from .client import (
    fetch_iri_forecast,
    fetch_noaa_forecast,
    fetch_noaa_outlook,
    fetch_noaa_probabilities,
    fetch_noaa_strengths,
    fetch_roni,
)
from .noaa import (
    NOAAENSOProvider,
    SEASON_COLS,
    VALID_SEASONS,
)

RONI_URL = NOAAENSOProvider.RONI_HISTORICAL_URL
IRI_URL = "https://iri.columbia.edu/our-expertise/climate/forecasts/enso/current/?enso_tab=enso-sst_table"
NOAA_OUTLOOK_URL = NOAAENSOProvider.OUTLOOK_URL
NOAA_PROBABILITIES_URL = NOAAENSOProvider.PROBABILITIES_URL
NOAA_STRENGTHS_URL = NOAAENSOProvider.STRENGTHS_URL
NOAA_ARCHIVES_URL = NOAAENSOProvider.ARCHIVES_URL

__all__ = [
    "fetch_roni",
    "fetch_iri_forecast",
    "fetch_noaa_outlook",
    "fetch_noaa_probabilities",
    "fetch_noaa_strengths",
    "fetch_noaa_forecast",
    "RONI_URL",
    "IRI_URL",
    "NOAA_OUTLOOK_URL",
    "NOAA_PROBABILITIES_URL",
    "NOAA_STRENGTHS_URL",
    "NOAA_ARCHIVES_URL",
    "SEASON_COLS",
    "VALID_SEASONS",
]

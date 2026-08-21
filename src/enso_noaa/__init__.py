"""ENSO Data, Analysis, and Visualization Toolkit.

`enso_noaa` is a Python library for fetching, analyzing, and visualizing
El Niño–Southern Oscillation (ENSO) data and forecasts from NOAA Climate
Prediction Center (CPC) and the International Research Institute for Climate
and Society (IRI).

Key Features:
    * **NOAA CPC RONI Outlook**: 9-season Relative Oceanic Niño Index forecast fan chart & percentiles.
    * **NOAA CPC ENSO Probabilities**: El Niño / Neutral / La Niña probabilities per season.
    * **NOAA CPC ENSO Strengths**: 9-category detailed ENSO strength probabilities.
    * **NOAA Historical RONI**: Complete historical RONI monthly observations since 1950.
    * **IRI Multi-Model Plume**: Dynamical and statistical multi-model ENSO predictions.
    * **Phase Classification & Weighting**: Parametric pricing, burning cost, and loss ratio weighting by ENSO phase.
    * **Publication-Quality Visualizations**: Ready-to-use Matplotlib charts mirroring official climate agency layouts.

Basic Usage:
    >>> from enso_noaa import ENSOClient
    >>> client = ENSOClient(source="noaa")
    >>> result = client.get_forecast(product="outlook")
    >>> print(result.init_month, result.init_year)
    >>> df = result.to_dataframe()
    >>> ax = result.plot()
"""

from __future__ import annotations

__version__ = "0.1.0"

from .analysis import (
    PHASE_COLORS,
    PHASES,
    classify_enso_phases,
    enso_weighted_value,
    forecast_phase_probs,
    phase_conditional_metric,
    plume_to_phase_probs,
)
from .base import BaseENSOProvider, ENSOForecastResult, normalise_text
from .client import (
    ENSOClient,
    fetch_iri_forecast,
    fetch_noaa_forecast,
    fetch_noaa_outlook,
    fetch_noaa_probabilities,
    fetch_noaa_strengths,
    fetch_roni,
    get_enso_predictions,
    save_enso_predictions,
)
from .iri import IRIENSOProvider
from .noaa import (
    NOAAENSOProvider,
    SEASON_COLS,
    VALID_SEASONS,
)
from .plot import (
    plot_enso_forecast,
    plot_enso_phase_metric,
    plot_enso_predictions,
    plot_noaa_outlook,
    plot_noaa_probabilities,
    plot_noaa_strengths,
)
from .sources import (
    IRI_URL,
    NOAA_ARCHIVES_URL,
    NOAA_OUTLOOK_URL,
    NOAA_PROBABILITIES_URL,
    NOAA_STRENGTHS_URL,
    RONI_URL,
)

__all__ = [
    "__version__",
    # OOP Classes & Types
    "ENSOClient",
    "BaseENSOProvider",
    "NOAAENSOProvider",
    "IRIENSOProvider",
    "ENSOForecastResult",
    "normalise_text",
    # Functional Fetchers
    "get_enso_predictions",
    "save_enso_predictions",
    "fetch_roni",
    "fetch_iri_forecast",
    "fetch_noaa_outlook",
    "fetch_noaa_probabilities",
    "fetch_noaa_strengths",
    "fetch_noaa_forecast",
    # Plotting Functions
    "plot_enso_predictions",
    "plot_noaa_outlook",
    "plot_noaa_probabilities",
    "plot_noaa_strengths",
    "plot_enso_forecast",
    "plot_enso_phase_metric",
    # Analysis & Weighting
    "classify_enso_phases",
    "forecast_phase_probs",
    "phase_conditional_metric",
    "plume_to_phase_probs",
    "enso_weighted_value",
    "PHASES",
    "PHASE_COLORS",
    "SEASON_COLS",
    "VALID_SEASONS",
    # Endpoint Constants
    "RONI_URL",
    "IRI_URL",
    "NOAA_OUTLOOK_URL",
    "NOAA_PROBABILITIES_URL",
    "NOAA_STRENGTHS_URL",
    "NOAA_ARCHIVES_URL",
]

"""Shared fixtures and mock helpers for enso_noaa tests."""

from pathlib import Path
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"

@pytest.fixture
def noaa_outlook_html() -> str:
    with open(FIXTURES_DIR / "noaa_outlook.html", "r", encoding="utf-8") as f:
        return f.read()

@pytest.fixture
def noaa_probabilities_html() -> str:
    with open(FIXTURES_DIR / "noaa_probabilities.html", "r", encoding="utf-8") as f:
        return f.read()

@pytest.fixture
def noaa_strengths_html() -> str:
    with open(FIXTURES_DIR / "noaa_strengths.html", "r", encoding="utf-8") as f:
        return f.read()

@pytest.fixture
def iri_plume_csv_path() -> Path:
    return FIXTURES_DIR / "iri_plume.csv"

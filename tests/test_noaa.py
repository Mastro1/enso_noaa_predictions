"""Tests for NOAAENSOProvider parsing with offline fixtures."""

import unittest
from pathlib import Path
from bs4 import BeautifulSoup
from enso_noaa.noaa import NOAAENSOProvider
from enso_noaa.base import ENSOForecastResult, normalise_text

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestNOAAProvider(unittest.TestCase):
    """Test NOAA CPC HTML parsing and data extraction."""

    def setUp(self):
        self.provider = NOAAENSOProvider()
        with open(FIXTURES_DIR / "noaa_outlook.html", "r", encoding="utf-8") as f:
            self.outlook_html = f.read()
        with open(FIXTURES_DIR / "noaa_probabilities.html", "r", encoding="utf-8") as f:
            self.probs_html = f.read()
        with open(FIXTURES_DIR / "noaa_strengths.html", "r", encoding="utf-8") as f:
            self.strengths_html = f.read()

    def test_parse_issuance(self):
        soup = BeautifulSoup(self.outlook_html, "html.parser")
        month, year = self.provider._parse_issuance(soup)
        self.assertEqual(month, "Aug")
        self.assertEqual(year, 2026)

    def test_parse_outlook_table(self):
        soup = BeautifulSoup(self.outlook_html, "html.parser")
        table = soup.find("table")
        df = self.provider._parse_table(table)
        self.assertEqual(len(df), 9)
        self.assertIn("50%", df.columns)
        self.assertIn("Season", df.columns)
        self.assertEqual(df.iloc[0]["Season"], "ASO")
        self.assertEqual(float(df.iloc[0]["50%"]), -0.2)

    def test_parse_probabilities_table(self):
        soup = BeautifulSoup(self.probs_html, "html.parser")
        table = soup.find("table")
        df = self.provider._parse_table(table)
        self.assertEqual(len(df), 9)
        norm_cols = [normalise_text(c) for c in df.columns]
        self.assertIn("lanina", norm_cols)
        self.assertIn("neutral", norm_cols)
        self.assertIn("elnino", norm_cols)

    def test_parse_strengths_table(self):
        soup = BeautifulSoup(self.strengths_html, "html.parser")
        table = soup.find("table")
        df = self.provider._parse_table(table)
        self.assertEqual(len(df), 9)
        norm_cols = [normalise_text(c) for c in df.columns]
        self.assertIn("stronglanina", norm_cols)
        self.assertIn("neutral", norm_cols)

    def test_forecast_result_get_percentile(self):
        soup = BeautifulSoup(self.outlook_html, "html.parser")
        table = soup.find("table")
        df = self.provider._parse_table(table)
        res = ENSOForecastResult(
            source="NOAA",
            product="outlook",
            data=df,
            init_month="Aug",
            init_year=2026,
        )
        p50 = res.get_percentile("50%")
        self.assertEqual(len(p50), 1)
        self.assertIn("ASO", p50.columns)
        self.assertEqual(p50.iloc[0]["ASO"], -0.2)


if __name__ == "__main__":
    unittest.main()

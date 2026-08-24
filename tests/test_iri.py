"""Tests for IRIENSOProvider."""

import unittest
from pathlib import Path

import pandas as pd

from enso_noaa.base import ENSOForecastResult
from enso_noaa.iri import IRIENSOProvider

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestIRIProvider(unittest.TestCase):
    """Test IRI plume parsing and result extraction."""

    def setUp(self):
        self.provider = IRIENSOProvider()
        self.plume_csv = FIXTURES_DIR / "iri_plume.csv"

    def test_iri_csv_loading(self):
        df = pd.read_csv(self.plume_csv)
        self.assertIn("Model", df.columns)
        self.assertIn("Type", df.columns)
        self.assertIn("TOTAL AVG", df["Model"].values)

    def test_iri_forecast_result_percentiles(self):
        df = pd.read_csv(self.plume_csv)
        res = ENSOForecastResult(
            source="IRI",
            product="plume",
            data=df,
            init_month="Aug",
            init_year=2026,
        )
        avg = res.get_percentile("total_avg")
        self.assertEqual(len(avg), 1)
        self.assertIn("ASO", avg.columns)
        self.assertAlmostEqual(avg.iloc[0]["ASO"], -0.56)


if __name__ == "__main__":
    unittest.main()

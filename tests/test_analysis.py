"""Tests for ENSO phase classification, wrapping seasons, and parametric loss weighting."""

import unittest
import pandas as pd
import numpy as np
from enso_noaa.analysis import (
    classify_enso_phases,
    phase_conditional_metric,
    enso_weighted_value,
    _season_year_offsets,
)


class TestAnalysis(unittest.TestCase):
    """Test suite for analysis and pricing calculations."""

    def setUp(self):
        # Synthetic historical RONI DataFrame (1980-1984)
        seasons = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
        data = {
            "Year": [1980, 1981, 1982, 1983, 1984],
        }
        for s in seasons:
            data[s] = [0.1, -0.8, 1.6, -0.1, -1.2]
        self.hist_roni = pd.DataFrame(data)

    def test_season_year_offsets_contiguous(self):
        offsets = _season_year_offsets(["JAS", "ASO", "SON"])
        self.assertEqual(offsets, {"JAS": 0, "ASO": 0, "SON": 0})

    def test_season_year_offsets_wrapping(self):
        offsets = _season_year_offsets(["NDJ", "DJF", "JFM"])
        self.assertEqual(offsets["NDJ"], -1)
        self.assertEqual(offsets["DJF"], 0)
        self.assertEqual(offsets["JFM"], 0)

    def test_classify_enso_phases(self):
        phases_df = classify_enso_phases(
            self.hist_roni,
            crop_seasons=["JAS", "ASO", "SON"],
            cool_thresh=-0.5,
            warm_thresh=0.5,
        )
        self.assertEqual(len(phases_df), 5)
        self.assertIn("phase", phases_df.columns)
        # Year 1982 has 1.6 -> El Nino
        row_1982 = phases_df[phases_df["year"] == 1982].iloc[0]
        self.assertEqual(row_1982["phase"], "El Nino")
        # Year 1981 has -0.8 -> La Nina
        row_1981 = phases_df[phases_df["year"] == 1981].iloc[0]
        self.assertEqual(row_1981["phase"], "La Nina")
        # Year 1980 has 0.1 -> Neutral
        row_1980 = phases_df[phases_df["year"] == 1980].iloc[0]
        self.assertEqual(row_1980["phase"], "Neutral")

    def test_phase_conditional_metric_and_weighted_value(self):
        phases_df = classify_enso_phases(
            self.hist_roni,
            crop_seasons=["JAS", "ASO", "SON"],
        )
        crop_df = pd.DataFrame({
            "year": [1980, 1981, 1982, 1983, 1984],
            "loss_ratio": [0.4, 0.9, 0.2, 0.5, 0.8],
            "premium": [100.0] * 5,
        })
        merged, summary, unconditional = phase_conditional_metric(
            crop_df,
            phases_df,
            value_col="loss_ratio",
            weight_col="premium",
        )
        self.assertIn("phase", summary.columns)
        self.assertIn("weighted_mean", summary.columns)

        forecast_probs = {"El Nino": 0.5, "Neutral": 0.5, "La Nina": 0.0}
        blended_val = enso_weighted_value(summary, forecast_probs)
        self.assertIsInstance(blended_val, float)
        self.assertTrue(0.0 <= blended_val <= 1.0)


if __name__ == "__main__":
    unittest.main()

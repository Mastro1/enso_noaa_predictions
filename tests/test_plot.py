"""Tests for Matplotlib plotting functions in headless mode."""

import tempfile
import unittest
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")  # Non-interactive headless backend for CI/tests

from enso_noaa.plot import (
    plot_enso_phase_metric,
    plot_noaa_outlook,
    plot_noaa_probabilities,
    plot_noaa_strengths,
)


class TestPlotting(unittest.TestCase):
    """Test suite for Matplotlib plotting routines."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.temp_dir.name)

    def tearDown(self):
        plt.close("all")
        self.temp_dir.cleanup()

    def test_plot_noaa_outlook(self):
        df = pd.DataFrame({
            "Season": ["ASO", "SON", "OND"],
            "5%": [-1.2, -1.4, -1.5],
            "15%": [-0.9, -1.0, -1.1],
            "25%": [-0.6, -0.7, -0.8],
            "50%": [-0.2, -0.3, -0.4],
            "75%": [0.3, 0.2, 0.1],
            "85%": [0.7, 0.6, 0.5],
            "95%": [1.1, 1.0, 0.9],
        })
        save_file = self.tmp_path / "outlook.png"
        ax = plot_noaa_outlook(df, init_month="Aug", init_year=2026, save_path=save_file)
        self.assertIsNotNone(ax)
        self.assertTrue(save_file.exists())
        self.assertGreater(save_file.stat().st_size, 0)

    def test_plot_noaa_probabilities(self):
        df = pd.DataFrame({
            "Season": ["ASO", "SON", "OND"],
            "La Nina": [65, 70, 72],
            "Neutral": [30, 25, 23],
            "El Nino": [5, 5, 5],
        })
        save_file = self.tmp_path / "probs.png"
        ax = plot_noaa_probabilities(df, init_month="Aug", init_year=2026, save_path=save_file)
        self.assertIsNotNone(ax)
        self.assertTrue(save_file.exists())

    def test_plot_noaa_strengths(self):
        df = pd.DataFrame({
            "Season": ["ASO", "SON"],
            "Strong La Nina": [5, 8],
            "Moderate La Nina": [25, 30],
            "Weak La Nina": [35, 32],
            "Neutral": [30, 25],
            "Weak El Nino": [5, 5],
            "Moderate El Nino": [0, 0],
            "Strong El Nino": [0, 0],
            "Very Strong El Nino": [0, 0],
        })
        save_file = self.tmp_path / "strengths.png"
        ax = plot_noaa_strengths(df, init_month="Aug", init_year=2026, save_path=save_file)
        self.assertIsNotNone(ax)
        self.assertTrue(save_file.exists())

    def test_plot_enso_phase_metric(self):
        summary = pd.DataFrame({
            "phase": ["El Nino", "Neutral", "La Nina"],
            "weighted_mean": [0.65, 0.45, 0.35],
            "unweighted_mean": [0.60, 0.44, 0.36],
            "n_years": [10, 25, 12],
            "total_weight": [1000, 2500, 1200],
        })
        save_file = self.tmp_path / "phase_metric.png"
        ax = plot_enso_phase_metric(summary, metric_label="Loss Ratio", as_pct=True, save_path=save_file)
        self.assertIsNotNone(ax)
        self.assertTrue(save_file.exists())


if __name__ == "__main__":
    unittest.main()

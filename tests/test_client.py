"""Tests for ENSOClient and functional facades."""

import unittest
from unittest.mock import patch

import pandas as pd

from enso_noaa.base import ENSOForecastResult
from enso_noaa.client import ENSOClient, get_enso_predictions


class TestENSOClient(unittest.TestCase):
    """Test suite for ENSOClient."""

    def test_client_init_defaults(self):
        client = ENSOClient(source="noaa")
        self.assertEqual(client.source, "noaa")
        self.assertEqual(client.provider.name, "NOAA")

    def test_client_init_iri(self):
        client = ENSOClient(source="iri")
        self.assertEqual(client.source, "iri")
        self.assertEqual(client.provider.name, "IRI")

    def test_client_init_invalid_source(self):
        with self.assertRaises(ValueError):
            ENSOClient(source="unknown_agency")

    @patch("enso_noaa.noaa.NOAAENSOProvider.fetch_forecast")
    def test_client_get_forecast(self, mock_fetch):
        mock_df = pd.DataFrame({"Season": ["ASO", "SON"], "50%": [-0.2, -0.3]})
        mock_res = ENSOForecastResult(
            source="NOAA",
            product="outlook",
            data=mock_df,
            init_month="Aug",
            init_year=2026,
        )
        mock_fetch.return_value = mock_res

        client = ENSOClient(source="noaa")
        res = client.get_forecast(product="outlook")
        self.assertEqual(res.init_month, "Aug")
        self.assertEqual(res.init_year, 2026)
        self.assertEqual(len(res.to_dataframe()), 2)

    @patch("enso_noaa.noaa.NOAAENSOProvider.fetch_forecast")
    def test_functional_facade_get_enso_predictions(self, mock_fetch):
        mock_df = pd.DataFrame({"Season": ["ASO", "SON"], "50%": [-0.2, -0.3]})
        mock_res = ENSOForecastResult(
            source="NOAA",
            product="outlook",
            data=mock_df,
            init_month="Aug",
            init_year=2026,
        )
        mock_fetch.return_value = mock_res

        df, init_month, init_year = get_enso_predictions(source="noaa", product="outlook", model="50%")
        self.assertEqual(init_month, "Aug")
        self.assertEqual(init_year, 2026)
        self.assertTrue(isinstance(df, pd.DataFrame))


if __name__ == "__main__":
    unittest.main()

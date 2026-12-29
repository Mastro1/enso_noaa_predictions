"""Offline tests for archived NOAA forecasts, using the layout of NOAA's archive page."""

from unittest.mock import Mock

import pytest

from enso_noaa.client import ENSOClient

# NOAA puts page-layout tables before the forecast table.
BANNER = '<table id="top-banner"><tr><td>NOAA</td></tr></table>'
OUTLOOK = ["5%", "15%", "25%", "50%", "75%", "85%", "95%"]
CASES = {
    "outlook": (OUTLOOK, [1.76, 2.06, 2.24, 2.58, 2.91, 3.09, 3.4], ["Season", *OUTLOOK]),
    "probabilities": (
        ["La Niña", "Neutral", "El Niño"],
        [0, 3, 97],
        ["season", "p_lanina", "p_neutral", "p_elnino"],
    ),
    "strengths": ([f"c{i}" for i in range(9)], [0, 0, 0, 0, 1, 4, 10, 25, 60], None),
}


def page(headers, values, issued="August 2026"):
    head = "".join(f"<th>{h}</th>" for h in ["Season", *headers])
    cells = "".join(f"<td>{v}</td>" for v in values)
    return (
        f"{BANNER}<h2>Issued {issued}</h2><table id='enso-archives-table'>"
        f"<tr class='cell-headings'>{head}</tr>"
        f"<tr><th><abbr>NDJ <span>Nov Dec Jan</span></abbr></th>{cells}</tr></table>"
    )


def client_for(html="", json=None):
    client = ENSOClient(source="noaa")
    client.provider.session.get = Mock(return_value=Mock(text=html, json=lambda: json))
    return client


@pytest.mark.parametrize("product", CASES)
def test_archive_returns_requested_product(product):
    headers, values, columns = CASES[product]
    client = client_for(page(headers, values))
    res = client.get_forecast(product=product, year=2026, month=8)

    params = client.provider.session.get.call_args.kwargs["params"]
    assert params == {"type": product, "month": "08", "year": "2026"}
    assert (res.product, res.init_month, res.init_year) == (product, "Aug", 2026)
    assert res.data.iloc[0].tolist() == ["NDJ", *values]
    if columns:
        assert list(res.data.columns) == columns


def test_unavailable_month_raises():
    with pytest.raises(ValueError, match="no archived 'probabilities' forecast for 03/2026"):
        client_for(BANNER).get_forecast(product="probabilities", year=2026, month=3)


def test_different_month_raises():
    html = page(*CASES["probabilities"][:2], issued="September 2026")
    with pytest.raises(ValueError, match="returned Sep 2026"):
        client_for(html).get_forecast(product="probabilities", year=2026, month=8)


@pytest.mark.parametrize("kwargs", [{"month": 8}, {"year": 2026}, {"year": 2026, "month": 13}])
def test_incomplete_or_invalid_date_raises(kwargs):
    client = client_for()
    with pytest.raises(ValueError):
        client.get_forecast(product="probabilities", **kwargs)
    client.provider.session.get.assert_not_called()


def test_list_archive():
    listing = {"outlook": {"2026": ["09", "08"], "2027": ["01"], "years": ["2027", "2026"]}}
    client = client_for(json={"enso_archives": listing})
    assert client.list_archive("outlook") == [(2026, 8), (2026, 9), (2027, 1)]

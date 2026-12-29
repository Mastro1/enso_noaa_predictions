# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - Unreleased

### Added
- `list_archive(product)` on `ENSOClient` and `NOAAENSOProvider`: the months NOAA has archived for each product.

### Fixed
- Archived forecasts (`year=`/`month=`) returned an empty table because the wrong table was read from NOAA's archive page.
- Archived `outlook` requests now return the outlook percentiles instead of being replaced by `probabilities`.

### Changed
- A month NOAA has not archived now raises `ValueError` instead of returning an empty table labelled "Aug 2026".
- Passing only one of `year` and `month` raises `ValueError` instead of silently returning the live forecast.
- Phase functions take `seasons`; the previous name `crop_seasons` is still accepted.

## [0.1.0] - 2026-08-21

### Added
- **Unified Object-Oriented Architecture**: `ENSOClient` supporting NOAA Climate Prediction Center (CPC) and International Research Institute for Climate and Society (IRI).
- **NOAA CPC RONI Outlook**: Scraping and parser for NOAA 9-season Relative Oceanic Niño Index (RONI) percentile forecast tables.
- **NOAA CPC ENSO Probabilities**: Scraping and parser for seasonal El Niño / Neutral / La Niña probabilities.
- **NOAA CPC ENSO Strengths**: 9-category stacked distribution forecast parser (Very Strong El Niño to Strong La Niña).
- **Historical RONI Observations**: Automated extraction of historical monthly RONI observations since 1950.
- **Historical RONI Archives**: Retrospective monthly forecast archive lookup.
- **IRI Multi-Model Plume**: Plume forecast fetching for dynamical and statistical climate models with offline local caching.
- **Phase Classification**: RONI threshold-based ENSO phase classification supporting multi-month wrapping seasons (e.g., southern hemisphere summer `NDJ-DJF-JFM`).
- **Phase-Conditional Metric Weighting**: `phase_conditional_metric` and `enso_weighted_value` for summarizing yearly metrics and blending with forecast probabilities.
- **Publication-Ready Visualizations**: Matplotlib visualizers for RONI fan charts, probability bar charts, stacked strength charts, and phase conditional metrics.
- **Dual Package Imports**: Support for both `import enso_noaa` and `import enso_noaa_predictions`.
- **Complete Test & Offline Fixture Suite**: Comprehensive test suite with captured fixtures for zero-network testing.
- **Documentation Suite**: MkDocs Material documentation with automated GitHub Actions deployment.

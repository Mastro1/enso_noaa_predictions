# Installation

## Prerequisites

`enso_noaa_predictions` requires **Python 3.9** or higher.

The core dependencies are:
- `pandas >= 1.5.0`
- `numpy >= 1.20.0`
- `requests >= 2.28.0`
- `beautifulsoup4 >= 4.11.0`
- `matplotlib >= 3.5.0`

---

## Standard Installation

### From PyPI
```bash
pip install enso-noaa-predictions
```

### From GitHub Repository
To install the latest development version directly from GitHub:
```bash
pip install git+https://github.com/Mastro1/enso_noaa_predictions.git
```

---

## Development Installation

To contribute or run the test and documentation suites locally:

```bash
# 1. Clone repository
git clone https://github.com/Mastro1/enso_noaa_predictions.git
cd enso_noaa_predictions

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1

# 3. Install in editable mode with development extras
pip install -e ".[dev,docs]"
```

---

## Verifying Installation

Verify that the package is installed and accessible in Python:

```bash
python -c "import enso_noaa; print(enso_noaa.__version__)"
```

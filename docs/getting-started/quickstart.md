# Quickstart

This tutorial walks through the primary workflows in `enso_noaa_predictions`.

---

## 1. Initializing the Client

The core interface is [`ENSOClient`](../api/client.md). You can instantiate it for NOAA CPC or IRI:

```python
from enso_noaa import ENSOClient

# NOAA CPC Client (Default & Recommended Operational Provider)
noaa = ENSOClient(source="noaa")

# Note: Live IRI fetching is discontinued upstream (website stopped sharing data).
# source="iri" is supported only when using local historical cache files.
```

---

## 2. Fetching NOAA CPC RONI Outlook

Fetch the 9-season Relative Oceanic Niño Index (RONI) forecast percentiles:

```python
result = noaa.get_forecast(product="outlook")

# Metadata properties
print("Source:", result.source)
print("Issuance:", result.init_month, result.init_year)

# Get tabular pandas DataFrame
df = result.to_dataframe()
print(df.head())
```

### Extracting a Specific Percentile
For integration into parametric pricing or loss models, you can extract a single percentile row (e.g. median 50% or 95% extreme):

```python
p50 = result.get_percentile("50%")
p95 = result.get_percentile("95%")
```

### Direct Visualization
```python
import matplotlib.pyplot as plt

result.plot()
plt.show()
```

---

## 3. ENSO Probabilities & Strengths

### Seasonal Categorical Probabilities
```python
probs = noaa.get_forecast(product="probabilities")
print(probs.to_dataframe())
probs.plot()
plt.show()
```

### 9-Category Detailed Strength Probabilities
```python
strengths = noaa.get_forecast(product="strengths")
print(strengths.to_dataframe())
strengths.plot()
plt.show()
```

---

## 4. Historical Observations

Fetch monthly historical 3-month running mean RONI index from 1950 to present:

```python
historical_roni = noaa.get_historical_roni()
print(historical_roni.tail(10))
```

---

## 5. Backward-Compatible Functional Facade

If you have existing code expecting a functional interface:

```python
from enso_noaa import get_enso_predictions, plot_enso_predictions

df, init_month, init_year = get_enso_predictions(source="noaa", product="outlook", model="50%")
plot_enso_predictions(df, init_month, init_year)
```

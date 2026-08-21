# IRI Multi-Model Plumes (Discontinued / Legacy Support)

> [!WARNING]
> **Live IRI Fetching Discontinued / Unsupported**:
> The International Research Institute for Climate and Society (IRI) at Columbia Climate School **no longer publicly shares ENSO plume table values or forecasts** on their website.
>
> Attempting live fetching via `ENSOClient(source="iri")` will fail and raise a `RuntimeError` unless a pre-existing local cache file (`data/enso_predictions.csv`) is provided.
>
> **Recommended Alternative**: Use **NOAA Climate Prediction Center (CPC)** (`source="noaa"`), which provides active, official Relative Oceanic Niño Index (RONI) probabilistic forecasts, categorical ENSO probabilities, and 9-category strength distributions.

---

## Legacy Provider Architecture

For users with archived historical IRI plume CSV files or cached predictions, `IRIENSOProvider` supports loading and visualizing multi-model plumes with **Dynamical** and **Statistical** models.

```python
from enso_noaa import ENSOClient

# Attempting live fetch without cache will raise RuntimeError:
try:
    client = ENSOClient(source="iri")
    result = client.get_forecast()
except RuntimeError as exc:
    print(f"Expected failure: {exc}")
```

---

## Plume Visualizations (Historical / Cached Plumes)

When cached or historical plume datasets are loaded, `result.plot()` renders the plume with distinct color coding for Dynamical (steelblue) and Statistical (darkorange) models alongside the ensemble mean (black):

```python
import matplotlib.pyplot as plt
from enso_noaa import ENSOForecastResult
import pandas as pd

# Load archived / cached plume CSV
df_cached = pd.read_csv("path/to/cached_iri_plume.csv")
result = ENSOForecastResult(
    source="IRI",
    product="plume",
    data=df_cached,
    init_month="Aug",
    init_year=2026
)

result.plot(save_path="docs/assets/iri_plume.png")
plt.show()
```

![IRI Multi-Model Plume](../assets/iri_plume.png)

---

## Local Caching Fallback

If you have historical forecast plumes, place them at `src/enso_noaa/data/enso_predictions.csv`. `IRIENSOProvider` will automatically detect the cache file and use it as a fallback instead of making live web requests.

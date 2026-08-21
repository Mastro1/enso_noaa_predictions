# IRI Multi-Model Plumes

The International Research Institute for Climate and Society (IRI) at Columbia Climate School publishes multi-model seasonal plume forecasts comprising both **Dynamical** and **Statistical** models.

---

## Accessing IRI Forecasts

```python
from enso_noaa import ENSOClient

client = ENSOClient(source="iri")
result = client.get_forecast()

print("Issuance:", result.init_month, result.init_year)
df = result.to_dataframe()
print(df.head())
```

---

## Plume Visualizations

`result.plot()` renders the plume with distinct color coding for Dynamical (steelblue) and Statistical (darkorange) models alongside the ensemble mean (black):

```python
import matplotlib.pyplot as plt

result.plot(save_path="docs/assets/iri_plume.png")
plt.show()
```

![IRI Multi-Model Plume](../assets/iri_plume.png)

---

## Local Caching Architecture

To protect against network dropouts or upstream IRI changes, `IRIENSOProvider` automatically maintains a local CSV cache in the user's cache directory:

```python
# Force a cache refresh
result = client.get_forecast(force_download=True)
```

# Visualization & Plotting

`enso_noaa_predictions` includes comprehensive plotting functions built on Matplotlib.

---

## 1. Domain Object Plotting

All forecast results returned from `client.get_forecast()` are wrapped in `ENSOForecastResult`, which exposes `.plot()`:

```python
from enso_noaa import ENSOClient
import matplotlib.pyplot as plt

client = ENSOClient(source="noaa")

# Plot Outlook fan chart
res_outlook = client.get_forecast(product="outlook")
ax = res_outlook.plot()

# Or pass custom axes and save to file
fig, ax = plt.subplots(figsize=(12, 6))
res_outlook.plot(ax=ax, save_path="custom_outlook.pdf")
plt.show()
```

---

## 2. Standalone Plotting Functions

You can also call the specialized plotting functions directly on pandas DataFrames:

```python
from enso_noaa import (
    plot_noaa_outlook,
    plot_noaa_probabilities,
    plot_noaa_strengths,
    plot_enso_phase_metric
)

# Plot ENSO Probabilities
plot_noaa_probabilities(df_probs, init_month="Aug", init_year=2026)

# Plot Strengths Distribution
plot_noaa_strengths(df_strengths, init_month="Aug", init_year=2026)

# Plot Phase Conditional Metric Bar Chart
plot_enso_phase_metric(
    cond_summary, 
    metric_label="Loss Ratio (%)", 
    as_pct=True,
    save_path="loss_ratio_by_phase.png"
)
```

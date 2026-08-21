# Phase Classification & Parametric Pricing

A critical use case of ENSO predictions in agriculture, energy, and reinsurance is **phase-conditional pricing**: evaluating whether upcoming seasonal risks are skewed by El Niño, Neutral, or La Niña conditions.

---

## 1. Classifying Historical Crop Windows

Agricultural seasons often do not align cleanly with calendar years. For instance:
- **Ethiopian Meher Season**: `["JAS", "ASO", "SON"]` (contiguous within year $Y$)
- **Southern Hemisphere Summer (Brazil/Argentina)**: `["NDJ", "DJF", "JFM"]` (wraps around the Dec $\to$ Jan boundary)

The function `classify_enso_phases` handles calendar-year wrapping automatically:

```python
from enso_noaa import ENSOClient, classify_enso_phases

client = ENSOClient(source="noaa")
historical_roni = client.get_historical_roni()

# Classify Austral summer season (wrapping across year boundary)
phase_history = classify_enso_phases(
    historical_roni,
    crop_seasons=["NDJ", "DJF", "JFM"],
    cool_thresh=-0.5,
    warm_thresh=0.5
)

print(phase_history.tail(10))
# Returns DataFrame with ['year', 'roni_mean', 'phase']
```

---

## 2. Computing Phase-Conditional Loss Metrics

Given historical loss ratios or burning costs per year, compute conditional summaries:

```python
from enso_noaa import phase_conditional_metric

# Example historical loss data
import pandas as pd
crop_loss_df = pd.DataFrame({
    "year": [2018, 2019, 2020, 2021, 2022, 2023],
    "loss_ratio": [0.35, 0.92, 0.40, 0.28, 0.85, 0.30],
    "premium": [1000, 1200, 1100, 1300, 1500, 1400]
})

cond_summary = phase_conditional_metric(
    crop_loss_df,
    phase_history,
    value_col="loss_ratio",
    weight_col="premium"
)
print(cond_summary)
```

---

## 3. Forecast-Weighted Loss Blending

Blend the historical phase metrics with upcoming seasonal forecast probabilities:

```python
from enso_noaa import enso_weighted_value

# Probabilities from NOAA or expert judgment
upcoming_probs = {
    "El Nino": 0.20,
    "Neutral": 0.70,
    "La Nina": 0.10
}

weighted_expected_lr = enso_weighted_value(
    cond_summary,
    upcoming_probs
)
print(f"ENSO-Weighted Loss Ratio: {weighted_expected_lr:.2%}")
```

# NOAA CPC RONI Forecasts & Data

The **Relative Oceanic Niño Index (RONI)** measures sea surface temperature anomalies in the Niño 3.4 region relative to the broader tropical ocean.

---

## Products Available

The `NOAAENSOProvider` supports four distinct products via `client.get_forecast(product=...)`:

| Product Name | Description | Output Structure |
| :--- | :--- | :--- |
| `"outlook"` | 9-season RONI percentile forecast table | `[Season, 5%, 15%, 25%, 50%, 75%, 85%, 95%]` |
| `"probabilities"` | 9-season categorical ENSO state probabilities | `[Season, La Nina, Neutral, El Nino]` |
| `"strengths"` | 9-season detailed strength breakdown | `[Season, Very Strong El Nino, ..., Strong La Nina]` |
| `"historical_roni"` | Historical continuous monthly RONI records (1950–Present) | `[Year, DJF, JFM, FMA, ..., NDJ]` |

---

## 1. RONI Outlook Fan Chart

The Outlook product provides the distribution of RONI anomalies across the next 9 overlapping seasons.

```python
from enso_noaa import ENSOClient
import matplotlib.pyplot as plt

client = ENSOClient(source="noaa")
outlook = client.get_forecast(product="outlook")

# Save directly to file or render to matplotlib axes
fig_ax = outlook.plot(save_path="docs/assets/roni_outlook.png")
plt.show()
```

![NOAA CPC RONI Outlook Fan Chart](../assets/roni_outlook.png)

---

## 2. Categorical Probabilities

Seasonal categorical probabilities for La Niña, Neutral, and El Niño summing to 100%:

```python
probs = client.get_forecast(product="probabilities")
probs.plot(save_path="docs/assets/enso_probabilities.png")
plt.show()
```

![NOAA CPC ENSO Probabilities](../assets/enso_probabilities.png)

---

## 3. Detailed Strength Breakdown

NOAA CPC bins probabilistic forecasts into **9 granular strength categories**:

| Category | RONI Anomaly Threshold | Official Band |
| :--- | :--- | :--- |
| **Very Strong El Niño** | $\text{RONI} \ge +2.0^\circ\text{C}$ | `Index >= 2.0°C` |
| **Strong El Niño** | $+1.5^\circ\text{C} \le \text{RONI} < +2.0^\circ\text{C}$ | `1.5°C <= Index < 2.0°C` |
| **Moderate El Niño** | $+1.0^\circ\text{C} \le \text{RONI} < +1.5^\circ\text{C}$ | `1.0°C <= Index < 1.5°C` |
| **Weak El Niño** | $+0.5^\circ\text{C} \le \text{RONI} < +1.0^\circ\text{C}$ | `0.5°C <= Index < 1.0°C` |
| **Neutral** | $-0.5^\circ\text{C} < \text{RONI} < +0.5^\circ\text{C}$ | `-0.5°C < Index < 0.5°C` |
| **Weak La Niña** | $-1.0^\circ\text{C} < \text{RONI} \le -0.5^\circ\text{C}$ | `-0.5°C >= Index > -1.0°C` |
| **Moderate La Niña** | $-1.5^\circ\text{C} < \text{RONI} \le -1.0^\circ\text{C}$ | `-1.0°C >= Index > -1.5°C` |
| **Strong La Niña** | $-2.0^\circ\text{C} < \text{RONI} \le -1.5^\circ\text{C}$ | `-1.5°C >= Index > -2.0°C` |
| **Very Strong La Niña** | $\text{RONI} \le -2.0^\circ\text{C}$ | `Index <= -2.0°C` |

```python
strengths = client.get_forecast(product="strengths")
strengths.plot(save_path="docs/assets/enso_strengths.png")
plt.show()
```

![NOAA CPC ENSO Strength Probabilities](../assets/enso_strengths.png)

---

## 4. Retrospective Archives

You can query retrospective monthly forecasts from the NOAA CPC archive using `year` and `month`:

```python
archive = client.get_forecast(product="outlook", year=2024, month=3)
print(f"Archive from {archive.init_month} {archive.init_year}")
```

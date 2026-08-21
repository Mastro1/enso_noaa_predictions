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
fig_ax = outlook.plot(save_path="roni_outlook.png")
```

---

## 2. Categorical Probabilities

Probabilities for each season summing to 100%:

```python
probs = client.get_forecast(product="probabilities")
probs.plot(save_path="enso_probabilities.png")
```

---

## 3. Detailed Strength Breakdown

NOAA CPC bins forecasts into 9 strength categories:
1. Very Strong El Niño ($RONI \ge +2.0^\circ\text{C}$)
2. Strong El Niño ($+1.5 \le RONI < +2.0^\circ\text{C}$)
3. Moderate El Niño ($+1.0 \le RONI < +1.5^\circ\text{C}$)
4. Weak El Niño ($+0.5 \le RONI < +1.0^\circ\text{C}$)
5. Neutral ($-0.5 < RONI < +0.5^\circ\text{C}$)
6. Weak La Niña ($-1.0 < RONI \le -0.5^\circ\text{C}$)
7. Moderate La Niña ($-1.5 < RONI \le -1.0^\circ\text{C}$)
8. Strong La Niña ($RONI \le -1.5^\circ\text{C}$)

```python
strengths = client.get_forecast(product="strengths")
strengths.plot(save_path="enso_strengths.png")
```

---

## 4. Retrospective Archives

You can query retrospective monthly forecasts using `year` and `month`:

```python
archive = client.get_forecast(product="outlook", year=2024, month=3)
print(f"Archive from {archive.init_month} {archive.init_year}")
```

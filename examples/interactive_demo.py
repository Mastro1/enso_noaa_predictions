# %% [markdown]
# # ENSO Forecast & Climate Analysis Demo
#
# This notebook demonstrates the **`enso_noaa_predictions`** module:
# 1. **NOAA CPC RONI Outlook** (RONI fan chart & percentiles)
# 2. **NOAA CPC ENSO Probabilities** (El Niño / Neutral / La Niña chances)
# 3. **NOAA CPC ENSO Strength Probabilities** (9-category stacked distribution)
# 4. **NOAA CPC Historical Archives** lookup
# 5. **Historical RONI observations** & phase classification
# 6. **Phase-conditional weighting** for parametric & insurance pricing
# 7. **Columbia Climate School IRI provider** (`source="iri"`) with local cache fallback

# %%
import matplotlib.pyplot as plt
import pandas as pd
from enso_noaa import (
    ENSOClient,
    NOAAENSOProvider,
    classify_enso_phases,
    forecast_phase_probs,
    get_enso_predictions,
    plot_enso_predictions,
    plot_noaa_outlook,
    plot_noaa_probabilities,
    plot_noaa_strengths,
)

# %% [markdown]
# ## 1. NOAA CPC RONI Outlook (Default Forecast)
#
# Fetches the official 9-season Relative Oceanic Niño Index (RONI) percentile forecast from NOAA CPC.

# %%
# Initialize the NOAA client
client = ENSOClient(source="noaa")

# Fetch the live RONI Outlook
outlook_res = client.get_forecast(product="outlook")
print(f"Issuance: {outlook_res.init_month} {outlook_res.init_year}")
print("Outlook Percentiles Table:")
display_df = outlook_res.to_dataframe()
print(display_df)

# %% [markdown]
# ### 1.1 Render NOAA Outlook Fan Chart
# Replicates NOAA's official visual layout with 5–95%, 15–85%, 25–75% shaded bands and the central Mean line.

# %%
# Direct domain object plotting
ax = outlook_res.plot()
plt.show()

# %% [markdown]
# ### 1.2 Downstream Format (Extract Specific Percentiles)
# Loss modeling workflows can extract any specific percentile (e.g. `50%`, `95%`, `5%`) in a 1-row format.

# %%
# Median / 50% forecast (default for loss curve calibration)
p50_row = outlook_res.get_percentile("50%")
print("50% (Median/Mean) Row for Downstream Models:")
print(p50_row)

# 95% extreme warm scenario
p95_row = outlook_res.get_percentile("95%")
print("\n95% Percentile Row:")
print(p95_row)

# %% [markdown]
# ## 2. NOAA CPC ENSO Probabilities
#
# Fetches the 3-state chances (La Niña, Neutral, El Niño) across the upcoming 9 seasons.

# %%
probs_res = client.get_forecast(product="probabilities")
print(f"Probabilities Issuance: {probs_res.init_month} {probs_res.init_year}")
print(probs_res.to_dataframe())

# %%
# Plot Official NOAA ENSO Probabilities 3-bar chart
ax = probs_res.plot()
plt.show()

# %% [markdown]
# ## 3. NOAA CPC ENSO Strength Probabilities
#
# Fetches the detailed 9-category strength breakdown (Very Strong, Strong, Moderate, Weak for both El Niño and La Niña, plus Neutral).

# %%
strengths_res = client.get_forecast(product="strengths")
print(f"Strength Probabilities Issuance: {strengths_res.init_month} {strengths_res.init_year}")
print(strengths_res.to_dataframe().head())

# %%
# Plot NOAA CPC ENSO Strength Probabilities (stacked bar chart)
ax = strengths_res.plot()
plt.show()

# %% [markdown]
# ## 4. NOAA CPC Archives Retrieval
#
# Query historical forecast issuances from the NOAA CPC archive (e.g. July 2026).

# %%
noaa = NOAAENSOProvider()
archived_probs = noaa.fetch_archive(product="probabilities", year=2026, month=7)
print(f"Archived Issuance: {archived_probs.init_month} {archived_probs.init_year}")
print(archived_probs.to_dataframe().head())

# Plot archived probabilities
ax = archived_probs.plot()
plt.show()

# %% [markdown]
# ## 5. Historical RONI Observations & Phase Classification
#
# Fetches NOAA's complete historical RONI timeseries from 1950 to present, and classifies crop seasons into ENSO phases.

# %%
roni_hist = client.get_historical_roni()
print(f"Historical RONI record: {len(roni_hist)} years ({roni_hist['year'].min()} - {roni_hist['year'].max()})")
print(roni_hist.tail())

# Classify austral summer crop window (e.g. Zambia/Botswana NDJ, DJF, JFM)
crop_window = ["NDJ", "DJF", "JFM"]
classified_phases = classify_enso_phases(roni_hist, crop_window)
print("\nClassified ENSO Phases (Recent 5 years):")
print(classified_phases.tail())

# %% [markdown]
# ## 6. Phase-Conditional Metric Weighting
#
# Collapse forecast probabilities over crop seasons to compute upcoming season phase probabilities.

# %%
phase_weights = probs_res.get_phase_probabilities(crop_seasons=["OND", "NDJ", "DJF"])
print("Upcoming Crop Window Phase Probabilities:")
for phase, prob in phase_weights.items():
    print(f"  {phase}: {prob*100:.1f}%")

# %% [markdown]
# ## 7. Legacy Functional Facade & IRI Fallback
#
# Demonstrates 100% backward compatibility with previous functional calls and IRI source.

# %%
# Functional facade with default NOAA source
df_noaa, m_noaa, y_noaa = get_enso_predictions()
print(f"Functional NOAA Prediction: {m_noaa} {y_noaa}")
print(df_noaa)

# Legacy IRI provider with local cache fallback
df_iri, m_iri, y_iri = get_enso_predictions(source="iri", model="total_avg")
print(f"\nLegacy IRI Prediction: {m_iri} {y_iri}")
print(df_iri)

# %% [markdown]
# ## 8. Save Forecast Output to Disk

# %%
saved_path = outlook_res.save()
print(f"Successfully saved forecast data to: {saved_path}")

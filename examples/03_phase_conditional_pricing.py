"""Phase classification and parametric loss ratio weighting example."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from enso_noaa import (
    ENSOClient,
    classify_enso_phases,
    phase_conditional_metric,
    enso_weighted_value,
    plot_enso_phase_metric,
)

def main():
    client = ENSOClient(source="noaa")
    
    print("Fetching historical RONI observations...")
    hist_roni = client.get_historical_roni()
    
    # 1. Classify Austral Summer Crop Window (NDJ - DJF - JFM)
    print("\nClassifying historical years for NDJ-DJF-JFM crop window...")
    phase_df = classify_enso_phases(
        hist_roni,
        crop_seasons=["NDJ", "DJF", "JFM"],
        cool_thresh=-0.5,
        warm_thresh=0.5,
    )
    print(phase_df.tail(10))

    # 2. Simulate historical portfolio loss data
    years = phase_df["year"].tolist()
    np.random.seed(42)
    synthetic_lr = np.random.uniform(0.3, 0.9, size=len(years))
    # Give El Niño slightly elevated losses for illustration
    for i, y in enumerate(years):
        ph = phase_df.loc[phase_df["year"] == y, "phase"].values[0]
        if ph == "El Nino":
            synthetic_lr[i] += 0.25

    loss_df = pd.DataFrame({
        "year": years,
        "loss_ratio": synthetic_lr,
        "premium": 1000.0,
    })

    # 3. Compute Phase Conditional Metric
    summary = phase_conditional_metric(
        loss_df,
        phase_df,
        value_col="loss_ratio",
        weight_col="premium",
    )
    print("\nPhase-Conditional Loss Ratio Summary:")
    print(summary)

    # 4. Forecast-Weighted Loss Blending
    forecast_probs = {"El Nino": 0.40, "Neutral": 0.50, "La Nina": 0.10}
    weighted_lr = enso_weighted_value(summary, forecast_probs)
    print(f"\nENSO-Weighted Expected Loss Ratio: {weighted_lr:.2%}")

    # 5. Visualize
    plot_enso_phase_metric(summary, metric_label="Loss Ratio (%)", as_pct=True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()

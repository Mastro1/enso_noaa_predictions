"""NOAA CPC RONI Forecast Suite (Outlook, Probabilities, Strengths)."""

import matplotlib.pyplot as plt
from enso_noaa import ENSOClient

def main():
    client = ENSOClient(source="noaa")

    # 1. Probabilities
    print("Fetching ENSO Probabilities...")
    probs = client.get_forecast(product="probabilities")
    print(probs.to_dataframe())
    probs.plot()
    plt.show()

    # 2. 9-Category Strengths
    print("Fetching ENSO Strength Breakdown...")
    strengths = client.get_forecast(product="strengths")
    print(strengths.to_dataframe())
    strengths.plot()
    plt.show()

if __name__ == "__main__":
    main()

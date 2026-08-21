"""Quickstart example demonstrating basic usage of enso_noaa."""

import matplotlib.pyplot as plt
from enso_noaa import ENSOClient

def main():
    print("=== Initializing ENSOClient ===")
    client = ENSOClient(source="noaa")

    print("\n=== Fetching NOAA CPC RONI Outlook ===")
    outlook = client.get_forecast(product="outlook")
    print(f"Issuance: {outlook.init_month} {outlook.init_year}")
    print(outlook.to_dataframe())

    print("\n=== Extracting Median (50%) Percentile Row ===")
    p50 = outlook.get_percentile("50%")
    print(p50)

    print("\n=== Rendering NOAA Outlook Fan Chart ===")
    ax = outlook.plot()
    plt.title(f"NOAA RONI Outlook - {outlook.init_month} {outlook.init_year}")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()

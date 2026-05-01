# This script downloads federal payment records for Massachusetts using the USASpending API.
import requests
import pandas as pd

API_URL = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
CSV_PATH = "./data/MA_federal_payments.csv"

# Fields to request from the API response
FIELDS = [
    "Award ID",
    "Recipient Name",
    "Awarding Agency",
    "Funding Agency",
    "Award Type",
    "Award Amount",
    "Total Obligation",
    "Description",
    "Place of Performance City Code",
    "Place of Performance State Code",
    "Place of Performance Country Code",
    "Place of Performance Zip5",
    "Last Modified Date"
]

# Fetch payment records with pagination
def fetch_payments():
    all_results = []
    page = 1
    while True:
        # Prepare request payload for each page
        payload = {
            "filters": {
                "place_of_performance_locations": [{"country": "USA", "state": "MA"}],
                "time_period": [{"start_date": "2021-10-01", "end_date": "2025-09-30"}],
                "award_type_codes": ["06", "10"]
            },
            "fields": FIELDS,
            "limit": 100,
            "page": page
        }

        # Make API request and handle errors
        try:
            resp = requests.post(API_URL, json=payload, timeout=30)

            if resp.status_code == 422:
                print("Reached end of available data (422). Stopping.")
                break

            resp.raise_for_status()
            data = resp.json()
            results = data.get("results", [])
        except Exception as e:
            print(f"Error on page {page}: {e}")
            break

        # Stop if the response contains no records
        if not results:
            print("No more results, stopping.")
            break

        all_results.extend(results)
        print(f"Fetched page {page}, got {len(results)} records, total so far: {len(all_results)}")

        if len(results) < 100:
            break
        page += 1

    # Convert all collected results into a DataFrame
    df = pd.DataFrame(all_results)
    # Save output to CSV file
    df.to_csv(CSV_PATH, index=False)
    print(f"Finished. Saved {len(df)} records to {CSV_PATH}")

if __name__ == "__main__":
    fetch_payments()
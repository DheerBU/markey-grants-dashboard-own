# This script downloads federal grant award data for Massachusetts using the USASpending API.
import requests
import pandas as pd

# Request payload specifying filters, fields to return, and pagination settings
url = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
payload = {
    "filters": {
        "place_of_performance_locations": [{"country": "USA", "state": "MA"}],
        "time_period": [{"start_date": "2021-10-01", "end_date": "2025-09-30"}],
        "award_type_codes": ["02", "03", "04", "05"]
    },
    "fields": [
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
    ],
    "page": 1,
    "limit": 100
}

# Container to store results across multiple pages
all_results = []
# Loop through paginated API results until no more data is returned
while True:
    r = requests.post(url, json=payload, timeout=30)
    # Stop if the request fails
    if r.status_code != 200:
        print(f"Request failed with status code {r.status_code}")
        break
    data = r.json()
    results = data.get('results', [])
    # Break when no additional results are returned
    if not results:
        break
    all_results.extend(results)
    print(f"Fetched page {payload['page']}, got {len(results)} records, total so far: {len(all_results)}")
    # Stop pagination when fewer results than the page limit are returned (last page)
    if len(results) < payload['limit']:
        break
    payload['page'] += 1

# Convert collected results into a DataFrame
df = pd.DataFrame(all_results)
# Save the dataset to a CSV file in the data directory
csv_path = "./data/MA_federal_grants.csv"
df.to_csv(csv_path, index=False)
print(f"Saved {len(df)} records to {csv_path}")
import requests
import pandas as pd

### Setup: Define the API endpoint URL
url = "https://api.usaspending.gov/api/v2/search/spending_by_award/"

### Define the payload with filters and fields for the API request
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

### Initialize a list to collect all results across pages
all_results = []

### Loop to paginate through API results until no more data is returned
while True:
    # Make a POST request to the API with the current payload
    r = requests.post(url, json=payload, timeout=30)
    
    # Check if the request was successful; if not, print error and exit loop
    if r.status_code != 200:
        print(f"Request failed with status code {r.status_code}")
        break
    
    # Parse the JSON response
    data = r.json()
    results = data.get('results', [])
    
    # If no results returned, exit the loop (end of data)
    if not results:
        break
    
    # Append the current page's results to the cumulative list
    all_results.extend(results)
    
    # Print progress information about current page and total records fetched
    print(f"Fetched page {payload['page']}, got {len(results)} records, total so far: {len(all_results)}")
    
    # If fewer results than the limit are returned, assume this is the last page
    if len(results) < payload['limit']:
        break
    
    # Increment the page number in the payload to fetch the next page
    payload['page'] += 1

### Convert the collected results into a pandas DataFrame
df = pd.DataFrame(all_results)

### Define the file path to save the data as CSV
csv_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_grants.csv"

### Save the DataFrame to CSV without the index column
df.to_csv(csv_path, index=False)

### Print confirmation message with the number of records saved
print(f"Saved {len(df)} records to {csv_path}")
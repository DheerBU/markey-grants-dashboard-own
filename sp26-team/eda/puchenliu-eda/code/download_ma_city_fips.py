import requests
import pandas as pd

### Setup: Define the API endpoint URL with parameters
# URL parameters:
# get=NAME,PLACE : retrieve city name and place code
# for=place:*    : get all places
# in=state:25   : restrict to state with FIPS code 25 (Massachusetts)
url = "https://api.census.gov/data/2020/dec/pl?get=NAME,PLACE&for=place:*&in=state:25"

### API Request: Fetch data from the Census API
resp = requests.get(url)

# Check if the request was successful (HTTP status code 200)
if resp.status_code == 200:
    # Parse the JSON response
    data = resp.json()
    
    ### Data Processing: Convert JSON data to pandas DataFrame
    # First row contains column headers
    cols = data[0]
    # Remaining rows contain the data
    rows = data[1:]
    # Create DataFrame with appropriate column names
    df = pd.DataFrame(rows, columns=cols)

    # Rename columns for clarity
    df = df.rename(columns={"PLACE": "City Code", "NAME": "City Name"})
    # Select only relevant columns
    df = df[["City Code", "City Name"]]

    ### File Saving: Output the DataFrame to a CSV file
    out_path = "/Users/liupuchen/VsCode/PythonProject/701-project/ma_city_fips.csv"
    # Save without the DataFrame index
    df.to_csv(out_path, index=False)
    print(f"Saved city FIPS mapping to {out_path}")
    print(df.head())
else:
    # Print error message if the request failed
    print("Request failed:", resp.status_code)
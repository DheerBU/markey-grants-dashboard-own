import pandas as pd
import matplotlib.pyplot as plt

### File Paths and Data Loading ###
# Define file paths for the datasets
all_awards_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_awards.csv"
cancelled_path = "/Users/liupuchen/VsCode/PythonProject/701-project/cancelled_awards.csv"
city_fips_path = "/Users/liupuchen/VsCode/PythonProject/701-project/ma_city_fips.csv"

# Load datasets into pandas DataFrames
all_awards = pd.read_csv(all_awards_path)
cancelled = pd.read_csv(cancelled_path)
city_fips = pd.read_csv(city_fips_path)

### Data Type Conversion and Formatting ###
# Convert city code columns to string type for consistency
all_awards["Place of Performance City Code"] = all_awards["Place of Performance City Code"].astype(str)
cancelled["Place of Performance City Code"] = cancelled["Place of Performance City Code"].astype(str)
city_fips["City Code"] = city_fips["City Code"].astype(str)

# Zero-pad city codes to ensure 5-character length and keep last 5 characters
# This standardizes city codes for accurate merging
all_awards["Place of Performance City Code"] = all_awards["Place of Performance City Code"].str.zfill(5).str[-5:]
cancelled["Place of Performance City Code"] = cancelled["Place of Performance City Code"].str.zfill(5).str[-5:]
city_fips["City Code"] = city_fips["City Code"].str.zfill(5)

### Data Merging ###
# Merge city FIPS codes and names into awards datasets based on city code
all_awards = all_awards.merge(city_fips, how="left",
                              left_on="Place of Performance City Code",
                              right_on="City Code")
cancelled = cancelled.merge(city_fips, how="left",
                            left_on="Place of Performance City Code",
                            right_on="City Code")

### City Name Cleaning ###
# Clean city names by removing common suffixes and descriptors for uniformity
for df in (all_awards, cancelled):
    if "City Name" in df.columns:
        df["City Name"] = df["City Name"].str.replace(", Massachusetts", "", regex=False)
        df["City Name"] = df["City Name"].str.replace(" city", "", regex=False)
        df["City Name"] = df["City Name"].str.replace(" town", "", regex=False)
        df["City Name"] = df["City Name"].str.replace(" CDP", "", regex=False)

### Summary Information ###
print("Data loaded and merged with city names")
print("All awards:", all_awards.shape)
print("Cancelled awards:", cancelled.shape)

### Analysis and Visualization: Total Award Amount by City ###
# Aggregate total award amount by city and sort descending
city_totals = all_awards.groupby("City Name")["Award Amount"].sum().sort_values(ascending=False)

# Plot top 10 cities by total award amount
plt.figure(figsize=(12,6))
city_totals.head(10).plot(kind="bar", color="skyblue")
plt.title("Top 10 Cities in MA by Total Award Amount")
plt.xlabel("City Name")
plt.ylabel("Total Award Amount")
plt.tight_layout()
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/top10_cities_total.png")
print("Top 10 cities by total awards saved as top10_cities_total.png")

### Analysis and Visualization: Cancelled Award Amount by City ###
# Aggregate total cancelled award amount by city and sort ascending
cancelled_city_totals = cancelled.groupby("City Name")["Award Amount"].sum().sort_values()

# Plot top 10 cities by cancelled award amount (lowest amounts)
plt.figure(figsize=(12,6))
cancelled_city_totals.head(10).plot(kind="bar", color="red")
plt.title("Top 10 Cities in MA by Cancelled Award Amount")
plt.xlabel("City Name")
plt.ylabel("Cancelled Award Amount")
plt.tight_layout()
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/top10_cities_cancelled.png")
print("Top 10 cities by cancelled awards saved as top10_cities_cancelled.png")
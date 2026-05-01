# Demographics Processing Guide 

## 1. 📖 Overview

This document details the workflow of the `Demographics_Data_Processing.py` script. The purpose of this pipeline is to fetch, process, and store demographic and economic data for Massachusetts cities and towns.

By integrating this data, the project can analyze not just *how much* money was cancelled, but *which communities* were most affected based on population size, racial composition, and economic status (Income/Poverty).

## 2. ⚙️ Prerequisites & Dependencies

Unlike the other pipelines, this script requires a specific library to interface with the U.S. Census API.

### Python Libraries
* `pandas`: For data manipulation.
* `sqlite3`: For database storage.
* **`censusdata`**: A specialized library to download data from the Census API.
* `config`: Local configuration file.

To install the required census library:
```bash
pip install censusdata pandas
````

### Configuration (`config.py`)

The script uses `config.py` to determine where to save the data. Ensure these variables are set:

  * `DB_PATH`: Path to the SQLite database.
  * `STATE_FIPS`: FIPS code for Massachusetts ('25').
  * `TABLE_CENSUS_2020`, `TABLE_ACS_2023`, `TABLE_CENSUS_COMBINED`: Table names for storage.

## 3\. 🔄 Pipeline Workflow

The script executes a 3-step process to build a comprehensive demographic profile.

### Step 1: Download 2020 Decennial Census (Population)

  * **Source**: U.S. Census 2020 Redistricting Data (PL 94-171).
  * **Goal**: Get accurate population and race/ethnicity counts.
  * **Geography**: Fetches data at the "Place" level (Cities) and "County Subdivision" level (Towns) to ensure full coverage of Massachusetts.
  * **Key Metrics**:
      * Total Population
      * Race: White, Black/African American, Asian, Native American, Pacific Islander, Other, Two or More Races.
      * Ethnicity: Hispanic or Latino.

### Step 2: Download ACS 2023 Data (Economics)

  * **Source**: American Community Survey (ACS) 5-Year Estimates (2019-2023).
  * **Goal**: Get economic indicators that the Decennial Census does not track.
  * **Key Metrics**:
      * **Median Household Income**: The median income for households in that city.
      * **Poverty Rate**: Calculated as `(Population below poverty level / Total Population for whom poverty status is determined)`.

### Step 3: Create Combined Dataset

  * **Goal**: Merge Population and Economic data into a single "Master Demographics" table.
  * **Transformation**:
      * Joins Step 1 and Step 2 data on the geographic identifier.
      * **Standardization**: Creates a `city_clean` column (Upper Case, stripped of whitespace) to serve as the "Join Key" for the Financial Data in later analysis steps.

## 4\. 📚 Data Dictionary

The script automatically renames cryptic Census API codes into readable column names. Here is the mapping:

| Category | Variable Name | Description |
| :--- | :--- | :--- |
| **Geography** | `place_name` | The official name of the city/town (e.g., "Boston city, Massachusetts"). |
| **Geography** | `city_clean` | The standardized name for matching (e.g., "BOSTON"). |
| **Population** | `population_2020` | Total population count (2020). |
| **Race** | `white_alone` | Population identifying as White alone. |
| **Race** | `black_alone` | Population identifying as Black/African American alone. |
| **Race** | `asian_alone` | Population identifying as Asian alone. |
| **Race** | `hispanic_or_latino` | Population identifying as Hispanic or Latino (of any race). |
| **Race** | `minority_population` | Calculated as `Total - White Alone`. |
| **Economic** | `median_household_income` | Median income in USD (2023 inflation-adjusted). |
| **Economic** | `poverty_rate` | Percentage of population below the poverty line. |

## 5\. 🚀 Usage

Run the script directly from the terminal. No arguments are required if `config.py` is set up.

```bash
python Census_Pipeline.py
```

## 6\. 📊 Outputs

Upon completion, the script populates the SQLite database (`usaspending.db`) with three tables:

1.  **`census_2020_pl94`**: Raw population data.
2.  **`acs_2023_economics`**: Raw economic data.
3.  **`census_combined_data`** (Target Table): The final joined table containing `city_clean`, population, race, income, and poverty data, ready to be merged with financial records.

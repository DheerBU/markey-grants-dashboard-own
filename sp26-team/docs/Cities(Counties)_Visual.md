# Massachusetts Cities Visual Pipeline

This project contains a data analysis pipeline (`Cities_visual_pipeline.py`) designed to analyze financial impact data for Massachusetts cities and counties for Fiscal Year 2025.

The pipeline performs Extract, Transform, Load (ETL) operations, merges financial records with census population data, calculates per-capita metrics, and generates visualizations.

##  Overview

The script performs the following specific operations:
1.  **Data Loading**: Connects to a SQLite database (`usaspending.db`) and loads local Census CSV/JSON mapping files.
2.  **Data Cleaning**: Standardizes city names by:
    * Converting to uppercase and stripping whitespace.
    * Applying a manual dictionary map for known corrections.
    * Removing generic suffixes/prefixes like "CITY OF " and " TOWN".
3.  **Aggregation**: Sums financial impact by City and County.
4.  **Integration**: Merges financial data with 2020 Census population data.
5.  **Analysis**: Calculates **Per-Capita Financial Impact** for both Cities and Counties.
6.  **Visualization**: Generates top-10 bar charts for total impact and per-capita impact.
7.  **Export**: Saves summary CSVs and high-resolution PNG charts.

##  Prerequisites

### Python Dependencies
Ensure you have Python 3.x installed along with the following libraries:

```bash
pip install pandas matplotlib seaborn folium requests
````

*Note: `sqlite3` and `json` are part of the Python standard library.*

### File Structure & Configuration

The script relies on a `config.py` file to locate data sources and output directories. Ensure your project structure looks similar to this:

```text
project_root/
│
├── Cities_visual_pipeline.py  # Main script
├── config.py                  # Configuration variables
├── inputs/
│   ├── usaspending.db         # SQLite database
│   ├── MA_census_2020.csv     # Population data
│   └── city_mappings.json     # JSON manual corrections
├── outputs/
│   ├── images/                # Generated plots
│   └── data/                  # Generated CSV summaries
```

### Required `config.py`

Create a `config.py` file in the same directory with the following variables:

```python
# config.py example
import os

# Paths
DB_PATH = os.path.join('inputs', 'usaspending.db')
CENSUS_PATH = os.path.join('inputs', 'MA_census_2020.csv')
MAPPING_JSON = os.path.join('inputs', 'city_mappings.json')

# Output Directories
IMAGES_DIR = os.path.join('outputs', 'images')
OUTPUT_DIR = os.path.join('outputs', 'data')

# Database Config
TABLE_DETAILS = 'financial_impact_details'  # The table to query inside sqlite
```

##  Data Requirements

1.  **SQLite Database**: Must contain a table (specified in `config.TABLE_DETAILS`) with columns:
      * `primary_place_of_performance_city_name`
      * `financial_impact`
      * `Fiscal year` (Script filters for 2025)
2.  **Census CSV**: Must contain columns:
      * `city_or_town`
      * `population_2020`
      * `county`
3.  **Mapping JSON**: A simple key-value object for correcting city names:
    ```json
    {
      "MARSTONS MILLS": "BARNSTABLE",
      "DORCHESTER": "BOSTON"
    }
    ```

##  Usage

Run the script directly from the terminal:

```bash
python Cities_visual_pipeline.py
```

##  Outputs

Upon successful execution, the script generates the following in your configured output directories:

### Visualizations (`config.IMAGES_DIR`)

![city_or_town_analysis](../images/city_or_town_financial_impact_analysis.png)

  * **`city_or_town_financial_impact_analysis.png`**: Side-by-side bar charts showing Top 10 Cities by Total Impact and Impact Per Capita.
![county_analysis](../images/county_financial_impact_analysis.png)
  * **`county_financial_impact_analysis.png`**: Side-by-side bar charts showing Top 10 Counties by Total Impact and Impact Per Capita.

### Data Files (`config.OUTPUT_DIR`)

  * **`summary_cities_impact_per_capita.csv`**: A sorted summary of financial impact and population for all matched cities.
  * **`summary_county_impact_per_capita.csv`**: A sorted summary aggregated by county.

##  Troubleshooting

  * **Missing Data**: If the script prints "Error: Could not load initial data...", check your file paths in `config.py`.
  * **Empty Plots**: If "No data remaining after processing" appears, check that the city names in your Database match the format in your Census CSV (after the cleaning rules are applied).
  * **Column Errors**: Ensure your CSV and SQL table schema match the column names defined in the `cities_visualization` function (`CITY_COL`, `IMPACT_COL`, etc.).

# # Massachusetts Financial Impact Analysis Pipeline
# 
# This script performs a complete data analysis pipeline:
# 1.  Loads financial impact data from a SQLite database (`usaspending.db`).
# 2.  Loads Massachusetts 2020 census population data from a CSV.
# 3.  Loads a JSON file for manual city name corrections.
# 4.  Cleans the city names from the financial data to standardize them.
# 5.  Merges the financial and census data.
# 6.  Calculates per-capita financial impact.
# 7.  Generates and displays a visualization of the Top 10 cities by total
#     and per-capita impact.

# %%
import os
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.ticker as ticker
import json
from typing import List, Dict
import config
import folium
import pandas as pd
import requests
import json

# %%
# --- DATA LOADING FUNCTIONS ---

def load_mappings(json_path: str) -> Dict[str, str]:
    """
    Loads a JSON file containing the city mapping dictionary.
    
    The JSON file should be a simple key:value store, 

    Args:
        json_path: The file path to the JSON mapping file.

    Returns:
        A dictionary for mapping old city names to new ones.
    """
    print(f"Loading mappings from {json_path}...")
    try:
        # Open the file and load the JSON data
        with open(json_path, 'r') as f:
            city_map_raw = json.load(f)
        
        # Standardize the keys and values (uppercase, strip) for robustness
        city_map_dict = {
            str(k).upper().strip(): str(v).upper().strip() 
            for k, v in city_map_raw.items()
        }
        return city_map_dict
        
    except FileNotFoundError:
        print(f"Error: Mapping file not found at {json_path}")
        return {} # Return an empty dict on error
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {json_path}. Check for syntax errors.")
        return {} # Return an empty dict on error

def load_data_from_db(db_path: str, query: str) -> pd.DataFrame:
    """
    Connects to a SQLite database and returns the result of a query as a DataFrame.

    Args:
        db_path: The file path to the SQLite database.
        query: The SQL query to execute.

    Returns:
        A pandas DataFrame with the query results.
    """
    print(f"Connecting to database at {db_path}...")
    try:
        # Create a connection to the SQLite database
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except sqlite3.OperationalError as e:
        # Handle cases where the query fails or the table doesn't exist
        print(f"Error loading data from {db_path}: {e}")
        return pd.DataFrame() # Return empty DataFrame on error

def load_local_csv(csv_path: str) -> pd.DataFrame:
    """
    Loads a local CSV file into a pandas DataFrame.

    Args:
        csv_path: The file path to the CSV.

    Returns:
        A pandas DataFrame with the CSV data.
    """
    print(f"Loading local CSV from {csv_path}...")
    try:
        # Read the CSV file into a DataFrame
        df = pd.read_csv(csv_path)
        return df
    except FileNotFoundError:
        # Handle cases where the file is missing
        print(f"Error: Census file not found at {csv_path}")
        return pd.DataFrame() # Return empty DataFrame on error

# %%
# --- DATA CLEANING FUNCTION ---

def clean_city_column(df: pd.DataFrame, column_name: str, manual_mapping: dict) -> pd.DataFrame:
    """
    Cleans a specified city column in a DataFrame using standardization and a manual mapping.

    This function performs several cleaning steps in a robust order:
    1.  Converts all values to uppercase.
    2.  Strips leading/trailing whitespace.
    3.  Applies a dictionary of manual corrections (e.g., 'MARSTONS MILLS' -> 'BARNSTABLE').
    4.  Applies general heuristics (e.g., removes 'CITY OF ' and ' TOWN' suffixes).
    5.  Strips whitespace again to catch any new trailing spaces.

    Args:
        df: The pandas DataFrame to modify.
        column_name: The string name of the column containing city names.
        manual_mapping: A dictionary where keys are the incorrect old values
                          and values are the correct new values.

    Returns:
        A pandas DataFrame with the cleaned city column.
    """
    if column_name not in df.columns:
        print(f"Error: Column '{column_name}' not found in DataFrame.")
        return df


    df_cleaned = df.copy()
    df_cleaned[column_name] = df_cleaned[column_name].astype(str)

    # --- Cleaning Pipeline ---
    
    # 1. Standardize: Convert to uppercase and strip whitespace
    # This ensures that 'boston', ' Boston ', and 'BOSTON' are all treated the same.
    print("Step 1/4: Standardizing to uppercase and stripping whitespace...")
    cleaned_series = df_cleaned[column_name].str.upper().str.strip()

    # 2. Apply manual corrections using the provided map
    print(f"Step 2/4: Applying {len(manual_mapping)} manual corrections...")
    cleaned_series = cleaned_series.replace(manual_mapping)

    # 3. Apply general cleaning heuristics
    # Removes common prefixes/suffixes that are not part of the official city name.
    print("Step 3/4: Applying general heuristics (removing 'CITY OF', ' TOWN')...")
    cleaned_series = (
        cleaned_series
        .str.replace('CITY OF ', '', regex=False)
        .str.replace(' TOWN', '', regex=False)
    )
    
    # 4. Final strip
    # This cleans up any trailing spaces that might have been created by the
    # removal of ' TOWN' (e.g., "AGAWAM TOWN" -> "AGAWAM ").
    print("Step 4/4: Final cleanup strip...")
    cleaned_series = cleaned_series.str.strip()
    
    # Assign the cleaned series back to the DataFrame
    df_cleaned[column_name] = cleaned_series
    
    return df_cleaned

# %%
# --- DATA ANALYSIS FUNCTIONS ---

def process_and_merge_data(
    df: pd.DataFrame, 
    census_df: pd.DataFrame, 
    city_col: str, 
    census_city_col: str,
    impact_col: str,
    population_col: str
) -> pd.DataFrame:
    """
    Aggregates financial data, merges it with census data, and calculates per-capita metrics.

    Args:
        df: DataFrame with financial data (e.g., from usaspending.db).
        census_df: DataFrame with population data.
        city_col: The name of the city column in the financial DataFrame.
        census_city_col: The name of the city column in the census DataFrame.
        impact_col: The name of the financial impact column.
        population_col: The name of the population column.

    Returns:
        A merged and processed DataFrame, ready for visualization.
    """
    print("Aggregating financial data by city...")
    # 1. Aggregate financial data by the cleaned city column
    df_agg = df.groupby(city_col)[impact_col].sum().reset_index()

    print("Merging financial data with census population data...")
    # 2. Merge with census data
    df_cities = pd.merge(
        df_agg, 
        census_df, 
        left_on=city_col, 
        right_on=census_city_col,
        how='inner' 
    )

    print("Calculating per-capita metrics...")


    df_county = df_cities.groupby('county').agg(population_county=(population_col,'sum'),financial_impact_county=(impact_col,'sum')).reset_index()

    # 3. Calculate per-capita metric(cities/counties)
    df_cities['city_impact_per_capita'] = df_cities[impact_col] / df_cities[population_col]
    df_county['county_impact_per_capita'] = df_county['financial_impact_county'] / df_county['population_county']
    
    return df_county, df_cities

def county_impact_visualizations(
    df_county: pd.DataFrame, 
    top_n: int = 10
) -> None:
    """
    Creates a side-by-side bar plot of total impact and per-capita impact.

    Args:
        df_county: The processed DataFrame from process_and_merge_data.
        top_n: The number of cities to show in the "Top N" charts.
    """
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.suptitle('Massachusetts County Financial Impact Analysis (FY 2025)', fontsize=16, fontweight='bold')

    # --- Plot 1: Total Financial Impact ---
    df_total = df_county.sort_values('financial_impact_county', ascending=False).head(top_n)
    sns.barplot(
        x='financial_impact_county', 
        y='county', 
        data=df_total, 
        ax=axes[0], 
        palette='Blues_r'
    )
    
    axes[0].set_title(f'Top {top_n} Cities by Total Financial Impact', fontsize=14)
    axes[0].set_xlabel('Total Financial Impact (USD)', fontsize=12)
    axes[0].set_ylabel('') 

    # Formatter for millions
    def millions_formatter(x, pos):
        return f'${x*1e-6:.0f}M'
    axes[0].xaxis.set_major_formatter(ticker.FuncFormatter(millions_formatter))

    # --- Plot 2: Impact Per Capita ---
    df_capita = df_county.sort_values('county_impact_per_capita', ascending=False).head(top_n)
    sns.barplot(
        x='county_impact_per_capita', 
        y='county', 
        data=df_capita, 
        ax=axes[1], 
        palette='Greens_r'
    )
    
    axes[1].set_title(f'Top {top_n} Cities by Impact Per Capita', fontsize=14)
    axes[1].set_xlabel('Impact Per Capita (USD)', fontsize=12)
    axes[1].set_ylabel('') 

    # Formatter for dollars
    def dollar_formatter(x, pos):
        return f'${x:,.0f}'
    axes[1].xaxis.set_major_formatter(ticker.FuncFormatter(dollar_formatter))

    # --- Finalize and Save ---
    plt.savefig(os.path.join(config.IMAGES_DIR, 'county_financial_impact_analysis.png'), dpi=300)
    plt.tight_layout()
    #plt.show()

def city_impact_visualizations(
    df_cities: pd.DataFrame, 
    top_n: int = 10
) -> None:
    """
    Creates a side-by-side bar plot of total impact and per-capita impact.

    Args:
        df_cities: The processed DataFrame from process_and_merge_data.
        top_n: The number of cities to show in the "Top N" charts.
    """
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.suptitle('Massachusetts City or Town Financial Impact Analysis (FY 2025)', fontsize=16, fontweight='bold')

    # --- Plot 1: Total Financial Impact ---
    df_total = df_cities.sort_values('financial_impact', ascending=False).head(top_n)
    sns.barplot(
        x='financial_impact', 
        y= 'city_or_town', 
        data=df_total, 
        ax=axes[0], 
        palette='Blues_r'
    )
    
    axes[0].set_title(f'Top {top_n} Cities by Total Financial Impact', fontsize=14)
    axes[0].set_xlabel('Total Financial Impact (USD)', fontsize=12)
    axes[0].set_ylabel('') 

    # Formatter for millions
    def millions_formatter(x, pos):
        return f'${x*1e-6:.0f}M'
    axes[0].xaxis.set_major_formatter(ticker.FuncFormatter(millions_formatter))

    # --- Plot 2: Impact Per Capita ---
    df_capita = df_cities.sort_values('city_impact_per_capita', ascending=False).head(top_n)
    sns.barplot(
        x='city_impact_per_capita', 
        y='city_or_town', 
        data=df_capita, 
        ax=axes[1], 
        palette='Greens_r'
    )
    
    axes[1].set_title(f'Top {top_n} Cities by Impact Per Capita', fontsize=14)
    axes[1].set_xlabel('Impact Per Capita (USD)', fontsize=12)
    axes[1].set_ylabel('') 

    # Formatter for dollars
    def dollar_formatter(x, pos):
        return f'${x:,.0f}'
    axes[1].xaxis.set_major_formatter(ticker.FuncFormatter(dollar_formatter))

    # --- Finalize and Save ---
    plt.savefig(os.path.join(config.IMAGES_DIR, 'city_or_town_financial_impact_analysis.png'), dpi=300)
    plt.tight_layout()
    #plt.show()


# --- MAIN PIPELINE EXECUTION ---

def cities_visualization():
    """
    Executes the full data analysis pipeline from loading to visualization.
    """
    
    # --- 1. Configuration ---
    # Define all paths and column names here 
    print("--- 1. Loading Configuration ---")
    DB_PATH = config.DB_PATH
    CENSUS_PATH = config.CENSUS_PATH
    MAPPING_PATH = config.MAPPING_JSON
    TABLE_DETAILS = config.TABLE_DETAILS

    DB_QUERY = f"""
    SELECT 
        "primary_place_of_performance_city_name", 
        "financial_impact"
    FROM {TABLE_DETAILS}
    WHERE "Fiscal year" = 2025
    """

    # Define column names 
    CITY_COL = 'primary_place_of_performance_city_name'
    IMPACT_COL = 'financial_impact'
    CENSUS_CITY_COL = 'city_or_town'
    POPULATION_COL = 'population_2020'

    
    print("--- Starting Data Analysis Pipeline ---")

    # --- 2. Load All Data ---
    print("\n--- 2. Loading All Data Sources ---")
    df = load_data_from_db(DB_PATH, DB_QUERY)
    census_df = load_local_csv(CENSUS_PATH)
    city_map = load_mappings(MAPPING_PATH)

    # Exit if any data loading failed
    if df.empty or census_df.empty or not city_map:
        print("Error: Could not load initial data or mappings. Exiting.")
        return

    print(f"Loaded {len(df)} financial records.")
    print(f"Loaded {len(census_df)} census records.")

    # --- 3. Clean Data ---
    print("\n--- 3. Cleaning City Data ---")
    df_cleaned = clean_city_column(
        df=df, 
        column_name=CITY_COL, 
        manual_mapping=city_map
    )

    # --- 4. Process & Analyze ---
    print("\n--- 4. Processing and Merging Data ---")
    df_county, df_cities = process_and_merge_data(
        df=df_cleaned,
        census_df=census_df,
        city_col=CITY_COL,
        census_city_col=CENSUS_CITY_COL,
        impact_col=IMPACT_COL,
        population_col=POPULATION_COL
    )

    if df_cities.empty:
        print("Error: No data remaining after processing and merging. Check city name alignment.")
        return
    
    print(f"Processed data for {len(df_cities)} matching cities.")
    print(f"Processed data for {len(df_county)} matching counties.")
    
    # --- 5. Visualize ---
    print("\n--- 5. Generating Visualizations ---")
    city_impact_visualizations(
        df_cities=df_cities,
        top_n=10
    )

    county_impact_visualizations(
        df_county=df_county,
        top_n=10
    )

    
    
    print("\n--- Pipeline Complete ---")

    # --- 6. Save Summary Data ---
    df_cities_summary = df_cities[['city_or_town', IMPACT_COL, POPULATION_COL, 'city_impact_per_capita']]
    summary_cities_df = df_cities_summary.sort_values(by=IMPACT_COL, ascending=False)
    summary_cities_df.to_csv(os.path.join(config.OUTPUT_DIR, "summary_cities_impact_per_capita.csv"), index=False)
    df_county.sort_values(by='financial_impact_county', ascending=False).to_csv(os.path.join(config.OUTPUT_DIR, "summary_county_impact_per_capita.csv"), index=False)


if __name__ == "__main__":
    cities_visualization()
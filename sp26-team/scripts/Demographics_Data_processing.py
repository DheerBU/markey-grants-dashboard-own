"""
Downloads and processes Census demographic data for Massachusetts cities.

This pipeline creates a standardized demographic dataset that can be used
for analyzing grant termination impacts on different communities.

Data Source: U.S. Census Bureau Decennial Census 2020
Geographic Level: Place (City/Town) level for Massachusetts

Usage:
    python Census_Data_Pipeline.py
"""

import pandas as pd
import sqlite3
import censusdata
import sys
import os
from typing import Dict, List
import config
from Cities_visual_pipeline import load_mappings

# ==============================================================================
# --- 1. GLOBAL CONFIGURATION ---
# ==============================================================================

# --- Database Configuration ---
DB_PATH = config.DB_PATH
TABLE_CENSUS_2020 = config.TABLE_CENSUS_2020
TABLE_ACS_2023 = config.TABLE_ACS_2023
TABLE_COMBINED = config.TABLE_CENSUS_COMBINED


# --- Geographic Configuration ---
MA_STATE_FIPS = config.STATE_FIPS  # Massachusetts FIPS code '25'

# --- Data Source Configuration ---
# Set to True to use DHC (Detailed Demographic and Housing Characteristics) instead of PL 94-171
# DHC provides more detailed data and uses P3 table for race and P4 table for Hispanic/Latino
# Reference: https://www.census.gov/data/tables/2023/dec/2020-census-dhc.html
USE_DHC = True  # Set to True to use DHC, False to use PL 94-171

# --- Census Variable Definitions ---
# PL 94-171 Variables (default)
CENSUS_2020_VARIABLES_PL = {
    # Total Population (P1 table)
    'P1_001N': 'total_population',
    
    # Race (P1 - Race alone)
    'P1_003N': 'white_alone',
    'P1_004N': 'black_alone',
    'P1_005N': 'american_indian_alaska_native',
    'P1_006N': 'asian_alone',
    'P1_007N': 'native_hawaiian_pacific_islander',
    'P1_008N': 'other_race_alone',
    'P1_009N': 'two_or_more_races',
    
    # Hispanic or Latino (P2 table)
    'P2_001N': 'total_pop_hispanic',
    'P2_002N': 'hispanic_or_latino',
    'P2_003N': 'not_hispanic_or_latino',
}

# DHC Variables (mapped to same column names as PL for compatibility)
# DHC uses P3 table for race data and P4 table for Hispanic/Latino data
# Reference: https://www.census.gov/data/tables/2023/dec/2020-census-dhc.html
CENSUS_2020_VARIABLES_DHC = {
    # Total Population (P1 table - same as PL)
    'P1_001N': 'total_population',
    
    # Race (P3 table - mapped to same column names as PL P1 table)
    'P3_002N': 'white_alone',      # Equivalent to PL P1_003N
    'P3_003N': 'black_alone',      # Equivalent to PL P1_004N
    'P3_004N': 'american_indian_alaska_native',  # Equivalent to PL P1_005N
    'P3_005N': 'asian_alone',      # Equivalent to PL P1_006N
    'P3_006N': 'native_hawaiian_pacific_islander',  # Equivalent to PL P1_007N
    'P3_007N': 'other_race_alone', # Equivalent to PL P1_008N
    'P3_008N': 'two_or_more_races', # Equivalent to PL P1_009N
    
    # Hispanic or Latino (P4 table - mapped to same column names as PL P2 table)
    # Reference: https://www.census.gov/data/tables/2023/dec/2020-census-dhc.html#accordion-0c809bf553-item-c27914794a
    # P4_001N: Total
    # P4_002N: Not Hispanic or Latino
    # P4_003N: Hispanic or Latino
    'P4_001N': 'total_pop_hispanic',      # Equivalent to PL P2_001N (Total Population for Hispanic/Latino)
    'P4_003N': 'hispanic_or_latino',      # Equivalent to PL P2_002N (Hispanic or Latino)
    'P4_002N': 'not_hispanic_or_latino',  # Equivalent to PL P2_003N (Not Hispanic or Latino)
}

# Select variables based on data source
CENSUS_2020_VARIABLES = CENSUS_2020_VARIABLES_DHC if USE_DHC else CENSUS_2020_VARIABLES_PL

# ACS 5-Year (for income data - 2023 is latest available)
ACS_2023_VARIABLES = {
    'B19013_001E': 'median_household_income',
    'B19301_001E': 'per_capita_income',
    'B17001_002E': 'poverty_count',
    'B17001_001E': 'poverty_universe',
}

# --- City Name Mapping Configuration ---
# Mapping: neighborhood/CDP → real municipality
# This maps Census place names (which may include neighborhoods/CDPs) to actual municipalities
# for better matching with USAspending data
CITY_NAME_MANUAL_MAP = load_mappings(config.MAPPING_JSON)
    

# ==============================================================================
# --- 2. PIPELINE FUNCTIONS ---
# ==============================================================================

def download_census_decennial(year: int, variables: Dict[str, str], geographic_level: str = 'place') -> pd.DataFrame:
    """
    Download Decennial Census data for Massachusetts places or county subdivisions.
    
    Args:
        year: Census year (2010 or 2020)
        variables: Dictionary mapping Census variable codes to readable names
        geographic_level: 'place' for Cities/CDPs or 'county subdivision' for Towns
    
    Returns:
        DataFrame with census data indexed by FIPS code
    """
    level_name = "places (cities/CDPs)" if geographic_level == 'place' else "county subdivisions (towns)"
    print(f"\n--- Downloading {year} Decennial Census data ---")
    print(f"Variables: {len(variables)} demographic indicators")
    print(f"Geographic level: Massachusetts {level_name}")
    
    try:
        # Download data using censusdata library
        # For 2020: use 'dec/pl' (PL 94-171) or 'dec/dhc' (DHC) based on configuration
        # For 2010: use 'sf1' (Summary File 1)
        if year == 2020:
            if USE_DHC:
                source = 'dec/dhc'  # 2020 Decennial - DHC (Detailed Demographic and Housing Characteristics)
            else:
                source = 'dec/pl'   # 2020 Decennial - PL 94-171 Redistricting Data
        else:
            source = 'sf1'     # 2010 Decennial - Summary File 1
        
        # Determine geographic level parameter
        if geographic_level == 'place':
            geo_param = [('state', MA_STATE_FIPS), ('place', '*')]
            fips_index = 1  # place_fips is at index 1 in params
        else:
            geo_param = [('state', MA_STATE_FIPS), ('county subdivision', '*')]
            fips_index = 2  # county subdivision FIPS is at index 2
        
        census_df = censusdata.download(
            source,
            year,
            censusdata.censusgeo(geo_param),
            list(variables.keys())
        )
        
        print(f"Downloaded data for {len(census_df)} {geographic_level}s")
        
        # Rename columns to readable names
        census_df.columns = [variables[col] for col in census_df.columns]
        
        # Extract FIPS code and name from index
        census_df['place_fips'] = census_df.index.map(lambda x: x.params()[fips_index][1])
        census_df['place_name'] = census_df.index.map(lambda x: x.name.split(',')[0])
        
        # Add geographic level identifier
        census_df['geographic_level'] = geographic_level
        
        # Reset index to make place_fips a regular column
        census_df = census_df.reset_index(drop=True)
        
        # Add census year column
        census_df['census_year'] = year
        
        print(f"Extracted identifiers")
        print(f"  Sample {geographic_level}s: {census_df['place_name'].head(3).tolist()}")
        
        return census_df
        
    except Exception as e:
        print(f"Error downloading {year} census data: {e}", file=sys.stderr)
        raise e


def download_acs_data(year: int, variables: Dict[str, str], geographic_level: str = 'place') -> pd.DataFrame:
    """
    Download American Community Survey (ACS) 5-year data for Massachusetts places or county subdivisions.
    Used for income and poverty data not available in Decennial Census.
    
    Args:
        year: ACS year (e.g., 2023 for 2019-2023 5-year estimates)
        variables: Dictionary mapping ACS variable codes to readable names
        geographic_level: 'place' for Cities/CDPs or 'county subdivision' for Towns
    
    Returns:
        DataFrame with ACS data indexed by FIPS code
    """
    level_name = "places (cities/CDPs)" if geographic_level == 'place' else "county subdivisions (towns)"
    print(f"\n--- Downloading ACS {year} 5-Year Estimates ({level_name}) ---")
    print(f"Variables: Income and poverty indicators")
    
    try:
        # Determine geographic level parameter
        if geographic_level == 'place':
            geo_param = [('state', MA_STATE_FIPS), ('place', '*')]
            fips_index = 1
        else:
            geo_param = [('state', MA_STATE_FIPS), ('county subdivision', '*')]
            fips_index = 2
        
        acs_df = censusdata.download(
            'acs5',
            year,
            censusdata.censusgeo(geo_param),
            list(variables.keys())
        )
        
        print(f"Downloaded ACS data for {len(acs_df)} {geographic_level}s")
        
        # Rename columns
        acs_df.columns = [variables[col] for col in acs_df.columns]
        
        # Extract identifiers
        acs_df['place_fips'] = acs_df.index.map(lambda x: x.params()[fips_index][1])
        acs_df['place_name'] = acs_df.index.map(lambda x: x.name.split(',')[0])
        acs_df['geographic_level'] = geographic_level
        acs_df = acs_df.reset_index(drop=True)
        acs_df['acs_year'] = year
        
        # Calculate poverty rate (handle division by zero)
        acs_df['poverty_rate'] = (
            acs_df['poverty_count'] / acs_df['poverty_universe'].replace(0, pd.NA) * 100
        ).round(2)
        acs_df['poverty_rate'] = acs_df['poverty_rate'].fillna(0)
        
        # Filter out places with invalid income data (-666666666 is Census API's missing data indicator)
        invalid_income_mask = (acs_df['median_household_income'] == -666666666) | (acs_df['median_household_income'] <= 0)
        invalid_count = invalid_income_mask.sum()
        if invalid_count > 0:
            print(f"Filtering out {invalid_count} places with invalid income data")
            invalid_places = acs_df[invalid_income_mask]['place_name'].tolist()
            print(f"  Removed places: {', '.join(invalid_places[:10])}{'...' if len(invalid_places) > 10 else ''}")
            acs_df = acs_df[~invalid_income_mask].copy()
            print(f"  Remaining places: {len(acs_df)}")
        
        print(f"Calculated derived metrics (poverty rate)")
        
        return acs_df
        
    except Exception as e:
        print(f"Error downloading ACS data: {e}", file=sys.stderr)
        raise e


def clean_and_map_city_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and map city names for better matching with USAspending data.
    
    Steps:
    1. Remove Census suffixes (CDP, CITY, TOWN)
    2. Apply manual mapping for neighborhoods/CDPs to municipalities
    3. Create standardized fields for matching
    
    Args:
        df: DataFrame with place_name column
    
    Returns:
        DataFrame with additional cleaned city name columns:
        - city_clean: Uppercase, stripped version for matching
    """
    print("\n--- Cleaning and mapping city names ---")
    target_col = 'place_name'

    # Validate input
    if target_col not in df.columns:
        raise ValueError("DataFrame must contain 'place_name' column")
    
    # Create a copy to avoid modifying original
    df = df.copy()

    # --- Step 1: Basic String Cleaning ---
    # Convert to string, uppercase, and remove leading/trailing spaces
    print("  -> Standardizing strings...")
    clean_series = df[target_col].fillna('').astype(str).str.upper().str.strip()
    
    # --- Step 2: Remove Common Suffixes (Vectorized Regex) ---
    # Matches space followed by "TOWN CITY", "CITY", "TOWN", or "CDP" at the end of the string
    # Example: "BOSTON CITY" -> "BOSTON", "BARNSTABLE TOWN" -> "BARNSTABLE"
    suffix_pattern = r'\s+(?:TOWN\s+CITY|CITY|TOWN|CDP)\s*$'
    
    clean_series = clean_series.str.replace(
        suffix_pattern, 
        '', 
        regex=True
    )
    
    # Step 3: Apply manual mapping
    # Map neighborhoods/CDPs to their parent municipalities
    # replace() will replace matching keys with values, keep original for non-matches
    
    clean_series = clean_series.replace(CITY_NAME_MANUAL_MAP)
    df['city_clean'] = clean_series
    unique_count = df['city_clean'].nunique()
    print(f"  -> Cleaned. Total unique municipalities: {unique_count}")

    return df


def calculate_derived_demographics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate derived demographic metrics from raw census data.
    
    Calculated metrics:
    - people_of_color_pct: Percentage of non-white population
    - white_pct, black_pct, asian_pct, hispanic_pct: Individual race percentages
    
    Args:
        df: DataFrame with raw census counts
    
    Returns:
        DataFrame with additional calculated percentage columns
    """
    print("\n--- Calculating derived demographic metrics ---")
    
    # Calculate percentages for each racial/ethnic group
    if 'total_population' in df.columns and df['total_population'].sum() > 0:
        
        # Individual race percentages (handle division by zero)
        # Replace 0 with pd.NA to avoid division by zero, then fill with 0
        total_pop_safe = df['total_population'].replace(0, pd.NA)
        df['white_pct'] = (df['white_alone'] / total_pop_safe * 100).round(2).fillna(0)
        df['black_pct'] = (df['black_alone'] / total_pop_safe * 100).round(2).fillna(0)
        df['asian_pct'] = (df['asian_alone'] / total_pop_safe * 100).round(2).fillna(0)
        
        # Hispanic percentage (ethnicity, separate from race)
        if 'hispanic_or_latino' in df.columns and 'total_pop_hispanic' in df.columns:
            total_hisp_safe = df['total_pop_hispanic'].replace(0, pd.NA)
            df['hispanic_pct'] = (df['hispanic_or_latino'] / total_hisp_safe * 100).round(2).fillna(0)
        
        # People of Color = Total - White alone
        df['people_of_color'] = df['total_population'] - df['white_alone']
        df['people_of_color_pct'] = (df['people_of_color'] / total_pop_safe * 100).round(2).fillna(0)
        
        print(f"Calculated percentage metrics")
        print(f"  Average POC percentage: {df['people_of_color_pct'].mean():.1f}%")
        print(f"  Range: {df['people_of_color_pct'].min():.1f}% - {df['people_of_color_pct'].max():.1f}%")
    
    return df


def save_to_database(df: pd.DataFrame, table_name: str, db_path: str, if_exists: str = 'replace'):
    """
    Save DataFrame to SQLite database.
    
    Args:
        df: DataFrame to save
        table_name: Name of the table in database
        db_path: Path to SQLite database file
        if_exists: How to behave if table exists ('replace', 'append', 'fail')
    """
    print(f"\n--- Saving data to database ---")
    print(f"  Database: {db_path}")
    print(f"  Table: {table_name}")
    print(f"  Rows: {len(df):,}")
    
    try:
        with sqlite3.connect(db_path) as conn:
            df.to_sql(table_name, conn, if_exists=if_exists, index=False)
            
            # Create index on place_fips for fast lookups
            cursor = conn.cursor()
            cursor.execute(f'''
                CREATE INDEX IF NOT EXISTS idx_{table_name}_place_fips 
                ON {table_name}(place_fips)
            ''')
            cursor.execute(f'''
                CREATE INDEX IF NOT EXISTS idx_{table_name}_place_name 
                ON {table_name}(place_name)
            ''')
            
        print(f"Data saved successfully")
        print(f"Created indexes on place_fips and place_name")
        
    except Exception as e:
        print(f"Error saving to database: {e}", file=sys.stderr)
        raise e


def create_combined_dataset(db_path: str):
    """
    Combine 2020 Census and ACS data into a unified table.
    This is the primary table that analysis scripts should use.
    
    Creates: census_combined_ma_places table with all demographic indicators
    Includes cleaned city names for matching with USAspending data.
    Filters out places that don't match with USAspending data (no grants).
    
    Args:
        db_path: Path to census database
        DB_PATH: Path to USAspending database (for filtering unmatched places)
    """
    print(f"\n--- Creating combined demographic dataset ---")
    
    try:
        # First, get list of USAspending cities for filtering
        print("  Loading USAspending city names for filtering...")

        try:
            with sqlite3.connect(DB_PATH) as conn_usa:
                usa_cities = pd.read_sql(f"""
                SELECT DISTINCT recipient_city_name 
                FROM project_lean_data 
                WHERE recipient_state_code = 'MA' 
                AND recipient_city_name IS NOT NULL
                AND recipient_city_name != ''
            """, conn_usa) 
            
            # Clean USAspending city names (apply same mapping as pipeline)
            usa_cities['city_clean_temp'] = usa_cities['recipient_city_name'].str.upper().str.strip()
            usa_cities['city_clean'] = usa_cities['city_clean_temp'].replace(CITY_NAME_MANUAL_MAP)
            usa_cities['city_clean'] = usa_cities.apply(
                lambda row: row['city_clean'] if row['city_clean_temp'] in CITY_NAME_MANUAL_MAP 
                else row['city_clean_temp'], 
                axis=1
            )
            usa_city_clean_list = usa_cities['city_clean'].unique().tolist()
            print(f"  Found {len(usa_city_clean_list)} unique USAspending cities")
        except Exception as e:
            print(f"  Warning: Could not load USAspending data: {e}")
            print("  Will not filter unmatched places")
            usa_city_clean_list = []
        
        with sqlite3.connect(db_path) as conn:
            # Use 2020 census as base
            # Filter out places with invalid income data (-666666666 is Census API's missing data indicator)
            # Also filter out places that don't match with USAspending (no grants)
            # Use city_clean for matching since we now have mixed geographic levels
            # Priority: match by city_clean, fallback to place_fips if available
            base_query = f"""
            SELECT 
                c20.place_fips,
                c20.place_name,
                c20.city_clean,
                c20.geographic_level,
                c20.total_population as population_2020,
                c20.white_alone,
                c20.black_alone,
                c20.asian_alone,
                c20.hispanic_or_latino,
                c20.people_of_color,
                c20.white_pct,
                c20.black_pct,
                c20.asian_pct,
                c20.hispanic_pct,
                c20.people_of_color_pct,
                acs.median_household_income,
                acs.per_capita_income,
                acs.poverty_rate
            FROM {TABLE_CENSUS_2020} c20
            LEFT JOIN {TABLE_ACS_2023} acs
                ON c20.city_clean = acs.city_clean
            WHERE (acs.median_household_income IS NULL 
                   OR (acs.median_household_income > 0 
                       AND acs.median_household_income != -666666666))
                   AND c20.city_clean IN (SELECT city_clean FROM {TABLE_ACS_2023})
            """
            
            # If we have USAspending city list, filter unmatched places
            if usa_city_clean_list:
                # Create temporary table first
                temp_df = pd.read_sql(base_query, conn)
                print(f"  Before filtering: {len(temp_df)} places")
                
                # Filter to only include places that match USAspending
                matched_df = temp_df[temp_df['city_clean'].isin(usa_city_clean_list)]
                print(f"  After filtering unmatched: {len(matched_df)} places")
                print(f"  Removed {len(temp_df) - len(matched_df)} unmatched places")
                
                # Drop old combined table and create new one
                conn.execute(f"DROP TABLE IF EXISTS {TABLE_COMBINED}")
                matched_df.to_sql(TABLE_COMBINED, conn, index=False, if_exists='replace')
            else:
                # No filtering, use original query
                query = f"""
                CREATE TABLE IF NOT EXISTS {TABLE_COMBINED} AS
                {base_query}
                """
                conn.execute(f"DROP TABLE IF EXISTS {TABLE_COMBINED}")
                conn.execute(query)
            
            # Create indexes for fast lookups
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_combined_fips ON {TABLE_COMBINED}(place_fips)")
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_combined_name ON {TABLE_COMBINED}(place_name)")
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_combined_city_clean ON {TABLE_COMBINED}(city_clean)")
            
            # Get row count
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {TABLE_COMBINED}")
            count = cursor.fetchone()[0]
            
            print(f"Combined table created: {count} places")
            print(f"Table name: {TABLE_COMBINED}")
            print(f"Columns include: place_name, city_clean (for matching)")
            
    except Exception as e:
        print(f"Error creating combined dataset: {e}", file=sys.stderr)
        raise e


# ==============================================================================
# --- 3. MAIN PIPELINE EXECUTION ---
# ==============================================================================

def Census_Data_Pipeline():
    """
    Main pipeline function that orchestrates the entire Census data download and processing.
    
    Steps:
        1. Download 2020 Decennial Census data
        2. Download ACS 2023 5-year estimates (income/poverty)
        3. Calculate derived demographic metrics
        4. Save all data to SQLite database
        5. Create combined table for easy analysis
    
    Output:
        SQLite database: census_data_ma.db
        Tables:
            - census_2020_ma_places: 2020 Census data
            - census_acs_2023_ma_places: ACS income/poverty data
            - census_combined_ma_places: Combined dataset (USE THIS FOR ANALYSIS)
    """
    print("=" * 80)
    print("CENSUS DATA PIPELINE - MASSACHUSETTS PLACES")
    print("=" * 80)
    print(f"Database output: {DB_PATH}")
    print(f"Geographic scope: Massachusetts cities and towns")
    print(f"Data sources: Decennial Census 2020; ACS 2023 5-Year")
    print("=" * 80)
    
    try:
        # Step 1: Download 2020 Census - Hybrid Strategy
        print("\n" + "=" * 80)
        print("STEP 1: Download 2020 Decennial Census Data (Hybrid: Place + County Subdivision)")
        print("=" * 80)
        
        # Download Place level (Cities and CDPs) - Priority
        print("\n--- Downloading Place level (Cities/CDPs) ---")
        df_2020_place = download_census_decennial(2020, CENSUS_2020_VARIABLES, geographic_level='place')
        df_2020_place = clean_and_map_city_names(df_2020_place)
        df_2020_place = calculate_derived_demographics(df_2020_place)
        
        # Download County Subdivision level (Towns) - Supplement
        print("\n--- Downloading County Subdivision level (Towns) ---")
        df_2020_subdivision = download_census_decennial(2020, CENSUS_2020_VARIABLES, geographic_level='county subdivision')
        df_2020_subdivision = clean_and_map_city_names(df_2020_subdivision)
        df_2020_subdivision = calculate_derived_demographics(df_2020_subdivision)
        
        # Merge: Priority to Place, supplement with County Subdivision
        print("\n--- Merging Place and County Subdivision data ---")
        # Get cities that exist in Place level
        place_cities = set(df_2020_place['city_clean'].unique())
        
        # Filter County Subdivision to only include cities NOT in Place level
        df_2020_subdivision_filtered = df_2020_subdivision[
            ~df_2020_subdivision['city_clean'].isin(place_cities)
        ].copy()
        
        print(f"  Place level: {len(df_2020_place)} areas")
        print(f"  County Subdivision (supplement): {len(df_2020_subdivision_filtered)} additional areas")
        print(f"  Total: {len(df_2020_place) + len(df_2020_subdivision_filtered)} areas")
        
        # Combine both levels
        df_2020 = pd.concat([df_2020_place, df_2020_subdivision_filtered], ignore_index=True)
        
        save_to_database(df_2020, TABLE_CENSUS_2020, DB_PATH)
        
        # Step 2: Download ACS data (for income/poverty) - Hybrid Strategy
        print("\n" + "=" * 80)
        print("STEP 2: Download ACS 2023 5-Year Estimates (Hybrid: Place + County Subdivision)")
        print("=" * 80)
        
        # Download Place level ACS
        print("\n--- Downloading ACS Place level (Cities/CDPs) ---")
        df_acs_place = download_acs_data(2023, ACS_2023_VARIABLES, geographic_level='place')
        df_acs_place = clean_and_map_city_names(df_acs_place)
        
        # Try to download County Subdivision level ACS (may not be available)
        print("\n--- Downloading ACS County Subdivision level (Towns) ---")
        try:
            df_acs_subdivision = download_acs_data(2023, ACS_2023_VARIABLES, geographic_level='county subdivision')
            df_acs_subdivision = clean_and_map_city_names(df_acs_subdivision)
            
            # Merge ACS: Priority to Place, supplement with County Subdivision
            print("\n--- Merging ACS Place and County Subdivision data ---")
            acs_place_cities = set(df_acs_place['city_clean'].unique())
            df_acs_subdivision_filtered = df_acs_subdivision[
                ~df_acs_subdivision['city_clean'].isin(acs_place_cities)
            ].copy()
            
            print(f"  ACS Place level: {len(df_acs_place)} areas")
            print(f"  ACS County Subdivision (supplement): {len(df_acs_subdivision_filtered)} additional areas")
            
            df_acs = pd.concat([df_acs_place, df_acs_subdivision_filtered], ignore_index=True)
        except Exception as e:
            print(f"  Warning: ACS County Subdivision not available: {e}")
            print("  Using Place level only for ACS data")
            df_acs = df_acs_place
        
        save_to_database(df_acs, TABLE_ACS_2023, DB_PATH)
        
        # Step 3: Create combined dataset
        print("\n" + "=" * 80)
        print("STEP 3: Create Combined Demographic Dataset")
        print("=" * 80)
        create_combined_dataset(DB_PATH)
        
        # Success message
        print("\n" + "=" * 80)
        print("CENSUS DATA PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 80)
        print(f"\nOutput database: {DB_PATH}")
        print(f"\nMain table for analysis: {TABLE_COMBINED}")
        print("\nKey columns for matching:")
        print("  - place_name: Original Census place name")
        print("  - city_clean: Uppercase, stripped version for matching with USAspending")
        print("=" * 80)
        
    except Exception as e:
        print("\n" + "=" * 80, file=sys.stderr)
        print("CENSUS DATA PIPELINE FAILED", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


# ==============================================================================
# --- 4. EXECUTION ---
# ==============================================================================

if __name__ == "__main__":
    Census_Data_Pipeline()



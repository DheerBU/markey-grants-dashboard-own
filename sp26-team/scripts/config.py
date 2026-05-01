# config.py
# Global configuration file for managing paths, dates, and database settings

import os

# === 1. Path Configuration ===
# Base directory paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, 'data')
IMAGES_DIR = os.path.join(BASE_DIR, 'images')

# Sub-directories
RAW_DIR = os.path.join(DATA_DIR, '01_raw')
INTERMEDIATE_DIR = os.path.join(DATA_DIR, '02_intermediate')
EXTERNAL_DIR = os.path.join(DATA_DIR, '03_primary')
OUTPUT_DIR = os.path.join(DATA_DIR, '04_output')
for d in [RAW_DIR, INTERMEDIATE_DIR, EXTERNAL_DIR, OUTPUT_DIR]:
    os.makedirs(d, exist_ok=True)

# Database paths
DB_NAME = 'usaspending.db'
DB_PATH = os.path.join(INTERMEDIATE_DIR, DB_NAME)

# Input file paths (CSV/JSON)

# Date range settings - Changing this affects all analysis scripts
START_DATE = '2020-01-01'
END_DATE = '2025-12-31'
START_YEAR = '2020'
END_YEAR = '2025'

# CSV files
CSV_TRANSACTIONS = os.path.join(RAW_DIR, f'transactions_{START_YEAR}-{END_YEAR}.csv')
CSV_PRIME_AWARD = os.path.join(RAW_DIR, 'Assistance_PrimeAwardSummaries_2025-10-23_H01M06S07_1.csv') # Assumed filename, please update based on actual file
MAPPING_JSON = os.path.join(EXTERNAL_DIR, 'city_mapping.json')
CENSUS_PATH = os.path.join(EXTERNAL_DIR, 'population_2020.csv')

# === 2. Analysis Parameters ===

# Target State (FIPS Code)
STATE_FIPS = '25' # Massachusetts
STATE = "MA" # 2-letter code for API usage

# Census API Configuration
# Set to True to use DHC (Detailed Demographic and Housing Characteristics)
# DHC provides more detailed data and uses P3 table for race and P4 table for Hispanic/Latino
USE_DHC = True

# === 3. Database Table Names ===
# Financial Data Tables
TABLE_TRANSACTIONS = 'temp_aggregated_transactions'
TABLE_LEAN_DATA = 'project_lean_data'
TABLE_SUMMARY = 'financial_impact_summary'
TABLE_DETAILS = 'financial_impact_details'

# Census Data Tables
TABLE_CENSUS_2020 = 'census_2020_ma_places'      # Raw Census data
TABLE_ACS_2023 = 'census_acs_2023_ma_places'     # ACS data (Reserved/Placeholder)
TABLE_CENSUS_COMBINED = 'census_combined_ma_places' # Final combined table
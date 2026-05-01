"""
Census Data Quality Check
Verify data cleanliness and matching with USAspending data
"""

import sqlite3
import pandas as pd

print("="*80)
print("CENSUS DATA QUALITY CHECK")
print("="*80)

# Load Census data
conn_census = sqlite3.connect('census_data_ma.db')
census_df = pd.read_sql('SELECT * FROM census_combined_ma_places', conn_census)
conn_census.close()

print(f"\nTotal Census records: {len(census_df)}")

# ==============================================================================
# CHECK 1: Missing Values
# ==============================================================================

print("\n" + "="*80)
print("CHECK 1: MISSING VALUES")
print("="*80)

missing = census_df.isnull().sum()
if missing.sum() == 0:
    print("PASS: No missing values")
else:
    print("WARNING: Missing values found:")
    print(missing[missing > 0])

# ==============================================================================
# CHECK 2: Invalid Data
# ==============================================================================

print("\n" + "="*80)
print("CHECK 2: INVALID DATA")
print("="*80)

# Invalid income (Census uses -666666666 for missing)
invalid_income = census_df[
    (census_df['median_household_income'] <= 0) | 
    (census_df['median_household_income'] >= 500000)
]

print(f"\nInvalid income data: {len(invalid_income)} places")
if len(invalid_income) > 0:
    print("Places with invalid income:")
    print(invalid_income[['place_name', 'population_2020', 'median_household_income']])
    print("\nRECOMMENDATION: Filter these out in analysis or impute median income")

# Invalid population
invalid_pop = census_df[census_df['population_2020'] <= 0]
if len(invalid_pop) == 0:
    print("\nPASS: All places have valid population")
else:
    print(f"\nWARNING: {len(invalid_pop)} places with invalid population")

# ==============================================================================
# CHECK 3: Place Name Consistency
# ==============================================================================

print("\n" + "="*80)
print("CHECK 3: PLACE NAME CONSISTENCY")
print("="*80)

# Check name formats
cdp_count = census_df['place_name'].str.contains('CDP', na=False).sum()
city_count = census_df['place_name'].str.contains('city', na=False).sum()
town_count = census_df['place_name'].str.contains('Town', na=False).sum()

print(f"\nPlace name formats:")
print(f"  CDP (Census Designated Place): {cdp_count}")
print(f"  city: {city_count}")
print(f"  Town: {town_count}")
print(f"\nWARNING: Inconsistent naming (CDP, city, Town suffixes)")
print("RECOMMENDATION: Clean place names by removing suffixes for matching")

# ==============================================================================
# CHECK 4: Matching with USAspending Data
# ==============================================================================

print("\n" + "="*80)
print("CHECK 4: MATCHING WITH USASPENDING DATA")
print("="*80)

# Load USAspending cities
conn_usa = sqlite3.connect('usaspending.db')
usa_cities = pd.read_sql("""
    SELECT DISTINCT recipient_city_name 
    FROM project_lean_data 
    WHERE recipient_state_code = 'MA' 
      AND recipient_city_name IS NOT NULL
      AND recipient_city_name != ''
""", conn_usa)
conn_usa.close()

print(f"\nUSAspending unique cities: {len(usa_cities)}")

# Clean USAspending city names for matching (same as pipeline)
# Apply manual mapping from Census_Data_Pipeline.py
from Census_Data_Pipeline import CITY_NAME_MANUAL_MAP

usa_cities['city_clean_temp'] = usa_cities['recipient_city_name'].str.upper().str.strip()
# Apply manual mapping to USAspending cities too
usa_cities['city_clean'] = usa_cities['city_clean_temp'].replace(CITY_NAME_MANUAL_MAP)
# If no mapping exists, use original cleaned name
usa_cities['city_clean'] = usa_cities.apply(
    lambda row: row['city_clean'] if row['city_clean_temp'] in CITY_NAME_MANUAL_MAP 
    else row['city_clean_temp'], 
    axis=1
)
usa_cities = usa_cities.drop(columns=['city_clean_temp'])

# Use the city_clean field from census database (already cleaned and mapped)
# This field includes manual mapping for neighborhoods/CDPs
print(f"\nCensus places with city_clean field: {census_df['city_clean'].notna().sum()}")
print(f"Unique census cities (after mapping): {census_df['city_clean'].nunique()}")

# Match using city_clean field
matched = usa_cities.merge(
    census_df[['city_clean', 'place_name', 'city_or_town', 'population_2020', 
               'people_of_color_pct', 'median_household_income']].drop_duplicates(subset=['city_clean']),
    on='city_clean', 
    how='inner'
)

print(f"\nSuccessfully matched: {len(matched)} cities")
print(f"Match rate: {len(matched)/len(usa_cities)*100:.1f}%")

# Unmatched USAspending cities
unmatched_usa = usa_cities[~usa_cities['city_clean'].isin(census_df['city_clean'])]
print(f"\nUnmatched USAspending cities: {len(unmatched_usa)}")
if len(unmatched_usa) > 0:
    print("\nTop 30 unmatched USAspending cities:")
    for idx, city in enumerate(unmatched_usa['recipient_city_name'].head(30), 1):
        print(f"  {idx:2d}. {city}")

# Unmatched Census cities (cities in Census but not in USAspending)
unmatched_census = census_df[~census_df['city_clean'].isin(usa_cities['city_clean'])]
print(f"\nUnmatched Census cities: {len(unmatched_census)}")
if len(unmatched_census) > 0:
    print("\nTop 30 unmatched Census cities:")
    for idx, row in unmatched_census[['place_name', 'city_or_town', 'city_clean']].head(30).iterrows():
        print(f"  {idx:2d}. {row['place_name']} -> {row['city_or_town']} ({row['city_clean']})")

# Match statistics by grant volume
print("\n" + "-"*80)
print("MATCHING STATISTICS BY GRANT VOLUME")
print("-"*80)

# Get grant counts per city from USAspending
conn_usa = sqlite3.connect('usaspending.db')
grant_counts = pd.read_sql("""
    SELECT 
        recipient_city_name,
        COUNT(*) as grant_count,
        SUM(total_obligated_amount) as total_obligated
    FROM project_lean_data 
    WHERE recipient_state_code = 'MA' 
      AND recipient_city_name IS NOT NULL
      AND recipient_city_name != ''
    GROUP BY recipient_city_name
    ORDER BY grant_count DESC
""", conn_usa)
conn_usa.close()

grant_counts['city_clean_temp'] = grant_counts['recipient_city_name'].str.upper().str.strip()
grant_counts['city_clean'] = grant_counts['city_clean_temp'].replace(CITY_NAME_MANUAL_MAP)
grant_counts['city_clean'] = grant_counts.apply(
    lambda row: row['city_clean'] if row['city_clean_temp'] in CITY_NAME_MANUAL_MAP 
    else row['city_clean_temp'], 
    axis=1
)
grant_counts = grant_counts.drop(columns=['city_clean_temp'])

# Check matching for top cities by grant count
top_cities = grant_counts.head(20)
top_matched = top_cities.merge(
    census_df[['city_clean']].drop_duplicates(),
    on='city_clean',
    how='inner'
)

print(f"\nTop 20 cities by grant count:")
print(f"  Total grants: {top_cities['grant_count'].sum():,}")
print(f"  Matched cities: {len(top_matched)}/{len(top_cities)} ({len(top_matched)/len(top_cities)*100:.1f}%)")
print(f"  Matched grants: {top_matched['grant_count'].sum():,} ({top_matched['grant_count'].sum()/top_cities['grant_count'].sum()*100:.1f}% of top 20)")

if len(top_cities) > len(top_matched):
    unmatched_top = top_cities[~top_cities['city_clean'].isin(census_df['city_clean'])]
    print(f"\n  Unmatched top cities (by grant count):")
    for idx, row in unmatched_top.iterrows():
        print(f"    - {row['recipient_city_name']} ({row['grant_count']:,} grants, ${row['total_obligated']:,.0f} obligated)")

# ==============================================================================
# CHECK 5: Data Range Validation
# ==============================================================================

print("\n" + "="*80)
print("CHECK 5: DATA RANGE VALIDATION")
print("="*80)

print(f"\nPopulation range:")
print(f"  Min: {census_df['population_2020'].min():,}")
print(f"  Max: {census_df['population_2020'].max():,}")
print(f"  Mean: {census_df['population_2020'].mean():,.0f}")

print(f"\nMedian income range (excluding invalid):")
valid_income = census_df[census_df['median_household_income'] > 0]
print(f"  Min: ${valid_income['median_household_income'].min():,.0f}")
print(f"  Max: ${valid_income['median_household_income'].max():,.0f}")
print(f"  Mean: ${valid_income['median_household_income'].mean():,.0f}")

print(f"\nPOC percentage range:")
print(f"  Min: {census_df['people_of_color_pct'].min():.1f}%")
print(f"  Max: {census_df['people_of_color_pct'].max():.1f}%")
print(f"  Mean: {census_df['people_of_color_pct'].mean():.1f}%")

# ==============================================================================
# SUMMARY
# ==============================================================================

print("\n" + "="*80)
print("SUMMARY & RECOMMENDATIONS")
print("="*80)

issues_found = []

if missing.sum() > 0:
    issues_found.append("Missing values detected")

if len(invalid_income) > 0:
    issues_found.append(f"{len(invalid_income)} places with invalid/missing income data")

if cdp_count + city_count + town_count > 0:
    issues_found.append("Inconsistent place name formats (CDP, city, Town suffixes)")

match_rate = len(matched)/len(usa_cities)*100
if match_rate < 90:
    issues_found.append(f"Low match rate with USAspending ({match_rate:.1f}%)")
else:
    # Avoid Unicode symbols (like checkmarks) to prevent encoding errors on Windows consoles
    print(f"\nGood match rate with USAspending ({match_rate:.1f}%)")

if len(issues_found) > 0:
    print("\nISSUES FOUND:")
    for i, issue in enumerate(issues_found, 1):
        print(f"  {i}. {issue}")
    
    print("\nREQUIRED CLEANING ACTIONS:")
    print("  1. Remove suffixes from place_name (CDP, city, Town) for consistent matching")
    print("  2. Filter out or handle 15 places with invalid income data")
    print("  3. Document data quality limitations in analysis")
    
    print("\nSTATUS: NEEDS CLEANING")
else:
    print("\nSTATUS: DATA IS CLEAN")

print("="*80)






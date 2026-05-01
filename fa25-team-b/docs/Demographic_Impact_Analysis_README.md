# Federal Grant Cancellation Tracking - Massachusetts

Analysis of federal grant terminations and their demographic impact in Massachusetts.

## Research Question

Are federal grant terminations in Massachusetts disproportionately harming:
1. Lower-income communities?
2. Communities of color?

## Quick Start

### Prerequisites
```bash
pip install pandas numpy scipy matplotlib seaborn censusdata sqlalchemy geopandas folium
```

### Setup & Run

**Step 1: Create USAspending Database**
```bash
python Database_Pipeline.py
```
*Note: Requires `transactions_full.csv` and `Assistance_PrimeAwardSummaries_*.csv`*

**Step 2: Create Census Database**
```bash
python Census_Data_Pipeline.py
```
*Downloads demographic data from Census API (takes 3-5 minutes)*

**Step 3: Run Analysis**
```bash
jupyter notebook demographic_impact_analysis.ipynb
```
*Run all cells to complete the demographic impact analysis*

## Project Structure

### Core Pipelines
- `Database_Pipeline.py` - Creates USAspending database from CSV files
- `Census_Data_Pipeline.py` - Downloads and processes Census demographic data

### Analysis Notebooks
- `demographic_impact_analysis.ipynb` - Main demographic impact analysis
- `Processing_analysis_From_Database.ipynb` - Grant classification (Cancelled/Rescinded/Healthy)
- `explore_usaspending_database.ipynb` - Database exploration tool

### Visualization Scripts
- `ma_real_map_analysis.py` - Interactive maps showing income distribution and grant impact
- `communities_of_color_maps.py` - Interactive maps for communities of color analysis

## Data Sources

- **USAspending.gov** - Federal grant transaction data
- **U.S. Census Bureau Decennial Census 2020** - Population and race demographics
- **American Community Survey (ACS) 2023** - Income and poverty data

## Methodology

### Grant Classification (Official Method)
- **Cancelled**: Grants where funds were never disbursed or stopped mid-way
- **Rescinded**: Grants where funds were clawed back (negative transactions)
- **Healthy**: Normal operating grants

### Analysis Periods
- **Period 1 (Baseline)**: FY 2021-2024
- **Period 2 (Current)**: FY 2025 (since January 20, 2025)

### Statistical Methods
- T-tests for group comparisons
- Pearson correlation analysis
- Demographic grouping by income and race/ethnicity

## Output

The analysis generates:
- City-level demographic impact data (CSV)
- Statistical test results
- Visualization charts (box plots, scatter plots)
- Interactive geographic maps (HTML)

## Key Features

✅ Official USAspending classification method  
✅ Dual period comparison analysis  
✅ City-level geographic analysis  
✅ Statistical significance testing  
✅ Interactive choropleth maps with real city boundaries  
✅ Reusable functions for team collaboration  

## Team

Federal Grant Cancellation Tracking Project - Team B  
Senator Ed Markey's Office

## Notes

- Database files (`.db`) and large CSV files are excluded from git (see `.gitignore`)
- Census data is downloaded automatically via API
- First-time Census data download takes 3-5 minutes
- All analysis code uses English comments for accessibility

---

For questions or issues, please refer to the inline documentation in each script.










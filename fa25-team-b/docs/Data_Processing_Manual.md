# Data_Processing_Guide

## 1. 📖 Overview

This document details the Data Processing (ETL) workflow performed by the `Data_Processing.py` script. The primary purpose of this script is to transform large-scale, raw CSV financial data into an efficient SQLite database (`usaspending.db`).

This is the **First Step** of the entire analysis project. It builds the cleaned foundational data required for subsequent visualization and analysis scripts (such as `Cities_visual_pipeline.py`).

## 2. ⚙️ Setup & Configuration

Before running the script, ensure your environment meets the following requirements:

### Python Dependencies
The following libraries must be installed:
* `pandas`: For data manipulation.
* `sqlalchemy`: For efficient database writing.
* `sqlite3`: Standard Python library for database connections.
* `config`: Local module (a `config.py` file must exist in the directory).

### Configuration File (`config.py`)
The script does not use hardcoded paths; instead, it relies on a `config.py` file in the same directory to retrieve path parameters. Ensure `config.py` contains the following key variables:
* **`DB_PATH`**: The path for the output SQLite database (e.g., `inputs/usaspending.db`).
* **`CSV_TRANSACTIONS`**: The path to the raw transactions CSV file.
* **`CSV_PRIME_AWARD`**: The path to the raw prime award summaries CSV file.
* **`START_YEAR`**: The starting fiscal year used to filter data (e.g., `2020`).

## 3. 🔄 Core Pipeline Steps

The `Database_Pipeline.py` script executes three core steps in sequence:

### Step 1: Load Transactions
**Goal**: Import massive transaction records into a temporary table in the database.

* **Extract**: Reads the `transactions_{Start_year}-{End_year}.csv` file in chunks.
* **Transform (Filter & Clean)**:
    * Retains only key columns required for analysis:
        * `Award ID`
        * `Action Date`
        * `Transaction Amount`
        * `Action Type`
        * `Recipient Name`.
    * Automatically converts date formats and numeric formats.
* **Load**: Saves data into the `temp_aggregated_transactions` table. An index is created on `Award ID` to accelerate future queries.

### Step 2: Load & Filter Summaries
**Goal**: Load award summary data and filter it by fiscal year.

* **Extract**: Reads the `Assistance_PrimeAwardSummaries...csv` file in chunks.
* **Filter (Fiscal Year)**: This is a critical business rule. The script checks the `award_base_action_date_fiscal_year` column and **only keeps records where Fiscal Year >= 2020** (or the configured `START_YEAR`).
* **Reset**: Drops the old table before running to prevent data duplication.
* **Load**: Saves filtered data into the intermediate table `prime_summaries_2020_plus_csv`.

### Step 3: Create Lean Table
**Goal**: Further clean the data from Step 2 to generate a final "Lean Table" for analysis.

* **Process**: Extracts data from the intermediate table using SQL.
* **Transform (Standardization)**:
    * **Date Cleaning**: Uses SQLite's `DATE()` function to standardize all date fields (e.g., `award_latest_action_date`, `period_of_performance_start_date`).
    * **Column Selection**: Retains only core fields across these categories:
        * **IDs & Amounts**: `award_id_fain`, `total_obligated_amount`, `total_outlayed_amount`.
        * **Time**: Fiscal years, Start/End dates, Last Modified date.
        * **Location**: `primary_place_of_performance_city_name`, State Code.
        * **Agency**: Awarding Agency Name, Funding Agency Name.
        * **Recipient**: `recipient_city_name`, `recipient_name`.
* **Load**: Generates the final table **`project_lean_data`**.
* **Index**: Creates an index on `award_id_fain`. This is crucial for linking this table with Census data or Transaction data in later steps.

## 4. 🚀 How to Run

1.  Place the source CSV files into the `inputs` folder (or the location specified in `config.py`).
2.  Ensure your `config.py` is correctly configured.
3.  Run the script directly from your terminal:

```bash
python Database_Pipeline.py
````

Upon successful execution, you will see the following output:

> `[PIPELINE] === STEP 3 FINISHED ===`
> `ETL PIPELINE COMPLETED SUCCESSFULLY`

At this point, the `usaspending.db` database is ready for use by visualization scripts.

# Grant_Classification_Logic

## 1. 📖 Overview

This document explains the logic and workflow within the `Grant_Classification_Logic.py` script. The primary goal of this script is to analyze financial data from the `usaspending.db` database and classify each grant into one of three categories: **Healthy**, **Cancelled**, or **Rescinded**.

This script connects the raw transaction data with the summarized "lean" data to apply specific business rules for classification.

## 2. ⚙️ Workflow Summary

The process is orchestrated by the `definition_pipeline_func` and follows four main steps:

### Step 1: Data Extraction
The script queries two datasets from the SQLite database using specific time filters:

1.  **Transactions Data** (`df_transactions`):
    * **Source:** `temp_aggregated_transactions` table.
    * **Filter:** `Action Date` between `START_DATE` and `END_DATE`.
2.  **Lean Data** (`df_lean_data`):
    * **Source:** `project_lean_data` table.
    * **Filter:** `award_latest_action_date_fiscal_year` between `START_YEAR` and `END_YEAR`.

### Step 2: Transaction Aggregation
Since a single grant (`Award ID`) has multiple transaction rows, the script aggregates them to calculate key metrics required for classification:
* **`Total_Negative_Amount`**: Sum of all negative transaction amounts.
* **`Last_Transaction_Amount`**: The dollar amount of the most recent transaction.
* **`Last_Action_Type`**: The action type code (e.g., 'C', 'D', 'E') of the most recent transaction.
* **`Last_Action_Date`**: The date of the most recent transaction.

### Step 3: Data Merging
The aggregated transaction data is merged with the lean summary data using an **Inner Join**:
* **Join Key:** `Award ID` (Transaction Data) matching `award_id_fain` (Lean Data).
* **Result:** A combined dataset (`combine_df`) containing both the summary details (obligations, outlays) and the calculated transaction metrics.

### Step 4: Classification
The script applies business logic (detailed below) to assign a `Category` to every grant.

## 3. 🧠 Classification Logic (Business Rules)

The classification is performed in the `analyze_and_classify` function using `numpy.select`. The rules are applied in a specific order of priority.

### A. Rescinded
A grant is considered **Rescinded** if it has a negative balance history, indicating funds were taken back.

* **Logic:**
    ```python
    # Has the grant ever had a negative total transaction amount?
    cond_rescinded = (combined_df['Total_Negative_Amount'] < 0)
    ```
* **Outcome:** `Category = 'Rescinded'`

### B. Cancelled
A grant is considered **Cancelled** if it is **NOT Rescinded** and meets either of the following two conditions:

**Condition 1: Never Started (Ghost Grants)**
The grant exists but no money was ever obligated or paid out.
* **Logic:**
    ```python
    (combined_df['total_outlayed_amount'] == 0) & 
    (combined_df['total_obligated_amount'] == 0)
    ```

**Condition 2: Stopped Mid-stream**
The grant had activity (outlays > 0), but the most recent transaction was $0, and the action type indicates a termination ('C', 'D', or 'E').
* **Logic:**
    ```python
    (combined_df['total_outlayed_amount'] > 0) & 
    (combined_df['Last_Transaction_Amount'] == 0) & 
    (combined_df['Last_Action_Type'].isin(['C', 'D', 'E']))
    ```

* **Outcome:** `Category = 'Cancelled'`

### C. Healthy
Any grant that does not meet the criteria for Rescinded or Cancelled is considered active and healthy.

* **Outcome:** `Category = 'Healthy'` (Default)

## 4. 🛠 Function Reference

| Function | Description |
| :--- | :--- |
| `query_table_by_date` | Generic helper to fetch data from SQLite based on a date range or fiscal year range. |
| `aggregate_transactions` | Groups raw transactions by `Award ID` to find the last action types and sum positive/negative amounts. |
| `analyze_and_classify` | The core logic engine. Merges dataframes and applies the Rescinded/Cancelled/Healthy rules. |
| `definition_pipeline_func` | The main controller that runs the sequence: Query -> Aggregate -> Merge -> Classify. |

## 5. 🚀 Usage

To run the pipeline, update the configuration variables at the bottom of the script and execute the function:

```python
# --- Configuration ---
START_DATE = '2020-01-01'
END_DATE = '2025-01-01'
START_YEAR = '2020'
END_YEAR = '2025'

# --- Execution ---
# Un-comment the line below in the script to run:
# df_classified, df_cancelled, df_rescinded = definition_pipeline_func(START_DATE, END_DATE, START_YEAR, END_YEAR)
````

### Outputs

The function returns three pandas DataFrames:

1.  **`df_classified`**: The complete dataset with the new `Category` column.
2.  **`df_cancelled`**: A subset containing only Cancelled grants (sorted by obligation amount).
3.  **`df_rescinded`**: A subset containing only Rescinded grants.


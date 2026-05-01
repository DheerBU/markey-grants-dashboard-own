# API Data Acquisition Guide 
## 1. 📖 Overview

This document details the workflow of the `Download_Transactions.py` script (referred to as **Phase 0** in the main pipeline).

The primary purpose of this script is to programmatically fetch raw federal grant transaction data from the **USAspending.gov API**, eliminating the need for manual CSV downloads. It is designed to handle large datasets, API rate limits, and connection timeouts automatically.

## 2. 🛡️ Key Features & Strategies

Fetching years of federal data for an entire state is complex. This script implements several strategies to ensure reliability:

### A. Quarterly Chunking (Anti-Timeout)
The USAspending API often times out if you request a large date range (e.g., a full year) at once.
* **Solution:** The script uses `split_into_quarters()` to break the global date range (e.g., 2020-2025) into small, 3-month segments.
* **Benefit:** Smaller queries return faster and are less likely to fail.

### B. Dual-Location Filtering (Full Coverage)
A "Massachusetts Grant" can be defined in two ways:
1.  **Place of Performance (POP):** Money spent *within* MA (even if the recipient is in NY).
2.  **Recipient Location:** Money given to an organization *based* in MA (even if the work happens in NH).
* **Solution:** The script runs **two queries per quarter**—one for POP and one for Recipient Location—and combines the results.

### C. Automatic Deduplication
Because the two queries above might find the same transaction (e.g., a Boston org doing work in Boston), duplicates are inevitable.
* **Solution:** A Python `set` tracks unique composite keys `(Award ID, Action Date, Transaction Amount)` to ensure no duplicate rows are written to the CSV.

## 3. ⚙️ Configuration

The script relies on `config.py` for its parameters. To change the scope of the download, modify these variables in `config.py`:

| Variable | Description |
| :--- | :--- |
| **`STATE`** | The target state code (e.g., `"MA"`). |
| **`START_DATE`** | Start of the data fetch window (e.g., `"2020-01-01"`). |
| **`END_DATE`** | End of the data fetch window (e.g., `"2025-12-31"`). |
| **`CSV_TRANSACTIONS`** | The file path where the output CSV will be saved. |

## 4. 🔄 Workflow Logic

The script executes the following process:

1.  **Initialization:** Reads configuration and prepares the output CSV file.
2.  **Time Segmentation:** Generates a list of date ranges (Quarters).
3.  **Iterative Fetching:** Loops through each Quarter:
    * **Query 1 (POP):** Fetches transactions performed in MA.
    * **Query 2 (Recipient):** Fetches transactions awarded to MA orgs.
    * **Pagination:** Automatically loops through all pages (Page 1, Page 2, ...) until the API returns no more results.
4.  **Deduplication & Writing:** Writes unique records to `transactions_full.csv` immediately.
5.  **Completion:** Prints the total number of unique records saved.

## 5. 🛠 Functions

| Function Name | Description |
| :--- | :--- |
| `split_into_quarters(start, end)` | Helper function. Divides a long date range into a list of start/end tuples for each quarter. |
| `fetch_transactions(filters, desc)` | The core API driver. Sends POST requests to USAspending, handles pagination logic, and yields results row-by-row. |
| `run_download()` | The main execution wrapper. Can be called standalone or imported by `main_pipeline.py`. |

## 6. 🚀 Usage

### Option 1: Via Main Pipeline (Recommended)
Use the `--download` flag to run this as part of the full workflow.

```bash
python scripts/main_pipeline.py --download
````

### Option 2: Standalone Execution

Run the script directly if you only want to update the raw CSV without running the rest of the analysis.

```bash
python scripts/Download_Transactions.py
```

## 7\. 📊 Output

  * **File:** `data/01_raw/transactions_{Start_year}-{End_year}.csv`(e.g.transactions_2020-2025.csv)
  * **Format:** Standard CSV with headers: `Award ID`, `Action Date`, `Transaction Amount`, `Award Type`, `Recipient Name`, `Action Type`.


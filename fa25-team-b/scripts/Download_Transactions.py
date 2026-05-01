"""
Script: download_transactions.py
================================
Description:
    Fetches raw transaction data from the USAspending.gov API.
    
    The script addresses two main challenges with the API:
    1. Timeouts: It splits the date range into quarterly chunks to avoid overloading the API.
    2. Data Coverage: It queries by both 'Place of Performance' and 'Recipient Location' 
       to ensure all grants related to the target state (MA) are captured.

    It performs automatic pagination and deduplicates records before saving to CSV.

Usage:
    python scripts/download_transactions.py
"""
import os
import csv
import time
import requests
from datetime import datetime, timedelta
import config  # Import global configuration

# =============================================================================
# --- Constants & Configuration ---
# =============================================================================

# USAspending API Endpoint for transactions
API_URL = "https://api.usaspending.gov/api/v2/search/spending_by_transaction/"
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X)",
    "Accept": "application/json"
})


# Target State (Hardcoded to MA based on project scope, or could use config.STATE_FIPS)
# Note: USAspending uses 2-letter codes (MA), not FIPS (25) for this specific endpoint filter.
STATE = config.STATE

# Date range from config
START_DATE = config.START_DATE
END_DATE = config.END_DATE

# API Page size (max is usually 100)
PAGE_SIZE = 100 

# Output file path (from config.py)
OUT_FILE = config.CSV_TRANSACTIONS

# Award Types to fetch:
# 02: Block Grant, 03: Formula Grant, 04: Project Grant, 05: Cooperative Agreement
AWARD_TYPE_CODES = ["02", "03", "04", "05", "A", "B", "C", "D"]

# Fields to retrieve from the API
FIELDS = [
    "Award ID",
    "Action Date",
    "Transaction Amount",
    "Award Type",
    "Recipient Name",
    "Action Type"
]
# =============================================================================
# --- Helper Functions ---
# =============================================================================


def split_into_quarters(start_date: str, end_date: str):
    """
    Splits a long date range into smaller quarterly intervals.
    
    Reason: The USAspending API often times out or errors when querying 
    large date ranges (e.g., a full year). Quarterly chunks are more stable.

    Args:
        start_date (str): Start date in 'YYYY-MM-DD' format.
        end_date (str): End date in 'YYYY-MM-DD' format.

    Returns:
        list of tuples: [('2020-01-01', '2020-03-31'), ...]
    """
    fmt = "%Y-%m-%d"
    start = datetime.strptime(start_date, fmt)
    end = datetime.strptime(end_date, fmt)
    ranges = []
    cur = start
    while cur <= end:
        # Calculate the end month of the current quarter (3, 6, 9, 12)
        quarter_end_month = ((cur.month-1)//3+1)*3
        # Calculate the first day of the *next* month after the quarter ends
        quarter_end = datetime(cur.year, quarter_end_month, 1) + timedelta(days=32)
        quarter_end = datetime(quarter_end.year, quarter_end.month, 1) - timedelta(days=1)
        if quarter_end > end:
            quarter_end = end
        ranges.append((cur.strftime(fmt), quarter_end.strftime(fmt)))
        cur = quarter_end + timedelta(days=1)
    return ranges





def fetch_transactions(filters, phase):
    """
    Generator that handles API requests and Pagination.
    
    Args:
        filters (dict): The filter payload for the API request.
        description (str): A label for logging (e.g., "Quarter Q1 2020").
        
    Yields:
        dict: A single transaction row from the API response.
    """
    page = 1
    total = 0
    while True:
        body = {
            "filters": filters,
            "fields": FIELDS,
            "page": page,
            "limit": PAGE_SIZE,
            "sort": "Action Date",
            "order": "desc"
        }
        
        r = session.post(API_URL, json=body, timeout=60)
        if r.status_code != 200:
            print(f"  Response: {r.text[:200]}...") # Print first 200 chars of error
            raise RuntimeError(f"API {r.status_code}: {r.text[:200]}")
        
        data = r.json()
        results = data.get("results", [])
        if not results:
            break
        for row in results:
            total += 1
            if total % 200 == 0:
                print(f"[{phase}] captured {total} row")
            yield row
        if not (data.get("page_metadata") or {}).get("hasNext", False):
            break
        page += 1
        time.sleep(0.2)
    print(f"[done] {phase} total {total} row")

def detect_completed_quarters(file_path):
    """
    Checks the existing CSV to see which quarters have seemingly been completed.
    This allows the script to resume from where it left off.
    """
    completed = set()
    if not os.path.exists(file_path):
        return completed
    
    print("  Checking existing file for completed quarters...")
    with open(file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
            # We scan the file to see roughly what dates are present.
            # Note: This is a heuristic. We assume if we see dates in a quarter, 
            # we might have finished it. For stricter safety, you might just skip this
            # or check log files. 
            # A simple approach: Read all dates, map to quarters.
        for row in reader:
            date = row.get("Action Date")
            if not date:
                continue
            try:
                dt = datetime.strptime(date, "%Y-%m-%d")
                q_start_month = ((dt.month - 1)//3) * 3 + 1
                q_start = datetime(dt.year, q_start_month, 1)
                q_end_month = q_start_month + 2
                last_day = datetime(q_start.year, q_end_month, 28) + timedelta(days=4)
                q_end = last_day - timedelta(days=last_day.day)
                completed.add((q_start.strftime("%Y-%m-%d"), q_end.strftime("%Y-%m-%d")))
            except Exception:
                continue
    return completed
# =============================================================================
# --- Main Execution ---
# =============================================================================

def download_transaction_csv():
    print(f"[start] capture {STATE} from {START_DATE} to {END_DATE}")
    file_exists = os.path.exists(OUT_FILE)
    seen = set()
    if file_exists:
        with open(OUT_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = (row.get("Award ID"), row.get("Action Date"), row.get("Transaction Amount"))
                seen.add(key)
        print(f"[resume] loaded {len(seen)} existing rows")
        f_mode = "a"
    else:
        f_mode = "w"

    all_quarters = split_into_quarters(START_DATE, END_DATE)
    completed = detect_completed_quarters(OUT_FILE)
    pending = [q for q in all_quarters if q not in completed]

    print(f"[progress] {len(completed)} quarters completed, {len(pending)} remaining")

    with open(OUT_FILE, f_mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not file_exists:
            writer.writeheader()

        for idx, (q_start, q_end) in enumerate(pending, 1):
            print(f"[info] ({idx}/{len(pending)}) {q_start} → {q_end}")

            filters_pop = {
                "time_period": [{"start_date": q_start, "end_date": q_end}],
                "place_of_performance_locations": [{"country": "USA", "state": STATE}],
                "award_type_codes": AWARD_TYPE_CODES
            }
            try:
                for row in fetch_transactions(filters_pop, f"POP {q_start}→{q_end}"):
                    key = (row.get("Award ID"), row.get("Action Date"), row.get("Transaction Amount"))
                    if key not in seen:
                        writer.writerow({k: row.get(k) for k in FIELDS})
                        seen.add(key)
            except RuntimeError as e:
                print(f"[warning] POP {q_start}→{q_end} failed: {e}")

            filters_recipient = {
                "time_period": [{"start_date": q_start, "end_date": q_end}],
                "recipient_locations": [{"country": "USA", "state": STATE}],
                "award_type_codes": AWARD_TYPE_CODES
            }
            try:
                for row in fetch_transactions(filters_recipient, f"Recipient {q_start}→{q_end}"):
                    key = (row.get("Award ID"), row.get("Action Date"), row.get("Transaction Amount"))
                    if key not in seen:
                        writer.writerow({k: row.get(k) for k in FIELDS})
                        seen.add(key)
            except RuntimeError as e:
                print(f"[warning] Recipient {q_start}→{q_end} failed: {e}")

    print(f"[final] Saved to {OUT_FILE}")

if __name__ == "__main__":
    download_transaction_csv()
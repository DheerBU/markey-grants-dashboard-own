from datetime import datetime, timedelta
import os

# Split a date range into quarterly intervals
def split_into_quarters(start_date: str, end_date: str):
    fmt = "%Y-%m-%d"
    start = datetime.strptime(start_date, fmt)
    end = datetime.strptime(end_date, fmt)
    ranges = []
    cur = start
    while cur <= end:
        quarter_end_month = ((cur.month-1)//3+1)*3
        quarter_end = datetime(cur.year, quarter_end_month, 1) + timedelta(days=32)
        quarter_end = datetime(quarter_end.year, quarter_end.month, 1) - timedelta(days=1)
        if quarter_end > end:
            quarter_end = end
        ranges.append((cur.strftime(fmt), quarter_end.strftime(fmt)))
        cur = quarter_end + timedelta(days=1)
    return ranges
import csv
import time
import requests

API_URL = "https://api.usaspending.gov/api/v2/search/spending_by_transaction/"
STATE = "MA"
START_DATE = "2020-01-01"
END_DATE = "2025-12-31"
PAGE_SIZE = 100
OUT_FILE = "./data/transactions_full.csv"

FIELDS = [
    "Award ID",
    "Action Date",
    "Transaction Amount",
    "Award Type",
    "Recipient Name",
    "Action Type"
]

# Award type codes to include (contracts + grants)
# Contract award types: 02, 03, 04, 05; Grant award types: A, B, C, D
AWARD_TYPE_CODES = ["02", "03", "04", "05", "A", "B", "C", "D"]

# Create a configured requests session for repeated API calls
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X)",
    "Accept": "application/json"
})

# Fetch paginated transaction records for the given filters
def fetch_transactions(filters, phase):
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
            raise RuntimeError(f"API {r.status_code}: {r.text[:200]}")
        data = r.json()
        results = data.get("results", [])
        if not results:
            break
        for row in results:
            total += 1
            # Periodically print progress every 200 records
            if total % 200 == 0:
                print(f"[{phase}] captured {total} row")
            yield row
        if not (data.get("page_metadata") or {}).get("hasNext", False):
            break
        page += 1
        time.sleep(0.2)
    print(f"[done] {phase} total {total} row")

# Determine which quarter date ranges are already saved so we can resume later
def detect_completed_quarters(file_path):
    """Check which quarter ranges have already been captured in the existing output file"""
    completed = set()
    if not os.path.exists(file_path):
        return completed
    with open(file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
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

def main():
    # Main capture loop: resume if previous data exists and avoid duplicates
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
    # Determine which quarter ranges still need to be processed
    pending = [q for q in all_quarters if q not in completed]

    print(f"[progress] {len(completed)} quarters completed, {len(pending)} remaining")

    with open(OUT_FILE, f_mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not file_exists:
            writer.writeheader()

        for idx, (q_start, q_end) in enumerate(pending, 1):
            print(f"[info] ({idx}/{len(pending)}) {q_start} → {q_end}")

            # Build query filters for place-of-performance based search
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

            # Build query filters for recipient-location based search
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
    main()
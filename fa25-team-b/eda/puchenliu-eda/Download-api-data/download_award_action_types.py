import requests
import csv
import time
import os
import pandas as pd

# Input/Output file paths
INPUT_FILE = "./data/MA_federal_awards.csv"
OUTPUT_FILE = "./output/award_action_types.csv"

# API endpoint template
API_URL_TEMPLATE = "https://api.usaspending.gov/api/v2/awards/{generated_id}/transactions/"

# Fields to store in the output
FIELDS = ["generated_internal_id", "action_date", "action_type", "transaction_obligated_amount"]

def fetch_transactions(generated_id):
    """Fetch all transaction records for a given generated_id"""
    url = API_URL_TEMPLATE.format(generated_id=generated_id)
    page = 1
    while True:
        params = {"page": page, "limit": 100}
        r = requests.get(url, params=params, timeout=60)
        if r.status_code != 200:
            print(f"[warning] request failed for award {generated_id}: {r.status_code}")
            break
        data = r.json()
        results = data.get("results", [])
        if not results:
            break
        for row in results:
            yield {
                "generated_internal_id": generated_id,
                "action_date": row.get("action_date"),
                "action_type": row.get("action_type"),
                "transaction_obligated_amount": row.get("transaction_obligated_amount")
            }
        # Check if additional pages exist
        meta = data.get("page_metadata", {})
        if not meta.get("hasNext", False):
            break
        page += 1
        time.sleep(0.2)

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"[error] input file {INPUT_FILE} does not exist")
        return

    # Load CSV using pandas and extract generated_internal_id column
    df = pd.read_csv(INPUT_FILE, dtype=str)
    if "generated_internal_id" not in df.columns:
        print(f"[error] 'generated_internal_id' column not found in input file")
        return
    generated_ids = df["generated_internal_id"].dropna().unique().tolist()

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()

        for idx, generated_id in enumerate(generated_ids, 1):
            try:
                for tx in fetch_transactions(generated_id):
                    writer.writerow(tx)
            except Exception as e:
                print(f"[error] error occurred while fetching award {generated_id}: {e}")
            if idx % 50 == 0:
                print(f"[progress] processed {idx} awards so far")

    print(f"[done] all transactions have been saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
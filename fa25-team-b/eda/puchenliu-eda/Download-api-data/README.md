# Federal Grants Data Processing Scripts

This directory contains five Python scripts used for downloading, processing, and merging federal grant-related datasets.

---

## 1. `download_grants.py`

**Purpose:**  
Downloads federal grant award metadata and saves it locally.

**Output:**  
```
./data/MA_federal_grants.csv
```

---

## 2. `download_payments.py`

**Purpose:**  
Retrieves payment disbursement (Treasury outflow) records associated with each award.

**Output:**  
```
./data/MA_federal_payments.csv
```

---

## 3. `download_transactions.py`

**Purpose:**  
Downloads full transaction history (obligations, adjustments, modifications) for the selected state.

This script:
- Handles pagination
- Resumes automatically if partially complete
- Removes duplicates based on Award ID and action details

**Output:**  
```
./data/transactions_full.csv
```

---

## 4. `download_award_action_types.py`

**Purpose:**  
Downloads standardized award action type definitions used to interpret the meaning of transactions
(e.g., new award, amendment, cancellation).

**Output:**  
```
./data/action_types.csv
```

---

## 5. `combine_awards.py`

**Purpose:**  
Merges metadata and payment datasets into a unified dataset for award-level analysis.

Steps:
1. Load grant and payment tables
2. Combine datasets
3. Remove duplicate entries by Award ID
4. Save processed data

**Output:**  
```
./processed/combined_awards.csv
```

---

### Notes

- Make sure the following directories exist before running scripts:
```
mkdir -p data processed output
```
- All file paths are relative, allowing you to run the code in different environments without modification.
- These scripts can be extended to support additional states, agencies, or fiscal year ranges.

---

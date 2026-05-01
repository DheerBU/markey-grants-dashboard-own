# Federal Grants Data Processing Scripts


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


### Notes

- Make sure the following directories exist before running scripts:
```
mkdir -p data processed output
```
- All file paths are relative, allowing you to run the code in different environments without modification.
- These scripts can be extended to support additional states, agencies, or fiscal year ranges.

---

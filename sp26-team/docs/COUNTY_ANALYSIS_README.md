# 📊 County Level Analysis Documentation

This document provides a detailed overview of the county-level analysis conducted for the **MA Federal Grant Fairness Audit**. The analysis is primarily contained within two Jupyter Notebooks: `county_analysis.ipynb` and `county_audit_v10_rates.ipynb`.

These notebooks serve as the foundational logic for understanding how federal grant terminations (cancellations and rescissions) impact Massachusetts at the county level, correlating financial data with demographic indicators.

---

## 1. Overview of Notebooks

### 📘 `county_analysis.ipynb` (Primary Analysis Logic)
*   **Role**: The core data pipeline and aggregation engine.
*   **Key Functions**:
    *   **Data Ingestion**: Loads raw transaction data from `USAspending.gov` (via SQLite) and demographic data from the Census Bureau.
    *   **City-to-County Mapping**: Implements a robust `CITY_TO_COUNTY_STRICT` mapping dictionary to ensure every municipality (City/Town) is correctly assigned to one of the 14 MA counties. This handles edge cases, spelling variations, and unincorporated villages.
    *   **Aggregation**: Aggregates grant obligations, de-obligations, and demographic counts from the municipal level up to the county level.
    *   **Weighted Averages**: Calculates county-wide demographic rates (POC %, Poverty Rate) by weighting municipal rates by population.

### 📗 `county_audit_v10_rates.ipynb` (Deep Dive: Rates & Ratios)
*   **Role**: Specialized analysis focusing on normalized **rates** rather than absolute counts.
*   **Key Analysis**:
    *   **Termination Rate Calculation**: Calculates the percentage of obligated funds that were subsequently terminated.
        $$ \text{Termination Rate} = \frac{\text{Total Rescinded/Cancelled Amount}}{\text{Total Obligated Amount}} $$
    *   **Correlation Testing**: specifically tests the statistical correlation between a county's `Termination Rate` and its `POC Rate` or `Poverty Rate`.
    *   **Vulnerability Index**: May include composite indices to rank counties by combined financial and demographic risk.

---

## 2. Technical Methodology

### Data Pipeline & Logic
1.  **Strict Geographical Matching**:
    *   Unlike simple string matching, this project uses a curated **Manual Mapping Dictionary** to resolve ambiguities (e.g., mapping "Dorchester" to "Suffolk County" via Boston).
    *   **Validation**: Unmatched records are flagged and logged to ensure data integrity.

2.  **Financial Impact Classification**:
    *   **Rescinded Funds**: Identified by negative transaction amounts in the `federal_action_obligation` column.
    *   **Cancelled Funds**: Identified by specific `action_type` codes where funds were de-obligated without being spent (Outlay = 0).
    *   **Logic**: `Impact = Abs(Negative Transactions) + (Obligated - Outlayed where Cancelled)`

3.  **Demographic Weighting (Crucial Step)**:
    *   To get an accurate county-level POC rate, we do **not** simply average the POC rates of all towns in the county.
    *   **Method**: We sum the *count* of POC individuals in all towns, then divide by the *total population* of the county.
    *   $$ \text{County POC Rate} = \frac{\sum(\text{Town POC Count})}{\sum(\text{Town Total Pop})} $$

### Tech Stack
*   **Python Libraries**: `pandas`, `numpy`, `sqlite3`, `matplotlib`, `seaborn`.
*   **Statistical Methods**: Pearson Correlation Coefficient, Weighted Averages.

---

## 3. Key Findings & Results

*(Note: These findings summarize the trends observed in the analysis. Specific numbers vary based on the exact date range filtered.)*

### 🚩 **Disproportionate Impact on Urban Counties**
*   **Suffolk County** (Boston, Chelsea, Revere) and **Hampden County** (Springfield, Holyoke) consistently show the highest **Financial Impact** in absolute dollars.
*   These counties also exhibit the highest **POC Rates** and **Poverty Rates** in the state.

### 📉 **Correlation Trends**
*   **Positive Correlation**: The analysis reveals a positive correlation between a county's **Vulnerability Metrics** (POC/Poverty) and its **Termination Rate**.
*   **Interpretation**: Counties with higher populations of color and higher poverty levels tend to experience a higher rate of federal grant withdrawals relative to the amount they were awarded.

### ⚠️ **Outlier Analysis**
*   **Suffolk County** is a massive outlier due to the sheer volume of federal funds flowing into Boston.
*   **Data Normalization**: `county_audit_v10_rates.ipynb` effectively normalizes this by looking at *rates* (%) rather than just raw dollars, confirming that the trend holds even when adjusted for grant volume.

---

## 4. Usage Instructions

To replicate this analysis:
1.  Ensure `usaspending.db` (or `usaspending_lite.db`) and `census_data_ma.db` are in the root directory.
2.  Run `county_analysis.ipynb` first to generate the base aggregated datasets.
3.  Run `county_audit_v10_rates.ipynb` to perform the specific rate-based statistical testing.


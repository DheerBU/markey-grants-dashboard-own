# Massachusetts Federal Grant Cancellation Tracker

## 1. 📖 Project Overview

### Project Description
This project is a fully automated, intelligent data pipeline designed to track federal grant cancellations in Massachusetts. Traditionally, analyzing this data requires repetitive, manual downloads. Our solution builds a smart data warehouse (`usaspending.db`) that compares new data against historical records to instantly flag anomalies, such as sudden spikes in cancelled or rescinded grants.

Beyond financial tracking, the pipeline integrates **U.S. Census Bureau** data to provide a granular analysis of how grant terminations disproportionately affect specific communities based on population, race, and economic status.

### Core Objectives
1.  **Store & Organize:** Ingest, clean, and organize massive raw data summaries and transaction records into a unified SQLite data warehouse.
2.  **Classify:** Act as the "brain" of the process by examining the complete transaction history of every grant and automatically classifying it as **"Healthy"**, **"Cancelled"**, or **"Rescinded"** based on strict business logic.
3.  **Report:** Calculate total financial impact and map these losses to specific cities and census areas using interactive visualizations.

### Datasets Used

* **USAspending API:** Grant transaction data is dynamically downloaded from the official USAspending API (`https://api.usaspending.gov/api/v2/search/spending_by_transaction/`).

* **Source Files:** The `Download_Transactions.py` script pulls data for a specific state (e.g., "MA") and date range (e.g., 2020-2025) and saves it as `transactions_2020-2025.csv`.

* **Static Files:** A secondary file, `Assistance_PrimeAwardSummaries_...csv`, is used to provide supplementary award details.

* **US Census API:**  Demographic distribution data is dynamically downloaded from the following official Census API (2020 Census Demographic and Housing Characteristics File(DHC)`https://www.census.gov/data/tables/2023/dec/2020-census-dhc.html` and American Community Survey 5-Year Data(2019-2023)`https://www.census.gov/data/developers/data-sets/acs-5year.html`).

* **Source Files:** The `Census_Data_Pipeline.py` script pulls data from DHC2020 and ACS5(2019-2023), then combine these 2 datasets into the `census_data_ma`.

## 2. 🏗️ Pipeline Architecture

The project is orchestrated by `main_pipeline.py`, which manages the flow of data from raw CSVs to final visualizations using a centralized database.

### Main Pipeline Workflow
The pipeline operates in three distinct phases, coordinated by the **Master Orchestrator** (`scripts/main_pipeline.py`):

#### **Phase 0: Data Acquisition (Optional)**
* **Module:** `download_transactions.py`
* **Action:** Connects to the USAspending API, handles pagination and rate-limiting (retries), and downloads the latest transaction history for Massachusetts.
* **Result:** Updates `data/01_raw/transactions_2020-2025.csv` with fresh data.
> **Note:** For detailed technical documentation on this module, please refer to the corresponding `API_Data_Acquisition_Guide.md` files in the `docs/` folder.

#### **Phase 1: Financial Data Engineering (ETL)**
* **Module:** `Data_Processing.py`
* **Action:** Connects to raw CSV files (`transactions_2020-2025.csv`, `PrimeAwardSummaries.csv`). It cleans the data, standardizes dates and amounts, and loads it into the `usaspending.db` SQLite database.
* **Result:** A clean, indexed database ready for analysis.
> **Note:** For detailed technical documentation on this module, please refer to the corresponding `Data_Processing_Manual.md` files in the `docs/` folder.

#### **Phase 2: Core Logic & Classification**
* **Module:** `Grant_Classification_Logic.py`
* **Action:** Queries the database and applies business rules to every grant.
    * *Rescinded:* Grants with negative balance history (funds actively taken back).
    * *Cancelled:* "Ghost Grants" (Money obligated but never spent) or terminated contracts.
* **Result:** A dataset where every grant is tagged as `Healthy`, `Cancelled`, or `Rescinded`.
> **Note:** For detailed technical documentation on this module, please refer to the corresponding `Grant_Classification_Guide.md` files in the `docs/` folder.

#### **Phase 3: Impact Analysis & Visualization**
* **Step 3.1: Financial Reporting** (`Financial_impact_report.py`)
    * Aggregates losses Year-Over-Year (YoY) and calculates total dollar amounts.
    > **Note:** For detailed technical documentation on this module, please refer to the corresponding `Financial_impact_report.md` files in the `docs/` folder.
* **Step 3.2: Demographics Integration** (`Demographics_Data_processing.py`)
    * Fetches live 2020 Population and Economic data from the U.S. Census API.
    > **Note:** For detailed technical documentation on this module, please refer to the corresponding `Demographics_Data_processing.md` files in the `docs/` folder.
* **Step 3.3: Cities/Counties Visualization** (`Cities_visual_pipeline.py`)
    * Merges Financial Impact data with Census Demographics.
    * Generates the final "Top 10" charts and geographic maps.
    > **Note:** For detailed technical documentation on this module, please refer to the corresponding `Cities(Counties)_Visual.md` files in the `docs/` folder.
* **Step 3.4: Impacted Communities Analysis** (`Demographic_impact_analysis.ipynb`,`county_audit_v10_rates.ipynb`,`county_analysis.ipynb` )
    * Analyze possible correlation between poverty rate/POC% and the financial impact/grant termination rate.
    * Generates a series of visulization to discover possible disproportionate impact toward certain communities. 
    > **Note:** For detailed technical documentation on this module, please refer to the corresponding `COUNTY_ANALYSIS_README.md` and `Demographic_Impact_Analysis_README.md` files in the `docs/` folder.
* **Step 3.5: Interactive Dashboard** (`Cities_visual_pipeline.py`)
    * Aggregates Financial Impact, Termination Rate, Poverty Rate, POC%, Grant ID and other varaibes into an interactive dashboard 'MA Grant Fairness Audit Dashboard'.
    * Help to visuliza the relation between datas, and better understand our result.
    * Link to the website: https://grantterminationvisualization-z3ahsdbtyxtxy9fuotpf8r.streamlit.app/
    > **Note:** For detailed technical documentation on this module, please refer to the corresponding `APP_README.md` files in the `docs/` folder.


## 3. 📂 Project Structure

All execution scripts are located in the `scripts/` folder, while exploratory work is kept in `notebooks/`.

```text
project_root/
│
├── data/
│   ├── 01_raw/                       # Raw input files (Transactions & Prime Summaries CSVs)
│   ├── 02_intermediate/              # Generated storage (usaspending.db SQLite database)
│   ├── 03_primary/                   # Manual inputs (city_mapping.json)
│   └── 04_output/                    # Final summary Reports (CSVs)
│
├── images/                           # Generated Plots and Visualizations
│
├── notebooks/                        # Development & Presentation Notebooks
│   ├── Grant_Classification_Logic.ipynb  # Demo of classification logic
│   ├── Financial_impact_report.ipynb # Presentation of final financial findings
│   ├── Cities_visual_pipeline.ipynb  # Presentation of Cities/Counties impact
│   ├── demographic_impact_analysis.ipynb   # Presentation of Impacted Communities using financial impact, city level data
│   ├── county_audit_v10_rates.ipynb  # Presentation of Impacted Communties ussing termination rate, county level data
│   ├── county_analysis.ipynb         # Presentation of Impacted Communties using financial impact, county level data
│   └── data_visualizations.ipynb     
│
│
├── Interactive_Dashboard/            # A interactive tool to visualize census and usaspending data
│   ├── app.py                        # main code of this website
│   ├── requirements.txt              # libraries and packages used
│   ├── create_lite_db.py             # Used to create usaspending_lite.db
│   ├── usaspending_lite.db           # A smaller version of usaspending, containing only useful (for this app) columns.
│   ├── census_data_ma.db             # census data used
│   └── APP_README.md                 # Details of this app     
│
│
├── scripts/
│   ├── main_pipeline.py              # [MASTER] Orchestrator script to run the full workflow
│   ├── config.py                     # [CONFIG] Central configuration for paths and variables
│   ├── Download_Transactions.py      # [API] USAspending data downloader
│   ├── Data_Processing.py            # [ETL] Cleans and loads raw CSVs into Database
│   ├── Database_Pipeline.py          # [DB] Schema management helper
│   ├── Definition_processing_DB.py   # [LOGIC] Classifies grants (Healthy vs. Cancelled)
│   ├── Financial_impact_analysis.py  # [STATS] Statistical analysis of financial losses
│   ├── Cities_visual_pipeline.py     # [VIZ] Generates geographic maps and top-10 charts
│   └── Census_Pipeline.py            # [API] Fetches demographic data from Census API
│
├── .gitignore                        # Files to exclude from version control
├── README.md                         # Project documentation
└── requirements.txt                  # Python dependencies
```
### 🗝️ Key Script Details

| Script Name | Role | Description |
| :--- | :--- | :--- |
| **`main_pipeline.py`** | **Orchestrator** | The entry point. Calls all other scripts in the correct order (ETL → Logic → Analysis → Viz). |
| **`Data_Processing.py`** | **Part 1: ETL** | Ingests `01_raw` CSVs, cleans headers/dates, and builds the `usaspending.db`. |
| **`Definition_processing_DB.py`** | **Part 2: Logic** | The "Brain". Queries the DB to apply business rules (identifying Ghost Grants & Rescissions). |
| **`Financial_impact_analysis.py`** | **Part 3: Stats** | Calculates Year-Over-Year financial losses and saves summaries to `04_output`. |
| **`Cities_visual_pipeline.py`** | **Part 4: Viz** | Merges financial data with Census data to visualize impact per capita. |


## 4\. ⚙️ How to Reproduce (Installation & Usage)

Before running the pipeline, ensure your system meets the following requirements.

### System Requirements

  * **Python**: Version 3.8 or higher.
  * **Memory**: At least 8GB RAM recommended (due to large CSV processing).
  * **Internet**: Required for fetching U.S. Census data via API.


This section allows a new user to perfectly replicate the work environment and results by running the automated pipeline.

### Step 1: Clone the Repository
```bash
git clone [Your_Repo_SSH_or_HTTPS_Link]
cd [Your_Repo_Name]
````

### Step 2: Set Up Python Environment

We strongly recommend using a virtual environment to manage dependencies.

**Mac/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**

```bash
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Dependencies

All required libraries are listed in the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### Step 4: Data Preparation

Before running the code, you must place the raw data files in the correct directory so `config.py` can find them.

1.  **Download Data**: Obtain the latest transaction and summary data from USAspending.gov.
2.  **Place Files**: Move the CSV files into the `data/01_raw/` folder.
3.  **Rename/Verify**: Ensure the filenames match what is expected in `scripts/config.py` (or update `config.py` to match your files)
4.  **File Placement**:
  *  **Raw Data** (`data/01_raw/`):
        * `transactions_2020-2025.csv`can be downloaded automatically via the script (Source: USAspending)
        * `Assistance_PrimeAwardSummaries_...csv` (Source: USAspending)
  *  **Mapping Data** (`data/03_primary/`):
        * `city_mapping.json` (Required for normalizing city names, e.g., `{"MARSTONS MILLS": "BARNSTABLE"}`).
        * `population_2020.csv` (Required for calculating financial impact per capita).

### Step 5: Run the Full Pipeline

The entire workflow (ETL → Classification → Analysis → Visualization) is orchestrated by a single master script.
The pipeline is flexible. You can run it in three different modes depending on your needs.

**Mode A: The "Fresh Start" (Download + Full Run):**
Use this mode when you want to fetch the latest data from the API and run the complete analysis. (Warning: Downloading data may take 10-20 minutes depending on network speed).

```bash
python scripts/main_pipeline.py --run_download
```

**Mode B: The "Standard Run" (Local Data)**
Use this mode if you already have the CSV files in data/01_raw/ and just want to rebuild the database and run the analysis.

```bash
python scripts/main_pipeline.py
```

**Mode C: The "Fast Mode" (Skip ETL)**
Use this mode if the database (usaspending.db) is already built and you only want to tweak the classification logic or visualizations. This saves significant time.

```bash
python scripts/main_pipeline.py --skip-etl
```

*Upon completion, check the `outputs/` folder for the final CSV reports and the `images/` folder for visualizations.*


### Configuration

You can adjust the scope of the analysis by modifying `scripts/config.py`:

  * `START_DATE` / `END_DATE`: Range for transaction queries.
  * `START_YEAR` / `END_YEAR`: Fiscal years to analyze.
  * `STATE_FIPS`: Target state (Default is '25' for Massachusetts).


## 6\. 🛠 Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
| :--- | :--- | :--- |
| **`FileNotFoundError`** | Raw data is missing or misplaced. | Ensure your CSV files are inside `data/01_raw/` and filenames match `config.py`. |
| **`ModuleNotFoundError`** | Running script from inside `scripts/` folder. | Always run from the **Project Root**: `python scripts/main_pipeline.py`. |
| **`database is locked`** | Database is open in another program. | Close any DB viewers (like DB Browser for SQLite) or running notebooks. |
| **"No data remaining"** | Date filters are too narrow. | Check `START_DATE` and `END_DATE` in `config.py`. Ensure raw CSVs contain data for those years. |


## GIA Disclosure (Generative AI Assistance)

Parts of this document were drafted with the help of an AI assistant and then reviewed/edited by the author. The AI was guided by the repository’s source and project context; nonetheless, technical accuracy, compliance, and suitability for your specific environment should be independently verified before use in production.





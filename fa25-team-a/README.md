<h1 align="center">
  <br>
  <a href="https://www.bu.edu/spark/" target="_blank"><img src="https://www.bu.edu/spark/files/2023/08/logo.png" alt="BUSpark" width="200"></a>
  <br>
  Federal Grant Cancellation & Rescission Tracking
  <br>
</h1>

<h4 align="center">Analysis of federal grant terminations in Massachusetts (FY2021–FY2025) for Senator Ed Markey's Office.</h4>

<p align="center">
  <a href="#project-overview">Project Overview</a> •
  <a href="#tech-stack">Tech Stack</a> •
  <a href="#repository-structure">Repository Structure</a> •
  <a href="#interactive-dashboard">Dashboard</a> •
  <a href="#how-to-use">How to Use</a> •
  <a href="#methodology">Methodology</a> •
  <a href="#handoff--future-work">Handoff Notes</a> •
  <a href="#contributors">Contributors</a>
</p>

## Project Overview
This project analyzes federal assistance data to track, classify, and visualize the reduction of federal funding to Massachusetts entities following the 2025 presidential transition. 

The goal is to distinguish between **"cancellations"** (grants terminated before spending) and **"rescissions"** (funds clawed back after obligation) to provide actionable intelligence regarding the impact on state agencies, municipalities, and non-profits.

### Key Outputs
1.  **Forensic Data Pipeline:** A logic-based system to identify funding cuts in raw transaction data.
2.  **Analysis Notebook (`BASE_QUESTIONS.ipynb`):** Answers 7 key questions regarding financial loss, geographic impact, and demographic disparities.
3.  **Interactive Dashboard:** A Streamlit application for exploring funding reductions by agency and municipality.

## Tech Stack

| Purpose | Tools / Libraries |
| :--- | :--- |
| **Data Access** | `requests`, `US Census API`, `USAspending.gov Custom Download` |
| **Cleaning & Transformation** | `pandas`, `numpy`, `datetime`, `pathlib` |
| **Visualizations** | `plotly.express`, `plotly.io`, `matplotlib` |
| **Dashboarding** | `Streamlit` |
| **Environment** | `Jupyter Notebook`, `VS Code`, `Anaconda/Miniconda` |
| **Storage & Version Control** | `Git`, `GitHub`, `CSV`, `Pickle (.pkl)` |

## Repository Structure

The project is organized under the `fa25-team-a` directory. Below is the file tree structure:

```text
ds-markey-grants/
├── fa25-team-a/
│   ├── dashboard/                     # Streamlit Dashboard Application
│   │   ├── app.py                     # Main application entry point
│   │   ├── src/                       # Source code for dashboard logic
│   │   └── data_raw/                  # Dashboard-specific raw data
│   │
│   ├── data/                          # Data storage (Git-ignored large files)
│   │   ├── Assistance_PrimeTransactions_...csv  # Raw USAspending data
│   │   ├── ACSDP5Y2023.DP05-Data.csv            # Census Demographic data
│   │   └── [Intermediate Filtered Datasets]
│   │
│   ├── id_eda/                        # Exploratory Data Analysis
│   │   ├── figures/                   # Generated plots and figures
│   │   ├── notebooks/                 # Additional EDA notebooks
│   │   ├── EDA_LOGIC.ipynb            # Core classification logic development
│   │   ├── EDA_LOGIC_README.md        # Documentation for logic
│   │   ├── EDA_README.md              # General EDA documentation
│   │   ├── Q6_Socioeconomic_Disparity.ipynb # Socioeconomic analysis
│   │   ├── poc.txt                    # Proof of concept notes
│   │   └── .gitignore                 # EDA-specific gitignore
│   │
│   ├── BASE_QUESTIONS.ipynb           # MAIN DELIVERABLE: Answers Q1-Q7
│   ├── project_definition.md          # Project scope and definition
│   ├── research.md                    # Background research notes
│   ├── requirements.txt               # Python dependencies
│   └── README.md                      # Project Documentation
│
├── dataset-documentation/
│   └── DATASETDOC-fa25.md             # Detailed dataset metadata
└── LICENSE
```

## Interactive Dashboard
The project includes a Streamlit dashboard for exploring the data dynamically. 

### Live Demo
**[View the Dashboard Website](#)** *(https://mafederalgranttracker.streamlit.app)*

*   **Location:** [`fa25-team-a/dashboard`](fa25-team-a/dashboard )
*   **To Run:** 
    ```bash
    cd fa25-team-a/dashboard
    streamlit run app.py
    ```
*   **Features:** Interactive maps of funding cuts, agency-level breakdowns, and specific award lookups.

## Key Questions Answered (BASE_QUESTIONS.ipynb)
* Q1: Which federal grants to Massachusetts have been cancelled since the start of the current administration?
* Q2: Which federal grants to Massachusetts have been rescinded (funds awarded and later clawed back)?
* Q3: What is the total dollar amount of cancelled and rescinded federal grants?
* Q4: What proportion of the state’s total awarded federal funding has been cancelled or rescinded?
* Q5: Are there particular awardees, municipalities, or regions that have been especially hard hit?
* Q6: Are grant terminations disproportionately harming any particular demographic group?
* Q7: Which federal agencies have cancelled the most funding?

## How To Use
Follow these steps to set up the environment and run the analysis.

1. **Clone the Repository**
   ```bash
   git clone https://github.com/BU-Spark/ds-markey-grants.git
   cd ds-markey-grants
   ```

2. **Set Up Virtual Environment**
   ```bash
   # Create environment (using conda)
   conda create -n markey-grants python=3.9
   conda activate markey-grants
   ```

3. **Install Requirements**
   ```bash
   pip install -r fa25-team-a/requirements.txt
   ```

4. **Download Data**
   Ensure the data files are located in the [`fa25-team-a/data`](fa25-team-a/data ) folder.
   *Note: Large raw CSV files may not be tracked in Git. Please refer to the shared team drive or download fresh data from USAspending.gov.*

5. **Run Notebooks**
   ```bash
   jupyter lab
   ```
   * Open `BASE_QUESTIONS.ipynb` to view the final analysis and visualizations.
   * Open `EDA_LOGIC.ipynb` to explore the underlying classification logic.

## Methodology
Since federal data does not explicitly flag "Rescissions" vs "Cancellations" in a standardized way, we developed a logic-based classification system (detailed in `EDA_LOGIC.ipynb`):

### Classification Logic
We classify every award into one of the following categories based on its final state:

*   **🔴 CANCELLATION**
    *   *Logic:* Final Cumulative Obligation <= 0 **AND** Total Outlays = $0.
    *   *Meaning:* The grant was terminated before any money left the treasury.

*   **🟠 RESCISSION**
    *   *Logic:* Final Cumulative Obligation <= 0 **AND** Total Outlays > $0.
    *   *Meaning:* Money was spent, but the remaining balance was clawed back, reducing the award to zero.

*   **🟡 PARTIAL RESCISSION**
    *   *Logic:* Final Balance > 0, but negative transactions exist.
    *   *Meaning:* The award is still active, but funding was reduced.

## Handoff & Future Work

### For the Next Student Team
**What We Have Done:**
*   Established a "Forensic Data Pipeline" that ingests raw USAspending transactions and classifies them.
*   Developed the "Outlay-Aware" logic to distinguish between clerical errors and real funding cuts.
*   Created `BASE_QUESTIONS.ipynb` which answers the client's core 7 questions.
*   Built a prototype Streamlit dashboard (`dashboard/app.py`) for client use.

**Next Tasks:**
1.  **Automate Data Ingestion:** Create a script to automatically fetch the latest daily update from USAspending to replace the manual download process.

2.  **Entity Resolution:** Implement fuzzy matching for recipient names (e.g., "MassDOT" vs "MA Dept of Transportation") to improve aggregation accuracy.

3.  **Dashboard Deployment:** Refine the Streamlit app for deployment on a hosted server (e.g., Streamlit Cloud or Heroku) for the client to access remotely.

4.  **Historical Benchmarking:** Expand the dataset to 10 years to establish a "baseline" rate of de-obligations, helping to prove statistical significance of current cuts.

**Guidance for Efficient Start:**
1.  **Start Here:** Open `id_eda/EDA_LOGIC.ipynb`. This is the "brain" of the project. Understand how `classify_and_explain` works before touching anything else.

2.  **Review Results:** Look at `BASE_QUESTIONS.ipynb` to see the current numbers and graphs we presented to the client.

3.  **Check the Dashboard:** Run `streamlit run fa25-team-a/dashboard/app.py` to see the current state of the UI. The code is modularized in `dashboard/src`, so you can easily add new pages.

## Contributors

### Client
*   **Office of Senator Ed Markey**
*   **Liam Horsman** (Regional Director)

### Project Team (DS701 Fall 2025 Team A)
*   **Alex Shah** (0xalexshah)
*   **Yerun Zhou** (leaner47)
*   **Sophie Shan** (sophies8)
*   **Pratik Tribhuwan** (pratrt141098)
*   **Deep Patel** (DPatel03)
*   **Richard O'Keefe** (rhokee)

### Boston University Spark!
*   **BU Spark! DS701 Tools For Data Science Project**

## References and Data Sources

*   **[USAspending.gov](https://www.usaspending.gov/)**: The official source of accessible, searchable, and reliable spending data for the U.S. Government.
    *   *Specific Dataset:* Assistance Prime Transactions (Custom Download).
*   **[US Census Bureau](https://data.census.gov/)**: American Community Survey (ACS) 5-Year Estimates (2023).
    *   *Specific Dataset:* ACS Demographic and Housing Estimates (DP05).
*   **[Federal Grant Lifecycle](https://www.grants.gov/learn-grants/grant-lifecycle)**: Documentation on the stages of federal funding used to inform our classification logic.
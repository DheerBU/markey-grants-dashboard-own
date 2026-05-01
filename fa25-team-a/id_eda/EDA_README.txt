# Team A — Exploratory Data Analysis (EDA)
**Federal Grant Cancellation & Rescission Tracking Project**  
*Senator Ed Markey’s Office | Fall 2025 | Spark! @ BU CDS*

---

## Overview
This folder contains the **Exploratory Data Analysis (EDA)** conducted by Team A for the Federal Grant Cancellation and Rescission Tracking project.  
Each team member completed an independent EDA focusing on specific aspects of the dataset while following a shared data-cleaning and analysis framework.

The goal of the EDA phase was to:
- Understand the structure and quality of the **USAspending Assistance Prime Transactions** data for Massachusetts (FY2021–FY2025).
- Identify and classify awards that were **cancelled** or **rescinded**, based on transaction histories and disbursement (outlay) data.
- Quantify the total **dollar impact** and **number of awards affected**.       

---

## 👥 Team EDA Contributions
Each team member completed their own EDA notebook as well, focusing on different analytical priorities and approaches. 
All individual EDA files are available either in this GitHub repository branch (Team_A_branch) or on the shared Google Drive folder.

| Team Member | Description |
|--------------|--------------|
| **Alex** | Grant Cancellation vs Rescission EDA Identification. |
| **Pratik** | Grant Cancellation vs Rescission EDA Identification. |
| **Richard** | Grant Dollar Amount EDA |
| **Yerun** | Geographical Data EDA. |
| **Sophie** | Impacted Organizations and Businesses EDA |
| **Deep** | Grant Cancellation vs Rescission EDA Identification. |


---

## Summary of EDA Identification Work
- Implemented the **outlay-aware classification framework** distinguishing whether funds were withdrawn **before** or **after disbursement**.
- Classified 43,933 awards into:
  - **Rescinded:** 6,238  
  - **Cancelled:** 4,566  
  - **Partial rescissions:** 5,900  
  - **Administrative adjustments:** 394  
  - **No de-obligation:** 26,835
- Found that **8.7% of all awarded dollars ($14.6B)** were later withdrawn.
- Most de-obligations came from **partial rescissions**, meaning funds were reduced rather than fully terminated.

---

## 📂 Data Access
Due to GitHub’s file-size limits, the large dataset is stored on the shared **Team A Google Drive**:

> `Assistance_PrimeTransactions_2025-10-09_H19M31S57_1.csv`  
> [https://drive.google.com/drive/folders/1xBVABuDP8oMmIHJlyerj58w_FyYXrLHe?usp=drive_link]

To reproduce results:
1. Download the dataset from Drive.  
2. Place it in your local folder:  
   `fa25-team-a/id_eda/`  
3. Open and run the notebook `eda_final.ipynb`.
---

## 📎 References
- [USAspending.gov](https://www.usaspending.gov) — Assistance Prime Transactions data.
- Spark! @ BU CDS — Fall 2025 Project Guidelines.
- Project Drive Folder — contains shared data and supporting materials.

---

*Prepared by Team A — Fall 2025*  
**Senator Ed Markey’s Office: Federal Grant Cancellation Tracking Project**

## Summary:

To ensure each member of our team has a foundational understanding of the data for this project, we each performed our own exploratory data analysis. Every person has their own insights, things they will naturally prioritize, or want to investigate. 

We explored grant transactions based on a county, city, and organizational level. We also analyzed how many values were missing, which columns had significant data missing, numerical distributions of variables, and outlay vs obligated ratio. With this, we found several important insights for our next steps: 

- we need to investigate how to properly calculate the chain of transactions to determine if a grant was actually cancelled or rescinded, or just decreased in amount
- we must find an elegant solution for multiple recipients or redacted grant recipients as those affect total amounts of money given but give no data about which organizations they are from
- some data such as recipient_city-name and other columns we will need for analytics are missing or incomplete, so it needs to be supplemented with API data

## Key Insights

Two critical insights emerged from the analysis:

**Negative Financial Values Reveal Complex Transactional Adjustments**

The presence of negative values in financial columns is not a data error. Instead, it points to complex adjustment and correction mechanisms in the funding process. These scenarios include:

- Negative obligated amounts with positive outlayed amounts.
- Positive obligated amounts with negative outlayed amounts.
- Near-zero obligated amounts with negative outlayed amounts.

These likely represent legitimate financial activities such as:

- **De-obligation**: Cancellation or reduction of previously committed funds.
- **Clawbacks or Refunds**: Return of previously outlayed funds.
- **Data Corrections**: Adjustments to correct erroneous entries.

> Note: Discarding these values would lead to the loss of crucial information about funding adjustments, project modifications, and contract amendments.


## Directory:

[Link to our team EDA in github: fa25-team-b/eda](https://github.com/BU-Spark/ds-markey-grants/tree/TeamB/fa25-team-b/eda)

- Each team member has their own folder with their contributions
    - samgibson-eda:
        - ‘eda-client-dataset.ipynb’ has Sam Gibson’s EDA contributions
            - Dataset Statistics: contains basic data exploration is done to see dimensions, description, etc.
            - Value Investigation: more detailed looks at what values are missing and investigating why
            - Intro Visualizations: basic data visuals, not final graphs for client. visuals on comparisons of rescinded vs cancelled grants, organizations and cities with the most grant transaction activity, and money given by year from the federal government.
    - Aijia-eda:
        - File EDA_Aijia.ipynb has Aijia Zhang’s EDA contributions
        - This file includes basic data exploration and visualizations of the counties most affected by grant terminations.
        - Such as county-level visualizations and basic dataset analysis
    - Maxine-eda.ipynb:
        - File Maxine-eda.ipynb has Xinxin Yu’s EDA contributions
        - This file EDA followed four main steps:
        1. **Data Loading & Preprocessing**: Loaded the dataset and performed an initial assessment of its structure. This included reviewing column definitions, data types, and null value counts. Handled missing values in key numerical columns via zero-imputation.
        2. **Descriptive Statistical Analysis**: Analyzed core financial metrics (`total_obligated_amount`, `total_outlayed_amount`) to understand the scale and distribution of financial figures.
        3. **Anomaly Investigation**: Conducted a deep dive into an unusual finding: negative values for obligated and outlayed amounts. Identified and visualized the recipients and awarding agencies associated with these anomalies to understand their distribution.
        4. **Relationship Exploration**: Explored relationships between categorical variables (e.g., awarding agency, recipient) and negative financial data to identify potential patterns and guide further analysis.
    - puchenliu-eda:
        - File puchenliu-eda contains Puchen Liu’s EDA and Data Engineering contributions.
        - Built a **data engineering pipeline** including automated scripts for data retrieval (`download_grants.py`, `download_transactions.py`, `download_ma_city_fips.py`) and a merging workflow (`combine_awards.py`) integrating award, transaction, and geographic FIPS data.
        - Implemented **rule-based classification logic** for cancelled and rescinded grants in `analyze_awards.py`:
            - Cancelled → `action_type == 'revision' and transaction_amount == 0`
            - Rescinded → `transaction_amount < 0`
        - Conducted **quantitative impact analysis**, calculating annual proportions of cancelled/rescinded funding and producing **Top-10 agency and recipient rankings** by total impact.
        - Extended EDA to a **geographic and demographic level**, linking data with Massachusetts FIPS and Census datasets to identify regional and socio-economic disparities.
        - Provided the **technical and analytical backbone** for the team’s EDA, ensuring that all analyses are reproducible, auditable, and scalable — complementing the visualization and statistical insights from other team members.
        - **File Descriptions:**
            - `puchenliu-eda.ipynb`: Summary notebook compiling visuals, results, and key insights from all analyses.
            - `analyze_awards.py`: Defines rule-based logic for identifying cancelled/rescinded grants and performs annual and categorical impact analysis.
            - `combine_awards.py`: Merges award, transaction, and geographic datasets into one unified, cleaned dataset for EDA and modeling.
            - `analyze_geography.py`: Explores spatial and demographic patterns using Massachusetts FIPS and Census data.
            - `download_grants.py`: Retrieves raw grant data from USAspending.gov APIs.
            - `download_transactions.py`: Fetches transaction-level financial records for all Massachusetts grants.
            - `download_ma_city_fips.py`: Downloads and formats Massachusetts city FIPS codes for geographic mapping.
    - Kris:
        -   File Kris-eda has Zilong Tu's EDA contributions.
        -   This file can be seperated into 3 parts: (1) Data Loading & Cleaning, (2) Basic information and Time frame analysis, (3) EDA
        -   For EDA specifically, I conducted "Grant Type Classification", "Agency Impact", "Trend Analysis" and "Key insights" each with its own visualization.
        -   The idea of my EDA was to mainly understanding what will our result might look alike, and to have a brief idea on what area we could be focuing on later. Also, by using the datasets provided, I realize the needed next step would be Cleaning the Dataset we had and Gathering the Extra Dataset we need. 
        -   The Dataset I used: USASpending MA list for BU Spark 7.30.2025. 
        -   Cancelled vs. Rescinded classification: total_obligated_amount<0 for Rescinded, and total_obligated_amount = 0 for Cancelled. ( A simplified version of Maxine's Finding)

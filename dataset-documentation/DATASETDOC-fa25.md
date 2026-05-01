***Project Information*** 

* What is the project name?  

  **Federal Grant Cancellation & Rescission Tracking (Massachusetts)**
* What is the link to your project’s GitHub repository?   
  **https://github.com/BU-Spark/ds-markey-grants.git**
* What is the link to your project’s Google Drive folder?  
  **https://drive.google.com/drive/folders/1GoH8gjpDlK_q0IOzIcW1FpT6fTRrCDVt**
* In your own words, what is this project about? What is the goal of this project? 

  **This project analyzes federal assistance data to track, classify, and visualize the reduction of federal funding to Massachusetts entities following the 2025 presidential transition. The goal is to distinguish between "cancellations" (grants terminated before spending) and "rescissions" (funds clawed back after obligation) to provide actionable intelligence for Senator Markey's office regarding the impact on state agencies, municipalities, and non-profits.**

* Who is the client for the project?  
  **The Office of Senator Ed Markey**
* Who are the client contacts for the project?  
  **Client in Mention: Liam Horsman**
* What class was this project part of?

  **Tools For Data Science - DS701**

***Dataset Information***

* What data sets did you use in your project? Please provide a link to the data sets, this could be a link to a folder in your GitHub Repo, Spark\! owned Google Drive Folder for this project, or a path on the SCC, etc. 

  1. **USAspending.gov Assistance Prime Transactions:** Custom download covering FY2021–FY2025 for Massachusetts recipients. 
  2. **US Census Bureau ACS 5-Year Estimates (2023):** Tract-level demographic data accessed via API.


  **https://github.com/BU-Spark/ds-markey-grants/tree/Team_A_branch/fa25-team-a/data**
* Please provide a link to any data dictionaries for the datasets in this project. If one does not exist, please create a data dictionary for the datasets used in this project. **(Example of data dictionary)**   
  * **USAspending Data Dictionary:** [Official USAspending Data Dictionary](https://www.usaspending.gov/data-dictionary)
  * **Census ACS Data Dictionary:** [Census Bureau API Variables](https://api.census.gov/data/2023/acs/acs5/variables.html)
  * **Our Data folder:** 
  https://github.com/BU-Spark/ds-markey-grants/tree/Team_A_branch/fa25-team-a/data

* What keywords or tags would you attach to the data set?  
  * Domain(s) of Application: **Civic Tech, Budget, Public Policy**
  * **Federal Grants, Rescission, Cancellation, Massachusetts, Demographics, Equity, Analysis, **

*The following questions pertain to the datasets you used in your project.*   
*Motivation* 

* For what purpose was the dataset created? Was there a specific task in mind? Was there a specific gap that needed to be filled? Please provide a description. 

  **The primary dataset (USAspending) exists for federal transparency. However, our specific processed version was created to fill a gap in reporting: standard federal data does not clearly distinguish between "administrative adjustments," "cancellations," and "rescissions." We created this dataset to programmatically infer these categories using transaction history and outlay data.**

*Composition*

* What do the instances that comprise the dataset represent (e.g., documents, photos, people, countries)? Are there multiple types of instances (e.g., movies, users, and ratings; people and interactions between them; nodes and edges)? What is the format of the instances (e.g., image data, text data, tabular data, audio data, video data, time series, graph data, geospatial data, multimodal (please specify), etc.)? Please provide a description.  

  **The instances are tabular rows representing individual federal financial assistance transactions (obligations or de-obligations). These are aggregated into "Awards" (unique grants).**
* How many instances are there in total (of each type, if appropriate)?  
  * **Transactions:** ~133,000 rows
  * **Unique Awards:** ~44,000 awards

   **Filtered for 2025:**
  * **Transactions:** 19,079 rows
  * **Unique Awards:** 13,498 awards


* Does the dataset contain all possible instances or is it a sample (not necessarily random) of instances from a larger set? If the dataset is a sample, then what is the larger set? Is the sample representative of the larger set? If so, please describe how this representativeness was validated/verified. If it is not representative of the larger set, please describe why not (e.g., to cover a more diverse range of instances, because instances were withheld or unavailable).  

  **The intial dataset is a complete subset of all prime assistance transactions where the "Place of Performance" or "Recipient State" is Massachusetts, for the fiscal years 2021 through 2025. However, the filtered dataset, looks only at the fiscal year 2025, as request by our client and for our base questions.**

* What data does each instance consist of? “Raw” data (e.g., unprocessed text or images) or features? In either case, please provide a description.   

  **Each instance contains:** 
  
  **Financial fields (`federal_action_obligation`, `total_outlayed_amount`, `cumulative_obligation`, `is_deobligation_tx`, `neg_date`)**
  
  **Dates (`action_date`, `action_date_fiscal_year`)**
  
  **Identifiers (`award_id`, `cfda_title`, `action_type_code`, `action_type_description`, `assistance_award_unique_key`, `award_id_fain	`, `awarding_agency_name`, `awarding_sub_agency_name`, `funding_agency_name`, `cfda_title`)**
  
  **Recipient info (`recipient_name`, `recipient_city`)**

* Is there any information missing from individual instances? If so, please provide a description, explaining why this information is missing (e.g., because it was unavailable). This does not include intentionally removed information, but might include redacted text.   

  **Explicit "Cancellation" flags (Modification Codes E/F) are often reserved for internal government systems and are not consistently available in the public download. We infer these statuses based on financial patterns. This is an underlying motive behind our project, hence the vital process of developing cancellation and rescission detection logic.**
* Are there recommended data splits (e.g., training, development/validation, testing)? If so, please provide a description of these splits, explaining the rationale behind them  
  **N/A - This is an analytical project, not a predictive machine learning model requiring train/test splits.**

* Are there any errors, sources of noise, or redundancies in the dataset? If so, please provide a description.  

  **Yes. Federal agencies often issue "Correction" records which duplicate previous transactions with minor fixes. We handle this by sorting by `last_modified_date` and deduplicating or aggregating cumulative sums. Additionally, agencies do not have a strict deadline for updating new transactions. A public announcement could be made, but the USAspending API might not be updated until weeks or even months later.**

* Is the dataset self-contained, or does it link to or otherwise rely on external resources (e.g., websites, tweets, other datasets)? If it links to or relies on external resources,   
  **It relies mainly on the US Census API, but also the Census Data for the demographic analysis portion (Question 6).**

* Does the dataset contain data that might be considered confidential (e.g., data that is protected by legal privilege or by doctor-patient confidentiality, data that includes the content of individuals’ non-public communications)? If so, please provide a description.   

  **No. All data is sourced from public government repositories. However, the data is often not updated immediately or announced, hence agencies being affected or losing money without warning.**

* Does the dataset contain data that, if viewed directly, might be offensive, insulting, threatening, or might otherwise cause anxiety? If so, please describe why.  

  **It is possible such data could cause cases of anxiety or concern. Specifically, the data shows extremely large transaction data, reflecting cuts of millions to billions of dollars. Generally, we would turn toward saying no, however, due to the fact that most of the funding cuts are severe and affect a variety of populations and agencies, we lean to suggesting that the data could cause stress**

* Is it possible to identify individuals (i.e., one or more natural persons), either directly or indirectly (i.e., in combination with other data) from the dataset? If so, please describe how.   

  **Generally, this would NOT be the case. Recipients are organizations, state agencies, or companies. Grants to individuals are typically aggregated or redacted by USAspending before public release. However, once recipients and organizations, stata agencies, and companies, further research could be done indirectly to identify relevant individuals affected.
  **
* Dataset Snapshot, if there are multiple datasets please include multiple tables for each dataset. 

| Size of dataset | ~450 MB (Raw CSV) |
| :---- | :---- |
| Number of instances | ~133,000 Transactions |
| Number of fields  | ~35 Columns (Filtered from original 80+) |
| Labeled classes | CANCELLATION, RESCISSION, PARTIAL_RES_CUM_POS, ADMIN_ADJ, NO_DEOBLIGATION |
| Number of labels  | 5 |

  
*Collection Process*

* What mechanisms or procedures were used to collect the data (e.g., API, artificially generated, crowdsourced \- paid, crowdsourced \- volunteer, scraped or crawled, survey, forms, or polls, taken from other existing datasets, provided by the client, etc)? How were these mechanisms or procedures validated?  

  **Data was collected via the USAspending.gov "Custom Award Data Download" tool, filtering for Assistance Prime Transactions in MA for FY21-25. The same was done for the census data, filtering for ACS 5-year intervals since 2023 of census date, which was the most recent and applicable update of census data that we could comapre to.**

* If the dataset is a sample from a larger set, what was the sampling strategy (e.g., deterministic, probabilistic with specific sampling probabilities)?  

  **Deterministic filtering by state (MA) and fiscal year.**

* Over what timeframe was the data collected? Does this timeframe match the creation timeframe of the data associated with the instances (e.g., recent crawl of old news articles)? If not, please describe the timeframe in which the data associated with the instances was created. 

  **The data covers federal actions from Oct 1, 2020 (start of FY21) to present 2025. Data prior to 2025 was mainly used to compare 2025 trends to past year trends, as asked for by our client, Liam Horsman. However, our dataset is currently filtered for 2025 (Jan 20th 2025, onwards).**

*Preprocessing/cleaning/labeling* 

* Was any preprocessing/cleaning/labeling of the data done (e.g., discretization or bucketing, tokenization, part-of-speech tagging, SIFT feature extraction, removal of instances, processing of missing values)? If so, please provide a description. If not, you may skip the remaining questions in this section.   

  **Yes. We performed:**
  1. **ID Normalization:** Creating a robust `award_id` from multiple candidate columns.
  2. **Cumulative Sums:** Calculating the running total of obligations per award over time.
  3. **Classification:** Labeling awards based on whether they ended at $0 (Cancellation) or had positive outlays before being reduced (Rescission).
* Were any transformations applied to the data (e.g., cleaning mismatched values, cleaning missing values, converting data types, data aggregation, dimensionality reduction, joining input sources, redaction or anonymization, etc.)? If so, please provide a description. 

  **Dates were converted to datetime objects. Negative transaction flags were created. Census tract demographics were joined based on recipient location.**

* Was the “raw” data saved in addition to the preprocessed/cleaned/labeled data (e.g., to support unanticipated future uses)? If so, please provide a link or other access point to the “raw” data, this could be a link to a folder in your GitHub Repo, Spark\! owned Google Drive Folder for this project, or a path on the SCC, etc.  

  **Yes, the raw CSV from USAspending is preserved in the `data/raw` folder.**

* Is the code that was used to preprocess/clean the data available? If so, please provide a link to it (e.g., EDA notebook/EDA script in the GitHub repository). 
  **Yes, see `id_eda/EDA_LOGIC.ipynb` (for core classification logic) and `BASE_QUESTIONS.ipynb` (for analysis) in the repository.**

*Uses* 

* What tasks has the dataset been used for so far? Please provide a description.  

  **1. Reporting:** It has been used to generate a report for Senator Markey detailing the total dollar amount and specific programs affected by federal funding cuts since Jan 20, 2025.
  **2. Interactive Dashboarding:** The processed data feeds into a Streamlit application (`dashboard/app.py`) allowing the client to dynamically explore funding reductions by municipality and agency.
  **3. Trend Analysis:** The data has been used to visualize spikes in de-obligations and compare current cancellation rates against historical baselines.

* What (other) tasks could the dataset be used for?  

  **It could be used to analyze the efficiency of grant spending, the geographic distribution of federal aid in MA, or to train models to predict which types of grants are most at risk of rescission. However, training models could prove to be complex depending on the amount of available data, and depending on the approach, whether a supervise or unsupervised aproach is most appropriate.**

* Is there anything about the composition of the dataset or the way it was collected and preprocessed/cleaned/labeled that might impact future uses?   

  **The "Rescission" and "Cancellation" labels are in reality, inferred. Future users should be aware that without internal agency modification codes, this is a high-confidence estimate rather than a confirmed administrative status.**

* Are there tasks for which the dataset should not be used? If so, please provide a description.  
  **It should not be used to audit individual penny-perfect accounting for legal purposes, as public data can have reporting lags compared to internal agency ledgers.**

*Distribution*

* Based on discussions with the client, what access type should this dataset be given (eg., Internal (Restricted), External Open Access, Other)?
  **External Open Access (The underlying data is public; the analysis code is open source). It should remain this way.**

*Maintenance* 

* If others want to extend/augment/build on/contribute to the dataset, is there a mechanism for them to do so? If so, please provide a description. 
  **Users can download newer extracts from USAspending.gov and run the provided preprocessing scripts to update the analysis.**

*Other*

* Is there any other additional information that you would like to provide that has not already been covered in other sections?
  **N/A**
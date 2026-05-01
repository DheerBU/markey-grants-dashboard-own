***Project Information*** 

* What is the project name?
  * Ed Markey Grants
* What is the link to your project’s GitHub repository?
  * https://github.com/BU-Spark/ds-markey-grants
* What is the link to your project’s Google Drive folder? \*\**This should be a Spark\! Owned Google Drive folder \- please contact your PM if you do not have access\*\**
  * https://drive.google.com/drive/u/2/folders/1RIAgmo6Jzz0iy1bolOrueoQ0mAo-CD6L
* In your own words, what is this project about? What is the goal of this project?
  *  The goal of this project is to analyze federal grant rescissions and cancellations to Massachusetts, and determine which communities, demographics, agencies, and institutions are most heavily impacted. This is so that the state legistlators can properly reallocate funding to support those that need extra funding to compensate for the funds lost from the federal government. 
* Who is the client for the project?
  *  Senator Ed Markey's office
* Who are the client contacts for the project?
  *   Liam Horsman
* What class was this project part of?
  * DS701

***Dataset Information***

* What data sets did you use in your project? Please provide a link to the data sets, this could be a link to a folder in your GitHub Repo, Spark\! owned Google Drive Folder for this project, or a path on the SCC, etc.
  * https://www.usaspending.gov/search?hash=d768f8a862d73580cdf9ce59b417ecc3
  * https://www.census.gov/data/developers/data-sets/decennial-census.html
* Please provide a link to any data dictionaries for the datasets in this project. If one does not exist, please create a data dictionary for the datasets used in this project.
  * https://www.notion.so/Columns-definition-27b71c14789380e0aa31eedfce1e9b86?source=copy_link  
* What keywords or tags would you attach to the data set?  
  * Government, Data Analysis, Federal Funding, Federal Grants, Cancellation, Rescission, Summarization
  * Health, Education, Housing, Budget, Fedaral Government, Funding, Income levels, Minority Groups

*The following questions pertain to the datasets you used in your project.*   
*Motivation* 

* For what purpose was the dataset created? Was there a specific task in mind? Was there a specific gap that needed to be filled? Please provide a description.
  * The USA spending database is legally required as the government is obligated to post information about federal grant spending. While some specific columns are private/ classified, the rest of the data is accessable and created due to that regulation. This allows for some level of transparency to the public about what grants the federal government are creating or cutting. 

*Composition*

* What do the instances that comprise the dataset represent (e.g., documents, photos, people, countries)? Are there multiple types of instances (e.g., movies, users, and ratings; people and interactions between them; nodes and edges)? What is the format of the instances (e.g., image data, text data, tabular data, audio data, video data, time series, graph data, geospatial data, multimodal (please specify), etc.)? Please provide a description.
  * API has transaction level data, so each row would be a specific transaction in the grant history
  * GUi has grant overall transaction, so each row is a final/ current state of a grant
* How many instances are there in total (of each type, if appropriate)?
  * it is constantly updating, not static data
* Does the dataset contain all possible instances or is it a sample (not necessarily random) of instances from a larger set? If the dataset is a sample, then what is the larger set? Is the sample representative of the larger set? If so, please describe how this representativeness was validated/verified. If it is not representative of the larger set, please describe why not (e.g., to cover a more diverse range of instances, because instances were withheld or unavailable).
  * This is the full dataset, we pulled specific years for our analysis but the database has grant information from the past two decades. 
* What data does each instance consist of? “Raw” data (e.g., unprocessed text or images) or features? In either case, please provide a description.
  * Full description here: https://www.notion.so/Columns-definition-27b71c14789380e0aa31eedfce1e9b86?source=copy_link 
* Is there any information missing from individual instances? If so, please provide a description, explaining why this information is missing (e.g., because it was unavailable). This does not include intentionally removed information, but might include redacted text.
  *  No information was missing from USA spending for its purpose, joined with Census data for analysis purposes only. 
* Are there recommended data splits (e.g., training, development/validation, testing)? If so, please provide a description of these splits, explaining the rationale behind them
  * N/A
* Are there any errors, sources of noise, or redundancies in the dataset? If so, please provide a description.
  * City names needed to be cleaned, as some were formatted inconsistently or listed neighborhood isntead of the broader city; i.e. Fenway or Allston instead of Boston
* Is the dataset self-contained, or does it link to or otherwise rely on external resources (e.g., websites, tweets, other datasets)? If it links to or relies on external resources,   
  * Are there guarantees that they will exist, and remain constant, over time;
    * The USA spending database and the US Census data are both owned by the federal government. During our project the government was shut down for a month, and we lost access to the data. This is definitely something to consider while creating future projects. 
  * Are there official archival versions of the complete dataset (i.e., including the external resources as they existed at the time the dataset was created)?
    * We have not seen official archived versions of the data, we saved a copy for ourselves for the project, which was necessary because of the government shutdown. 
  * Are there any restrictions (e.g., licenses, fees) associated with any of the external resources that might apply to a dataset consumer? Please provide descriptions of all external resources and any restrictions associated with them, as well as links or other access points as appropriate.
    * N/A  
* Does the dataset contain data that might be considered confidential (e.g., data that is protected by legal privilege or by doctor-patient confidentiality, data that includes the content of individuals’ non-public communications)? If so, please provide a description.
  *  No, this is all data posted by the federal government, anything classified is redacted before the public views it. 
* Does the dataset contain data that, if viewed directly, might be offensive, insulting, threatening, or might otherwise cause anxiety? If so, please describe why.
  *  This data could cause controversy as it is inherently political, federal spending will always be a topic of political debate and needs to be discussed and handled gracefully. 
* Is it possible to identify individuals (i.e., one or more natural persons), either directly or indirectly (i.e., in combination with other data) from the dataset? If so, please describe how.
  *   From USA spending data no, data is about federal grants, no individual is directly invovled. US Census data possibly if combined with other datasets beyond our scope for this project. 
* Dataset Snapshot, if there are multiple datasets please include multiple tables for each dataset. 
  * <img width="2386" height="1308" alt="image" src="https://github.com/user-attachments/assets/92d5771d-bd1d-43c3-87b4-47c6e5a03cf8" />


*Collection Process*

* What mechanisms or procedures were used to collect the data (e.g., API, artificially generated, crowdsourced \- paid, crowdsourced \- volunteer, scraped or crawled, survey, forms, or polls, taken from other existing datasets, provided by the client, etc)? How were these mechanisms or procedures validated?
  *  The USA spending data can be accessed through the website GUI or API. 
* If the dataset is a sample from a larger set, what was the sampling strategy (e.g., deterministic, probabilistic with specific sampling probabilities)?
  *  N/A
* Over what timeframe was the data collected? Does this timeframe match the creation timeframe of the data associated with the instances (e.g., recent crawl of old news articles)? If not, please describe the timeframe in which the data associated with the instances was created. 
  *  The data was pulled from the USA spending database in late September, the government shutdown prevented a more updated version to be collected until end of project. To create future analysis, fresh data can be pulled and ran through the projects. 

*Preprocessing/cleaning/labeling* 

* Was any preprocessing/cleaning/labeling of the data done (e.g., discretization or bucketing, tokenization, part-of-speech tagging, SIFT feature extraction, removal of instances, processing of missing values)? If so, please provide a description. If not, you may skip the remaining questions in this section.
  *  Yes, preprocessing of data is specific to each Team's project (Team A and B respoectively). Specific information about each team's preprocessing can be found in each team's documentaiton. 
* Were any transformations applied to the data (e.g., cleaning mismatched values, cleaning missing values, converting data types, data aggregation, dimensionality reduction, joining input sources, redaction or anonymization, etc.)? If so, please provide a description.
  *  Yes, specific information about each team's preprocessing can be found in Team A's or Team B's documentaiton. 
* Was the “raw” data saved in addition to the preprocessed/cleaned/labeled data (e.g., to support unanticipated future uses)? If so, please provide a link or other access point to the “raw” data, this could be a link to a folder in your GitHub Repo, Spark\! owned Google Drive Folder for this project, or a path on the SCC, etc.
  *  N/A
* Is the code that was used to preprocess/clean the data available? If so, please provide a link to it (e.g., EDA notebook/EDA script in the GitHub repository). 
  *  Yes, Team A and B for this project each contributed their own EDA processes availaible in their respective project repositories. 
  
*Uses* 

* What tasks has the dataset been used for so far? Please provide a description.
  * This data has been used to analyze federal funding cuts to Massachusetts and which agencies/ demographics have been most heavily impacts. 
* What (other) tasks could the dataset be used for?
  *  This dataset could investigate the same questions for other states or dive deeper into investigating specific grant cancellations or rescissions. There is a wide range of ways to further explore this data.
* Is there anything about the composition of the dataset or the way it was collected and preprocessed/cleaned/labeled that might impact future uses?
  *  Only concern is availability of the data from the federal government, any shutdowns or change of GUI or API could impact composition/ collection. 
* Are there tasks for which the dataset should not be used? If so, please provide a description.
  *  N/A

*Distribution*

* Based on discussions with the client, what access type should this dataset be given (eg., Internal (Restricted), External Open Access, Other)?
  *  External Open Access

*Maintenance* 

* If others want to extend/augment/build on/contribute to the dataset, is there a mechanism for them to do so? If so, please provide a description. 
  *  No, USA spending and US Census are federal databases, if future projects want to contribute to specific team's analysis refer to speciific project readmes. 

*Other*

* Is there any other additional information that you would like to provide that has not already been covered in other sections?
  *  N/A

[Background Research](https://docs.google.com/document/d/1EBY92xBWf_vkp5pSpQDyNXVOSStCgC0JwO72YYbDd5E/edit?usp=sharing)  

## **Background research/Context:**

[**1\. Center on Budget and Policy Priorities: “Pocket Rescissions” Are Illegal**](https://www.cbpp.org/research/federal-budget/pocket-rescissions-are-illegal?utm_source=chatgpt.com)  
This report explains that “pocket rescissions” — late rescission requests designed to let funds expire before Congress acts — are unconstitutional and violate the Impoundment Control Act (ICA). It also notes that the Trump Administration has already illegally withheld billions in funds.  
**Use**: Helps the team understand the legal boundaries of rescissions and reinforces that many funding cuts may be unlawful.

[**2\. Bipartisan Policy Center: Recissions 101**](https://bipartisanpolicy.org/explainer/rescissions-101/?utm_source=chatgpt.com)  
Provides a primer on rescissions under the ICA of 1974, outlining how Congress and the President can propose them, and the 45-day review rule. It also notes gray areas where legality has never been tested.  
**Use**: Serves as background for how rescissions legally work and clarifies the difference between legal and contested cancellation practices.

[**3\. USAspending.gov Q\&A (Data Dictionary & ActionType Codes)**](https://onevoicecrm.my.site.com/usaspending/s/question/0D5eq000010nJyoCAE/how-can-i-specifically-identify-whether-a-grant-has-been-cancelled-or-terminated-within-usaspendinggov)  
Explains how to detect grant cancellations or terminations in USAspending data. “C” \= revision, while ActionTypes like E, F, and N reflect different kinds of terminations/cancellations.  
**Use**: Provides the technical guidance needed to detect cancellations or rescissions in federal datasets via specific codes.

[**4\. USDA Reporting Guidance (Reporting a Change in Award Funding)**](https://www.nfc.usda.gov/FSS/ClientServices/FMS/DATA_Act/documents/USDA_Reporting_Instructions/ReportingChange_AwardFunding.pdf)  
Outlines how agencies must report cancellations, revisions, and de-obligations to USAspending. Cancellations are reported as negative obligations, ensuring the award remains in the system with a final $0 value.  
**Use**: Crucial for the team to understand how cancellations are recorded in federal reporting, ensuring accurate identification in the dataset.

[**5\. BU Spark: Making Sense of the Census**](https://buspark.io/documentation/project-guides/census_tutorial)  
Guide on using census data (Census API, IPUMS, NHGIS, Analyze Boston, etc.) and linking demographic information programmatically. Includes Python/R packages and block-level access guidance.  
**Use**: Enables the team to connect grant cancellations to demographic data, helping identify which Massachusetts communities are most impacted.

[**6\. EducationWeek: Trump Admin. Cancels Dozens More Grants**](https://www.edweek.org/policy-politics/trump-admin-cancels-dozens-more-grants-hitting-civics-arts-and-higher-ed/2025/09)  
Reports that dozens of education grants were canceled in September 2025, affecting civics, arts, history, and book distribution programs. Many schools remain uncertain about the continuation of their funding.  
**Use**: Illustrates real-world examples of cancellations and their ripple effects, giving context for education-sector impacts.

[**7\. Climate Change Portal: Attempted Cancellation of $23.3B in Clean Energy Grants**](https://climateprogramportal.org/2025/05/07/the-trump-administration-has-attempted-to-cancel-23-3-billion-in-clean-energy-grants/#:~:text=Building%20Resilient%20Infrastructure%20and%20Communities%20%28BRIC%29%20program,Resilient%20Infrastructure%20and%20Communities%20program.)  
Details frozen, proposed, and confirmed canceled grants in the clean energy space. Includes tracking of $1.5B in confirmed canceled projects, such as Idaho returning $24.6M and Ascend Elements returning $164M.  
**Use**: Offers a structured typology of cancellation statuses and concrete case examples in climate and energy grants.

[**8\. CAP: Mapping Federal Funding Cuts to U.S. Colleges and Universities**](https://www.americanprogress.org/article/mapping-federal-funding-cuts-to-us-colleges-and-universities/)  
Finds that over 4,000 grants have been targeted for termination across 600 universities, cutting $6.9–8.2 billion, with Massachusetts among the hardest hit. Includes detailed breakdowns by state and institution type.  
**Use**: Gives the team data on higher-ed cancellations, useful for both national context and Massachusetts-specific impacts.

[**9\. Mass.gov: Impact of Federal Funding Cuts on Massachusetts**](https://www.mass.gov/info-details/impact-of-federal-funding-cuts-on-massachusetts)  
Massachusetts state documentation that tracks how federal funding cuts are harming local services and programs.  
**Use**: Provides localized evidence directly tying cancellations to Massachusetts programs, supporting the project’s state-specific focus.

**10\. [Government watchdogs are making new tools to track spending and cuts : NPR](https://www.npr.org/2025/02/19/nx-s1-5301149/government-watchdogs-are-making-new-tools-to-track-spending-and-cuts)**  
	Article referencing contemporary attempts to track cuts  
	Use: Gives a baseline approach to go about this problem.

## **Data sources:**

[USAspending API](https://api.usaspending.gov/)

- [Documentation](https://www.nfc.usda.gov/FSS/ClientServices/FMS/DATA_Act/documents/USDA_Reporting_Instructions/ReportingChange_AwardFunding.pdf)  
- [Data Dictionary](https://www.usaspending.gov/data-dictionary)  
- Important for understanding *how* cancellations *should* appear in the data  
- The spending data is labeled with NAICS code, which classifies the spending by primary business activity. This will allow us to classify the grant cancellation impact by industry (education, agriculture, arts, etc…) See NAICS codes definitions: [http://census.gov/programs-surveys/economic-census/year/2022/guidance/understanding-naics.html](http://census.gov/programs-surveys/economic-census/year/2022/guidance/understanding-naics.html)  
- Another column labeled BusinessType in the Data Dictionary will be useful as well. 


[Understanding Census Data](https://buspark.io/documentation/project-guides/census_tutorial) 

Other areas of data, links provided in the Background section

- mass.gov   
  - Documentation on publishing how federal cuts impact Massachusetts programs  
- CAP, EducationWeek, CBPP, Bipartisan Policy Center  
  - These sources maintain data on rescissions and budget cuts  
  - Can be used to supplement validation, framing around equity and distributional impacts  
- University and Institution Records  
  - Higher education is a major recipient sector of funds, schools publish data on grant freezes and cuts. 

## **Approach to solution:**

The key will be to define the definition of grant cancellation and grant rescind.  
Once we identify the subsets of data, we can perform analysis on the data and create visualizations to represent the data.

Data Cleaning / Standardization

- Use the USAspending API and its resulting dataset to gather all federal grants awarded to Massachusetts since Jan 2025  
- Apply **ActionType codes** (C \= revision, E/F/N \= termination, cancellations), and negative obligation values to identify cancelled/rescinded grants   
- Cross-check with USDA reporting guidelines to ensure our filtering logic matches how cancellations and rescissions are officially reported

Classification of Grant Outcomes 

- Cancelled grant → promised funds not delivered   
- Rescinded grant → funds given but later taken back (negative amount)   
- Develop simple **rule-based** logic to classify our grants   
- Consider validating classification with a small hand-checked sample?

By $ amount:

- Track the cumulative value of cancelled and rescinded grants since Jan 2025  
- Break out results by size of awards? (Small \< $100k, medium, large, multimillion, more?)  
- Highlight the largest cancellations to illustrate the most financially impactful cases

By geographical area:

- Since the USAspending API provides location details for grants (ZIP code, Congressional district/county). We can easily break down rescinded or canceled grants by geographical area.    
- Map cancellations to municipalities, counties, and Census tracks in Massachusetts  
- Create a geographical heatmap to highlight hard-hit regions, in terms of total dollar loss, number of cancelled awards and disproportionality in distribution of awards  
- Compare affected areas with demographics to flag equity concerns (income, race, ethnicity, education)  
- A reach goal would be to compare different states besides MA to see whether MA has been disproportionately affected

Demographic Data:

- Use Census APIs and Analyze Boston datasets to tie cancelled grants to population characteristics   
- Map any cancellation by tract/municipality, identify disproportionate impacts on lower-income communities, or communities of color   
- Compare cancellation proportions against demographic baselines

By affected agency/org type:

- Identify which federal agencies (DOE, HHS, DOE) have cancelled the most funding  
- Break down cancellations and rescissions by **type of recipient:** higher education institutions, municipalities, non-profits,  school districts, healthcare providers  
  - We can use BusinessType or NAICS codes (see above in the data source)  
- Flag patterns ( e.g., are certain program types, such as education and energy, disproportionately affected?)   
  - From our conversation with Liam, not finding a pattern is also ok, shows that the cancellation process is arbitrary/subjective which leads to potential implications of not fair (?)

Visualization & Analysis:

- Create visualizations showing   
  - Number and dollar value of cancellations over time   
  - Agencies with the highest cancellation totals  
  - Recipient org types/industries that have been most affected  
  - Geographic and demographic distribution of cancellations and recissions 

## **Technical stack:**

**Core Languages & Libraries**

- Python: Data cleaning and analysis  
- Pandas, NumPy: Structured data manipulation, numerical analysis

**Visualization**

- Matplotlib: Static plots, chart types  
- Seaborn: Statistic data visualization and numerical analysis  
- Plotly / Plotly Express: Interactive plots, dashboards  
- Looker Studio: Visualization and dashboarding for stakeholders


**Geospatial** 

- GeoPandas: Shapfiles, geospatial joins, tract-level mapping  
- Folium: Interactive leaflet maps for web-sharing

**Reach Goal**

- Tableau: Advanced dashboarding and professional presentation. Interactive visualizations. Automated integration of USASpending API, vs static CSV file.
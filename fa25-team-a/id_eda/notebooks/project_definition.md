### **Project Definition**

The Federal Grant Cancellation Tracking Project, sponsored through Senator Ed Markey’s Office, is designed to identify, track, and analyze any federal grants and awards to Massachusetts that have been *cancelled* or *rescinded* since the start of the current administration. This project addresses the massive transparency gap (as discussed with Liam Horsman); many funding reductions or terminations occur without public announcement, making it difficult to measure their scope and impact. By possibly automating flagging processes and building a data-driven framework, this project and our team can help Senator Ed Markey’s office in quantifying financial losses, identifying the affected agencies and communities, as well as responding effectively to protect critical federal funding. 

The project's datasets to be used include the USAspending API, which is our core source of federal award data, and can be used to trace award histories, detect cancellations, and rescissions. We also have the ‘Federal Grants and Direct Awards in Massachusetts’ dataset that covers programs such as Medicaid, Medicare reimbursements and other direct federal grants to the state from 2021 onward in a CSV format. Census data will also be used to link grant cancellations to *demographic* information, which is vital for answering our base questions to affected communities around Massachusetts. Additionally, we will have non-tabular sources, which likely need to be converted into structured formats for use.   
	  
	By the end of the semester and project, we expect to: 

1. Identify all cancelled or rescinded federal grants to Massachusetts under the current administration  
2. Quantify the total dollar impact of cancellations and rescissions   
3. Compare proportions of funding lost relative to total awarded federal funds   
4. Assess the disparities:   
   1. Determine which municipalities, regions, or demographic groups are disproportionately affected  
5. Profile agencies:  
   1. Identify which agencies have canceled the most or least funding  
   2. Identify which industries/org types have been affected the most (for instance education, agriculture or arts )  
6. Produce deliverables:  
   1. Cleansed datasets (Google Drive)  
   2. Reproducible code and analysis pipelines (GitHub)  
   3. A final report and presentation with a variety of key visualizations and statistical findings 

---

### **Project Research**

*Create a file, research.md, where you describe your initial research results into the problem and possible solution approaches. Remember to include source citations and references.*  
*Provide a link to the file in the main or development branch, or the pull request.*  
*Link to [research.md](http://research.md):*

[https://docs.google.com/document/d/1v3XESJJlb53cEJlpuiSoDguT9RueCS7laka6ltjXRWI/edit?tab=t.0](https://docs.google.com/document/d/1v3XESJJlb53cEJlpuiSoDguT9RueCS7laka6ltjXRWI/edit?tab=t.0)

Q4 Team Member Reflections:

**Team Member \#1,  Alexander Shah:**  
State, in your own words, your description of the problem to be solved. (4 pts)

The current administration has been quietly cancelling and rescinding federal grants, oftentimes without clear public notice. This makes it very difficult to track how much funding Massachusetts is losing, which agencies are cutting the funds, and which communities are most affected. Our project aims to build a process to identify, measure, and visualize 

Which research item did you find that is relevant to the problem? (4 pts)

Some of the relevant research items I found were: USAspending.gov Q\&A (Data Dictionary & ActionType Codes), and USDA Reporting Guidance (Reporting a Change in Award Funding). These sources, among many others, provide the technical guidance needed to detect cancellations or rescissions in federal datasets via specific codes, but are also crucial for the team to understand how cancellations are recorded in federal reporting, ensuring accurate identification in the dataset.  
	  
I also went into some of the BU Spark sources in regards to how to understand and use the census data for Massachusetts, and specifically Boston. Other sources found include environmental and education/institution-based data sources. 

**Team Member \#2, Yerun Zhou**  
State, in your own words, your description of the problem to be solved. (4 pts)

Due to a lack of transparency surrounding federal grant cancellations and rescissions in the state of Massachusetts, tracking which agencies, municipalities, and communities are losing which amounts of funding becomes nearly impossible. If the detection and quantification systems are missing, then the impacts on healthcare, education, and infrastructure are unseen, and the decision makers will be working without evidence. Our project seeks to fill this gap in the evidence by building automated systems to monitor cancellations, quantify losses, and assess impacts on equity.

Which research item did you find that is relevant to the problem? (4 pts)

I found the USAspending API documentation and the transaction-level dataset particularly relevant. It details award modification histories, which is critical for pinpointing zero-dollar revisions or negative transactions that indicate cancellations. This informs our approach to constructing a reproducible flagging system and provides a basis for linking cancellations to demographic impacts using Census data.

**Team Member \#3  Name Sophie Shan:**  
State, in your own words, your description of the problem to be solved. (4 pts)

The key to this project involves identifying the Massachusetts grants which have been cancelled or rescinded. Currently it is unclear which grants have been cancelled or rescinded. Once we have identified the subset of that, we will need to perform analysis to define the impact of these cancellations/rescissions. Most importantly, we will need to create clear and compelling visualizations that measure the impact of the grant cancellations; whether by largest $ amount, or key communities and/or agencies that have been targeted. These visualizations will be supported by a report outlining the details of the impact, as well as clean and reproducible code, and allow for the Senator’s office to be able to bring light to the information and respond more effectively to support affected Massachusetts communities. 

Which research item did you find that is relevant to the problem? (4 pts)

The main data source will be the USASpending API, thus its data dictionary will be the most relevant research item to help us understand the dataset. From my initial research, there are some variables that immediately call to my attention such as NAICS code, BusinessTypes, domestic\_or\_foreign.  
In terms of the research for impactful visualizations that we can create, I think the initial work from other agencies such as the mass.gov and from americanprogress.org will help us establish a good baseline for our work, and help us understand how our work can add onto the conversation. 

**Team Member \#4  Name: Richard O’Keefe**  
State, in your own words, your description of the problem to be solved. (4 pts)

- Since January, when the current administration took power, many federal grants to the state of Massachusetts have been cut or cancelled without announcement. Therefore, it has been difficult for the Senator’s office to track and identify the following key pieces of information:  
  - The total money the state has lost from these cuts  
  - Which grants have been cancelled or rescinded  
  - What proportion of federal grants to the state have been cancelled or rescinded  
  - Which groups, programs, regions, and municipalities have been hit harder than others.   
- Uncovering this information is crucial since without it, the Senator’s office is unable to draft an informed strategy for responding to the federal grant cuts, for protecting important funding, and for working with the affected communities and programs.  
- Therefore, in this project we will build an automated process that tracks and identifies federal grant cancellations and rescissions. We will then use this process, along with data from the US Census, USAspending API, and a given CSV file, to uncover the information represented by the bullet points listed above. Finally, we will create visualizations highlighting our findings and uncovered information so that the full picture of our findings, including any patterns and trends, can be completely understood. All of this will make it such that the Senator’s office can create a plan to respond wisely to the grant cuts.

Which research item did you find that is relevant to the problem? (4 pts)

- I discovered that the CSV file we have been given contains information on which counties and programs received which grants, as well as which date each grant took place on and how much money each grant was. Dates before and after January 2025 are included in the CSV, thus comparison between the time before and after the current administration took power is possible. The date information would also be helpful for constructing time series visualizations; for instance, using this and the other information in the CSV, we can determine which programs and counties have stopped getting grants as well as when they stopped getting grants. Location information includes county names, county fips codes, and zip codes, but zip code data is sporadic as many rows are missing zip code data. Therefore, when determining which places have been hit the hardest, it will be difficult to determine grant cut impacts at the town level using the CSV but it will be easy at the county level. The county data could also be combined with a MA state shapefile to create geovisualizations that depict which counties have been hit the hardest/lightest. Such geovisualizations could also include racial and income data, which would make it possible to compare how hard hit a particular county is with its racial breakdown and median income. One thing to note though is that not all column names are intuitive in the sense of what they refer to, and I could not find any documentation that clearly explained what each column referred to, so this is perhaps something we should look into.

**Team Member \#5  Name: Deep Patel**  
State, in your own words, your description of the problem to be solved. (4 pts)

- Our project is about tracking federal grants to Massachusetts that get cancelled or taken back (rescinded) under the current administration. Right now, it’s very hard to know how much money is being cut because these decisions are often not announced publicly.  
- We are working with Senator Ed Markey’s office to build a system that can find out if a grant has been cancelled or revoked later. I found the **USAspending Data Dictionary and ActionType Code** most relevant. It explains how to tell when a grant is cancelled or terminated by looking at special codes like “E”, “N”, “F” while tracking when the funding amount goes to Zero. This is very useful because we have to identify which grants to Massachusetts were canceled.   
- Measure and explain these cuts using public data sources like the USAspending API and the Census.

Which research item did you find that is relevant to the problem? (4 pts)

- The Mass.gov report shows how federal funding cuts are affecting local programs and services in Massachusetts. From this, I learned which areas and programs are losing money and how these cuts are impacting communities across the state.

**Team Member \#6, Pratik Tribhuwan**  
State, in your own words, your description of the problem to be solved. (4 pts)  
The current administration has made large-scale funding cuts to various programs here in the state of Massachusetts. While some of these cuts have been reported by the media, a significant portion have not been announced to the public. As such, it becomes difficult to track exactly which programs have been slashed and which awardees have had awards rescinded or cancelled. The ‘problem’ to be solved here is identifying and tracking such cuts by analytical methods and then summarizing them to answer some key questions necessary for Senator Markey and his office to protect the best interests of their constituents.

Which research item did you find that is relevant to the problem? (4 pts)  
The best way to illustrate the scope and the span of these cuts is to use succinct and simple visualizations that illustrate their true impacts across various segments. To this end, I observed the various tools and strategies employed in contemporary data journalism and found some articles that serve as a great foundation to build an effective narrative through our presentation of visualizations alongside some key findings that we will make over the course of this project.

Aside from this, I used some reference blogs to conduct some EDA that helped me make sense of seventy-odd features in the dataset that would serve as our primary source for conducting the analysis required to solve the above-mentioned problem.

### **Tasks for Sprint 2**

* Overall dataset  
  * Basic EDA plots  
  * Attempts at data cleaning  
  * Data documentation  
* Initial attempts to define grant cancellations  
  * Basic EDA plots  
  * Attempts at data cleaning  
  * Data documentation  
* Initial attempts to define grants rescissions  
  * Basic EDA plots  
  * Attempts at data cleaning  
  * Data documentation  
* Spike: Research solutions for dashboards?  
* Spike: Research other datasets   
* Spike: Research for project scope for ML solutions?
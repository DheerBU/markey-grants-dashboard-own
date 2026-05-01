# import proper libraries

import os
import pandas as pd
import matplotlib as mt
import matplotlib.pyplot as plt
from matplotlib import colormaps
from matplotlib import ticker
import seaborn as sns
import numpy as np

import requests
# from IPython.display import display, HTML
from datetime import datetime
import config
from Cities_visual_pipeline import load_data_from_db

def filter_keys(df, keys):
    for index, row in df.iterrows():
        pieces= row['prime_award_base_transaction_description'].split()
        for x in keys:
            for y in pieces:
                if( x.lower() == str(y).lower()):
                    # row['match'] = row['match'] + " " + str(y)
                    df.at[index,'match'] = df.at[index,'match'] + " " + str(y)
    return df

def generate_visuals():
    """
    initially clean and set up data for visualizations

    Returns:
        A pandas DataFrame of data needed for visualizations. 
    """
    # --- 1. Configuration ---
    # Define all paths and column names here 
    print("--- 1. Loading Configuration ---")
    DB_PATH = config.DB_PATH
    TABLE_DETAILS = config.TABLE_DETAILS

    DB_QUERY = f"""
    SELECT *
    FROM {TABLE_DETAILS}
    """

    # --- 2. Load All Data ---
    print("\n--- 2. Loading All Data Sources ---")
    final = load_data_from_db(DB_PATH, DB_QUERY)
    print(final.columns)

    # display settings
    sns.set_theme(style="whitegrid")
    pd.options.display.float_format = '{:20,.2f}'.format

    # clean data
    #final.drop(columns=['Unnamed: 0'], inplace= True)
    final['Recipient_Name'] = final['Recipient_Name'].str.title()
    final['awarding_agency_name'] = final['awarding_agency_name'].str.title()
    
    # string cleaning at base
    final['Recipient_Name'] = final['Recipient_Name'].apply(lambda x: str(x).replace('Massachusetts', 'Mass.'))
    final['Recipient_Name'] = final['Recipient_Name'].apply(lambda x: str(x).replace('Department', 'Dept.'))
    final['Recipient_Name'] = final['Recipient_Name'].apply(lambda x: str(x).replace('The', ''))
    final['Recipient_Name'] = final['Recipient_Name'].apply(lambda x: str(x).replace('Commonwealth', 'Cmlth'))
    final['Recipient_Name'] = final['Recipient_Name'].apply(lambda x: str(x).strip())

    final['awarding_agency_name'] = final['awarding_agency_name'].apply(lambda x: str(x).replace('Department', 'Dept.'))
    final['awarding_agency_name'] = final['awarding_agency_name'].apply(lambda x: str(x).replace('The', ''))
    final['awarding_agency_name'] = final['awarding_agency_name'].apply(lambda x: str(x).strip())
    
    final['award_latest_action_date_fiscal_year'] = pd.to_numeric(final['award_latest_action_date_fiscal_year'], errors= 'coerce').fillna(0).astype(int)


    # 1) Which federal grants to Massachusetts have been cancelled since the start of the current administration? 
    """
    Produces visuals for client question 1S

    Returns:
        A graph of top orgs with grants cancelled
    """  
    # check all columns are there in initial group by
    try:
        spec_grants = final.groupby(['Award ID', 'Recipient_Name', 'award_latest_action_date_fiscal_year', 'Category']).agg({'financial_impact': 'sum'}).reset_index()
    except:
        print("Error Visual 1: missing columns")

    fig, axs = plt.subplots(ncols=2, nrows=1, figsize=(11, 8), layout="constrained")
    print(spec_grants.head(5))

    spec_grants = spec_grants[spec_grants['Category'] == 'Cancelled']
    spec_grants.sort_values(by = ['award_latest_action_date_fiscal_year', 'financial_impact'], ascending= False, inplace = True, ignore_index= True)
    # spec_grants['financial_impact'] = spec_grants['financial_impact'].apply(lambda x: x/10**6)

    sg_25 = spec_grants[spec_grants['award_latest_action_date_fiscal_year'] == 2025][:10]
    sg_24 = spec_grants[spec_grants['award_latest_action_date_fiscal_year'] == 2024][:10]

    colors = ['skyblue', 'steelblue', 'royalblue']

    axs[0].bar(x = sg_25['Recipient_Name'], height = sg_25['financial_impact'], facecolor = colors, edgecolor='black')
    axs[0].set_title('Largest Cancelled Grants 2025 (Top 10)', fontsize = 16)
    axs[0].set_xlabel('Grant Recipient', fontsize = 13)
    axs[0].set_ylabel('Dollar Amount', fontsize = 13)
    axs[0].tick_params(axis='x', labelrotation=90)
    axs[0].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))


    axs[1].bar(x = sg_24['Recipient_Name'], height = sg_24['financial_impact'], facecolor = colors, edgecolor='black')
    axs[1].set_title('Largest Cancelled Grants 2024 (Top 10)', fontsize = 16)
    axs[1].set_xlabel('Grant Recipient', fontsize = 13)
    axs[1].set_ylabel('Dollar Amount', fontsize = 13)
    axs[1].tick_params(axis='x', labelrotation=90)
    axs[1].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))


    plt.savefig(os.path.join(config.IMAGES_DIR, 'cancelled_grants.png'), dpi=300)
    
    plt.show()

    # 2) Which federal grants to Massachusetts have been rescinded (funds awarded and later clawed back) during this same period?
    """
    Produces visuals for client question 2

    Returns:
        A graph of top orgs with grants rescinded
    """  
    # check all columns are there in initial group by
    try:
        spec_grants2 = final.groupby(['Award ID', 'Recipient_Name', 'award_latest_action_date_fiscal_year', 'Category']).agg({'financial_impact': 'sum'}).reset_index()
    except:
        print("Error Visual 1: missing columns")

    fig, axs = plt.subplots(ncols=2, nrows=1, figsize=(11, 8), layout="constrained")

    spec_grants2 = spec_grants2[spec_grants2['Category'] == 'Rescinded']
    spec_grants2.sort_values(by = ['award_latest_action_date_fiscal_year', 'financial_impact'], ascending= False, inplace = True, ignore_index= True)
    # spec_grants['financial_impact'] = spec_grants2['financial_impact'].apply(lambda x: x/10**6)

    sg_25 = spec_grants2[spec_grants2['award_latest_action_date_fiscal_year'] == 2025][:10]
    sg_24 = spec_grants2[spec_grants2['award_latest_action_date_fiscal_year'] == 2024][:10]

    colors = ['maroon', 'salmon', 'red', 'brown']

    axs[0].bar(x = sg_25['Recipient_Name'], height = sg_25['financial_impact'], facecolor = colors, edgecolor='black')
    axs[0].set_title('Largest Rescinded Grants 2025 (Top 10)', fontsize = 16)
    axs[0].set_xlabel('Grant Recipient', fontsize = 13)
    axs[0].set_ylabel('Dollar Amount', fontsize = 13)
    axs[0].tick_params(axis='x', labelrotation=90)
    axs[0].set_yscale('log')
    axs[0].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))

    axs[1].bar(x = sg_24['Recipient_Name'], height = sg_24['financial_impact'], facecolor = colors, edgecolor='black')
    axs[1].set_title('Largest Rescinded Grants 2024 (Top 10)', fontsize = 16)
    axs[1].set_xlabel('Grant Recipient', fontsize = 13)
    axs[1].set_ylabel('Dollar Amount', fontsize = 13)
    axs[1].tick_params(axis='x', labelrotation=90)
    axs[1].set_yscale('log')
    axs[1].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    plt.savefig(os.path.join(config.IMAGES_DIR, 'rescinded_grants.png'), dpi=300)
    plt.show()


    # 3) total dollar amount of cancelled federal grants to Massachusetts since the start of the current administration?
    """
    Produces visuals for client question 3

    Returns:
        A graph of top orgs with grants cancelled 
    """  
    # check all columns are there in initial group by
    try:
        curr_cancel = final.groupby(['Recipient_Name', 'award_latest_action_date_fiscal_year', 'Category']).agg({'total_outlayed_amount': 'sum'}).reset_index()
    except:
        print("Error Visual 3: missing columns")

    fig, axs = plt.subplots(ncols=1, nrows=1, figsize=(10, 9), layout="constrained")

    curr_cancel = curr_cancel[curr_cancel['Category'] == 'Cancelled']
    curr_cancel.sort_values(by = ['award_latest_action_date_fiscal_year', 'total_outlayed_amount'], ascending= False, inplace = True, ignore_index= True)
    # curr_cancel['total_outlayed_amount'] = curr_cancel['total_outlayed_amount'].apply(lambda x: x/10**7)

    gc_25 = curr_cancel[curr_cancel['award_latest_action_date_fiscal_year'] == 2025][:10]
    gc_24 = curr_cancel[curr_cancel['award_latest_action_date_fiscal_year'] == 2024][:10]

    plt.bar(x = gc_25['Recipient_Name'], height = gc_25['total_outlayed_amount'], facecolor = 'darkblue', edgecolor='black', alpha=0.8,label='2025')
    plt.bar(x = gc_24['Recipient_Name'], height = gc_24['total_outlayed_amount'], facecolor = 'royalblue', edgecolor='black', alpha=0.8,label = '2024')

    plt.title('Institutions with Most Cancelled Grants', fontsize = 16)
    plt.xlabel('Recepient Name', fontsize = 13)
    plt.ylabel('Summed Dollar Amount', fontsize = 13)
    plt.tick_params(axis='x', labelrotation=90)
    axs.get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    plt.legend()
    plt.savefig(os.path.join(config.IMAGES_DIR, 'Institutions_cancelled_grants.png'), dpi=300)
    plt.show()

    # 3) total dollar amount of cancelled and rescinded federal grants to Massachusetts since the start of the current administration?
    """
    Produces visuals for client question 3

    Returns:
        A graph of top orgs with grants rescinded 
    """  
    # check all columns are there in initial group by
    try:
        curr_resc = final.groupby(['Recipient_Name', 'award_latest_action_date_fiscal_year', 'Category']).agg({'total_outlayed_amount': 'sum'}).reset_index()
    except:
        print("Error Visual 3: missing columns")

    fig, axs = plt.subplots(ncols=1, nrows=1, figsize=(10, 9), layout="constrained")

    curr_resc = curr_resc[curr_resc['Category'] == 'Rescinded']
    curr_resc.sort_values(by = ['award_latest_action_date_fiscal_year', 'total_outlayed_amount'], ascending= False, inplace = True, ignore_index= True)
    # curr_resc['total_outlayed_amount'] = curr_resc['total_outlayed_amount'].apply(lambda x: x/10**8)

    gc_25_1 = curr_resc[curr_resc['award_latest_action_date_fiscal_year'] == 2025][:10]
    gc_24_1 = curr_resc[curr_resc['award_latest_action_date_fiscal_year'] == 2024][:10]
    
    plt.bar(x = gc_25_1['Recipient_Name'], height = gc_25_1['total_outlayed_amount'], facecolor = 'forestgreen', edgecolor='black', alpha=0.8, label = '2025')
    plt.bar(x = gc_24_1['Recipient_Name'], height = gc_24_1['total_outlayed_amount'], facecolor = 'lawngreen', edgecolor='black', alpha=0.8, label = '2024')

    plt.title('Institutions with Most Rescinded Grants', fontsize = 16)
    plt.xlabel('Recipient Name', fontsize = 13)
    plt.ylabel('Summed Dollar Amount', fontsize = 13)
    plt.tick_params(axis='x', labelrotation=90)
    axs.set_yscale('log')
    axs.get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    plt.legend()
    plt.savefig(os.path.join(config.IMAGES_DIR, 'Institutions_rescinded_grants.png'), dpi=300)
    plt.show()
    
    # 7) Agencies that cancelled most funding in Massachusetts (by number of awards and by total dollar amount of awards)? Which agencies have cancelled the least funding?
    # awarding_agency_name	funding_agency_code	funding_agency_name
    # not sure if I need to do 'total_outlayed_amount': 'sum',  or financial_impact
    """
    Produces visuals for client question 7

    Returns:
        A graph of top orgs with grants rescinded 
    """  
    # check all columns are there in initial group by
    try:
        grants_cancelled = final.groupby(['awarding_agency_name', 'award_latest_action_date_fiscal_year', 'Category']).agg({'financial_impact': 'sum'}).reset_index()
    except:
        print("Error Visual 3: missing columns")
        
    fig, axs = plt.subplots(ncols=1, nrows=1, figsize=(10, 9), layout="constrained")

    grants_cancelled = grants_cancelled[grants_cancelled['Category'] == 'Cancelled']
    grants_cancelled.sort_values(by = ['award_latest_action_date_fiscal_year', 'financial_impact'], ascending= False, inplace = True, ignore_index= True)
    # grants_cancelled['financial_impact'] = grants_cancelled['financial_impact'].apply(lambda x: x/10**7)

    gc_25 = grants_cancelled[grants_cancelled['award_latest_action_date_fiscal_year'] == 2025][:10]
    gc_24 = grants_cancelled[grants_cancelled['award_latest_action_date_fiscal_year'] == 2024][:10]

    plt.bar(x = gc_25['awarding_agency_name'], height = gc_25['financial_impact'], facecolor = 'indigo', edgecolor='black', label = '2025')
    plt.bar(x = gc_24['awarding_agency_name'], height = gc_24['financial_impact'], facecolor = 'darkviolet', edgecolor='black', label = '2024')

    plt.title('Institutions that Cancelled the Most Grants', fontsize = 16)
    plt.xlabel('Agency Name', fontsize = 13)
    plt.ylabel('Summed Dollar Amount', fontsize = 13)
    plt.tick_params(axis='x', labelrotation=90)
    axs.set_yscale('log')
    axs.get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    plt.legend()
    plt.savefig(os.path.join(config.IMAGES_DIR, 'Agencies_most_cancelled_grants.png'), dpi=300)
    plt.show()


    """
    Produces visuals for comparing covid grant loss to general health losses

    Returns:
        A graph of top orgs with grants rescinded 
    """  
    # check all columns are there in initial group by
    try:
        spec_grants3 = final.groupby(['prime_award_base_transaction_description', 'award_latest_action_date_fiscal_year', 'Category']).agg({'financial_impact': 'sum'}).reset_index()
    except:
        print("Error Visual covid_comp: missing columns")

    # used https://grantwritingandfunding.com/banned-and-trigger-words-in-federal-grant-writing-in-the-trump-administration-2-0/ for some key words to look for
    # keeping terms general to maximize scope

    """
        this code can be reused to look for any specific key words in the descriptions, but for this use case we are investigating covid / health related grants specifically
    """      

    # key_words_big = ['barrier', 'health','bias', 'bipoc','covid-19', 'treatment','diversity', 'equity', 'culture', 'heritage', 'disability', 'discrimination', 'diversity', 
    #             'equal', 'equity', 'women', 'female', 'ethnicity', 'gender', 'hispanic', 'lgbt', 'minorities', 'race', 'systemic', 'underrepresented', 'covid', 
    #             'dei', 'children', 'education', 'poverty', 'immigrant', 'indigenous', 'benefit', 'abortion']
    key_words_health = ['covid', 'corona', 'coronavirus', 'covid-19', 'health', 'treatment', 'disability', 'medicaid', 'medicare']

    spec_grants3['match'] = '' # used for matching keys

    spec_grants_resc = spec_grants3[spec_grants3['Category'] == 'Rescinded']
    spec_grants_canc = spec_grants3[spec_grants3['Category'] == 'Cancelled']

    spec_grants_resc = filter_keys(spec_grants_resc, key_words_health)
    spec_grants_canc = filter_keys(spec_grants_canc, key_words_health)

    covid_resc = spec_grants_resc[spec_grants_resc['match'].str.contains('COVID')]
    covid_resc = covid_resc.groupby(['award_latest_action_date_fiscal_year'])['financial_impact'].sum().reset_index()

    covid_canc = spec_grants_canc[spec_grants_canc['match'].str.contains('COVID')]
    covid_canc = covid_canc.groupby(['award_latest_action_date_fiscal_year'])['financial_impact'].sum().reset_index()

    health_resc = spec_grants_resc[spec_grants_resc['match'].str.contains('|'.join(['HEALTH', 'TREATMENT', 'DISABILITY']))]
    health_resc = health_resc.groupby(['award_latest_action_date_fiscal_year'])['financial_impact'].sum().reset_index()

    health_canc = spec_grants_canc[spec_grants_canc['match'].str.contains('|'.join(['HEALTH', 'TREATMENT', 'DISABILITY']))]
    health_canc = health_canc.groupby(['award_latest_action_date_fiscal_year'])['financial_impact'].sum().reset_index()

    # plot spec grant cancel/ rescind info
    fig, axs = plt.subplots(ncols=2, nrows=1, figsize=(12, 5), layout="constrained")

    axs[0].plot(covid_canc['award_latest_action_date_fiscal_year'], covid_canc['financial_impact'], marker='o',color = 'darkorange', label = 'Cancelled')
    axs[0].plot(covid_resc['award_latest_action_date_fiscal_year'], covid_resc['financial_impact'], marker='o',color = 'saddlebrown', label = 'Rescinded')
    axs[0].set_title('COVID Related Grants Money Lost', fontsize = 16)
    axs[0].set_xlabel('Year', fontsize = 13)
    axs[0].set_ylabel('Summed Dollar Amount', fontsize = 13)
    axs[0].set_yscale('log')
    axs[0].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    axs[0].legend()

    axs[1].plot(health_canc['award_latest_action_date_fiscal_year'], health_canc['financial_impact'], marker='o',color = 'blue', label = 'Cancelled')
    axs[1].plot(health_resc['award_latest_action_date_fiscal_year'], health_resc['financial_impact'], marker='o',color = 'midnightblue', label = 'Rescinded')
    axs[1].set_title('Health Related Grants Money Lost', fontsize = 16)
    axs[1].set_xlabel('Year', fontsize = 13)
    axs[1].set_ylabel('Summed Dollar Amount', fontsize = 13)
    axs[1].set_yscale('log')
    axs[1].get_yaxis().set_major_formatter(mt.ticker.FuncFormatter(lambda x, p: format(int(x), ',')))
    axs[1].legend()
    plt.savefig(os.path.join(config.IMAGES_DIR, 'covid_health_grant_loss_comparison.png'), dpi=300)
    plt.show()


if __name__ == "__main__":
    generate_visuals()
# %%
import pandas as pd
import sqlite3
import sys
import matplotlib.pyplot as plt
import numpy as np
import config
# %%

def query_table_by_date(table_name, date_column, start_value, end_value):

    """
    Connects to the database and selects all data from a specific table
    where the date column is between the start and end values (inclusive).
    
    Returns a DataFrame.
    """
    print("-" * 40)
    # --- Configuration ---
    print(f"Connecting to database: {config.DB_PATH}")
    print(f"Querying table: {table_name}")
    
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            
            # 1. Define the SQL query
            # We MUST quote the date_column to handle names with spaces
            query = f"""
            SELECT * FROM {table_name}
            WHERE "{date_column}" BETWEEN ? AND ?
            """
            
            # 2. Define the parameters
            params = (start_value, end_value)
            
            print(f"Executing query:")
            print(f"SELECT * FROM {table_name} WHERE \"{date_column}\" BETWEEN '{start_value}' AND '{end_value}'...")
            
            # 3. Execute using pandas
            df = pd.read_sql_query(query, conn, params=params)
            
            # 4. Show results
            if df.empty:
                print("Query successful, but no data was found for this date range.")
            else:
                print(f"Successfully retrieved {len(df)} records.")
                print(df.head(5))
            
            return df

    except sqlite3.Error as e:
        print(f"An SQLite error occurred: {e}", file=sys.stderr)
        print(f"Please check that the table '{table_name}' and column '{date_column}' exist.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        return None



# %%
def aggregate_transactions(df_transactions):
    """
    Aggregates transaction data by 'Award ID' to get total positive/negative
    sums and details from the very last transaction.
    """
    if df_transactions.empty:
        print("Transaction DataFrame is empty. Skipping aggregation.")
        return None
        
    try:
        # Ensure 'Transaction Amount' is numeric for calculations
        df_transactions['Transaction Amount'] = pd.to_numeric(
            df_transactions['Transaction Amount'], errors='coerce'
        ).fillna(0)
    except Exception as e:
        print(f"Error converting 'Transaction Amount' to numeric: {e}", file=sys.stderr)
        return None

 
    df_transactions_sorted = df_transactions.sort_values(by='Action Date')

    # 1. Aggregate positive transactions
    positive_trans = df_transactions_sorted[df_transactions_sorted['Transaction Amount'] > 0]
    agg_pos = positive_trans.groupby('Award ID').agg(
        Total_Positive_Amount=('Transaction Amount', 'sum'),
        Last_Positive_Date=('Action Date', 'max')
    ).reset_index()

    # 2. Aggregate negative transactions
    negative_trans = df_transactions_sorted[df_transactions_sorted['Transaction Amount'] < 0]
    agg_neg = negative_trans.groupby('Award ID').agg(
        Total_Negative_Amount=('Transaction Amount', 'sum'),
        Last_Negative_Date=('Action Date', 'max')
    ).reset_index()

    last_trans_details = df_transactions_sorted.groupby('Award ID').last()
    # Rename for clarity before joining
    last_trans_details.rename(columns={
        'Action Date': 'Last_Action_Date',
        'Action Type': 'Last_Action_Type',
        'Recipient Name': 'Recipient_Name',
        'Transaction Amount': 'Last_Transaction_Amount'
    }, inplace=True)

    # 4. Combine these aggregated DataFrames
    # Start with the index of all unique Award IDs from last_trans
    last_trans_details = last_trans_details.reset_index()
    df_agg = last_trans_details

    # Merge with positive transactions
    df_agg = pd.merge(
        df_agg, 
        agg_pos, 
        on='Award ID', 
        how='left'
    )
    
    # Merge with negative transactions
    df_agg = pd.merge(
        df_agg,
        agg_neg,
        on='Award ID',
        how='left'
    )


    # Fill NaN values for sums with 0
    df_agg['Total_Positive_Amount'] = df_agg['Total_Positive_Amount'].fillna(0)
    df_agg['Total_Negative_Amount'] = df_agg['Total_Negative_Amount'].fillna(0)
    
    # Fill NaT (Not a Time) for dates if no pos/neg transactions found
    df_agg['Last_Positive_Date'] = pd.to_datetime(df_agg['Last_Positive_Date'], errors='coerce')
    df_agg['Last_Negative_Date'] = pd.to_datetime(df_agg['Last_Negative_Date'], errors='coerce')


    print(f"Aggregated {len(df_transactions)} transaction records into {df_agg['Award ID'].nunique()} unique Award IDs.")
    print("Aggregation preview:")
    print(df_agg.head(5))
    print(df_agg.shape)
    
    return df_agg


def analyze_and_classify(combined_df):
    """
    Applies classification logic to the merged DataFrame to categorize grants.
    """
    print("\n[STARTING ANALYSIS & CLASSIFICATION]")

    # --- [Step 1: Define Column Constants] ---
    # Constants for aggregated columns (from df_agg)
    COL_AWARD_ID = 'Award ID'
    COL_TOTAL_POSITIVE_AMT = 'Total_Positive_Amount'
    COL_TOTAL_NEGATIVE_AMT = 'Total_Negative_Amount'
    COL_LAST_TX_AMT = 'Last_Transaction_Amount'
    COL_LAST_ACTION_TYPE = 'Last_Action_Type'
    COL_LAST_NEG_DATE = 'Last_Negative_Date'
    
    # Constants for database columns (from df_lean_data)
    #COL_DB_FAIN = 'award_id_fain'
    COL_DB_TOTAL_OBLIGATED = 'total_obligated_amount'
    COL_DB_TOTAL_OUTLAYED = 'total_outlayed_amount'
    if 'total_funding_amount' in combined_df.columns:
        COL_DB_TOTAL_FUNDING = 'total_funding_amount'
    else:
        COL_DB_TOTAL_FUNDING = 'total_obligated_amount'
    COL_DB_CITY = 'recipient_city_name'

    # --- [Step 2: Apply Classification Logic] ---
    print("--- [Step 2] Applying classification logic... ---")

    # Ensure key columns are numeric
    numeric_cols = [
        COL_TOTAL_POSITIVE_AMT, COL_TOTAL_NEGATIVE_AMT, COL_LAST_TX_AMT,
        COL_DB_TOTAL_OBLIGATED, COL_DB_TOTAL_OUTLAYED, COL_DB_TOTAL_FUNDING
    ]
    for col in numeric_cols:
        combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce').fillna(0)
    
    # --- Optimized Classification using np.select ---

    # (A) Define Rescinded Condition
    # Logic: Any record with negative transactions
    cond_rescinded = (combined_df[COL_TOTAL_NEGATIVE_AMT] < 0)
    print(combined_df[combined_df[COL_TOTAL_NEGATIVE_AMT] < 0].head(5))

    # (B) Define Cancelled Conditions (must NOT be rescinded)
    
    # Condition 1: Never paid (Total outlay and obligation are 0)
    cond_cancelled_1 = (
        (combined_df[COL_DB_TOTAL_OUTLAYED] == 0) &
        (combined_df[COL_DB_TOTAL_OBLIGATED] == 0)
    )

    # Condition 2: Stopped mid-way
    # (Had some outlay) AND (Last transaction was $0) AND (Last action type was C, D, or E)
    cond_cancelled_2 = (
        (combined_df[COL_DB_TOTAL_OUTLAYED] > 0) &
        (combined_df[COL_LAST_TX_AMT] == 0) &
        (combined_df[COL_LAST_ACTION_TYPE].isin(['C', 'D', 'E']))
    )

    # Combine cancelled conditions
    cond_cancelled = (cond_cancelled_1 | cond_cancelled_2) & (~cond_rescinded)

    # (C) Create the new 'Category' column
    conditions = [
        cond_rescinded,
        cond_cancelled
    ]
    choices = [
        'Rescinded',
        'Cancelled'
    ]
    
    # np.select(conditions, choices, default='Healthy')
    combined_df['Category'] = np.select(conditions, choices, default='Healthy')

    print("Classification complete.")
    print("\n--- Grant Category Summary ---")
    print(combined_df['Category'].value_counts())
    
    # --- [Step 3] Review Final Results ---
    print("\n" + "="*40)
    print("--- Final Report ---")
    
    # Filter DataFrames from the main classified one
    cancelled_grants_final = combined_df[combined_df['Category'] == 'Cancelled'].sort_values(
        by=COL_DB_TOTAL_OBLIGATED, ascending=True
    )
    rescinded_grants_final = combined_df[combined_df['Category'] == 'Rescinded'].sort_values(
        by=COL_DB_TOTAL_OBLIGATED, ascending=False
    )
    healthy_grants_final = combined_df[combined_df['Category'] == 'Healthy'] # Not printed, but available

    print(f"Final 'Cancelled' grants count: {len(cancelled_grants_final)}")
    print(f"Final 'Rescinded' grants count: {len(rescinded_grants_final)}")
    print(f"Final 'Healthy' grants count: {len(healthy_grants_final)}")
    print("="*40 + "\n")

    print("\n--- 'Cancelled' Grants (Final Definition) Sample ---")
    # Columns to display for cancelled grants
    cancelled_cols = [
        COL_AWARD_ID, COL_LAST_TX_AMT, COL_DB_TOTAL_OUTLAYED, 
        COL_DB_TOTAL_OBLIGATED, COL_LAST_ACTION_TYPE, COL_DB_CITY
    ]
    try:
        # display() is preferred in notebooks
        print(cancelled_grants_final[cancelled_cols].head(5))
    except NameError:
        # print() is the fallback for standard Python scripts
        print(cancelled_grants_final[cancelled_cols].head(5))


    print("\n--- 'Rescinded' Grants (Final Definition) Sample ---")
    # Columns to display for rescinded grants
    rescinded_cols = [
        COL_AWARD_ID, COL_DB_TOTAL_OUTLAYED, COL_DB_TOTAL_OBLIGATED, 
        COL_DB_CITY, COL_TOTAL_NEGATIVE_AMT, COL_LAST_NEG_DATE
    ]
    try:
        print(rescinded_grants_final[rescinded_cols].head(5))
    except NameError:
        print(rescinded_grants_final[rescinded_cols].head(5))

    print("\nAnalysis complete")
    return combined_df,cancelled_grants_final,rescinded_grants_final


# %%
def definition_pipeline_func(START_DATE,END_DATE,START_YEAR,END_YEAR):

    # --- Query 1 Config ---
    DB_PATH = config.DB_PATH
    TABLE_TRANSACTIONS = config.TABLE_TRANSACTIONS
    DATE_COL_TRANSACTIONS = 'Action Date' # Column name has a space

    # --- Query 2 Config ---
    TABLE_LEAN_DATA = config.TABLE_LEAN_DATA
    DATE_COL_LEAN_DATA = 'award_latest_action_date_fiscal_year' # Column name is standard

    
    # --- Run Query 1 (Uses Date Range) ---
    print("\n[STARTING QUERY 1: TRANSACTIONS (by Date)]")
    df_transactions = query_table_by_date(
        TABLE_TRANSACTIONS, 
        DATE_COL_TRANSACTIONS, 
        START_DATE, 
        END_DATE
    )
    
    # --- Run Query 2 (Uses Year Range) ---
    print("\n[STARTING QUERY 2: LEAN DATA (by Year)]")
    df_lean_data = query_table_by_date(
        TABLE_LEAN_DATA,
        DATE_COL_LEAN_DATA,
        START_YEAR,
        END_YEAR
    )

    # --- Summary ---
    print("\n" + "=" * 40)
    print("Script finished.")
    if df_transactions is not None:
        print(f"Data for transactions is in 'df_transactions' ({len(df_transactions)} rows).")
        
        # --- Run Aggregation Step ---
        print("\n[STARTING AGGREGATION: TRANSACTIONS]")
        df_agg = aggregate_transactions(df_transactions)
        if df_agg is not None:
            print(f"Aggregated transaction data is in 'df_agg' ({len(df_agg)} rows).")
        # --- End of Aggregation ---
        
    else:
        print("Query 1 (transactions) failed.")
        df_agg = None # Ensure df_agg is None if query failed
        
    if df_lean_data is not None:
        print(f"Data for lean data is in 'df_lean_data' ({len(df_lean_data)} rows).")
    else:
        print("Query 2 (lean data) failed.")
        
    # --- Run Merge Step ---
    if df_agg is not None and df_lean_data is not None:
        print("\n[STARTING MERGE: AGGREGATED DATA + LEAN DATA]")
        try:
            combine_df = pd.merge(
                df_agg,
                df_lean_data,
                left_on='Award ID',       # Key from df_agg
                right_on='award_id_fain', # Key from df_lean_data
                how='inner'               # Type of merge
            )
            print(f"Successfully merged data. 'combine_df' has {len(combine_df)} rows.")
            
            # --- Run Analysis Step ---
            # Call the new function with the merged data
            df_classified, df_cancelled, df_rescinded = analyze_and_classify(combine_df)
            
            if df_classified is not None:
                print("Analysis functions completed successfully.")
                
        except Exception as e:
            print(f"An error occurred during the merge or analysis: {e}", file=sys.stderr)
    else:
        print("\n[SKIPPING MERGE & ANALYSIS]")
        print("One or both DataFrames (df_agg, df_lean_data) are missing. Merge cannot be performed.")
    
    return df_classified, df_cancelled, df_rescinded




# --- Define Your Date Range (Used for BOTH queries) ---
    # IMPORTANT: Change these dates to your desired range
    # The format must be 'YYYY-MM-DD' for the query to work correctly
#START_DATE = '2020-01-01'
#END_DATE = '2025-12-31'
#START_YEAR = '2020'
#END_YEAR = '2025'
# --- End Configuration --- 
#df_classified, df_cancelled, df_rescinded = definition_pipeline_func(START_DATE,END_DATE,START_YEAR,END_YEAR)




# =============================================================================
# SCRIPT: Financial_impact_analysis.py
#
# DESCRIPTION:
# This script (Part 3 of the pipeline) calculates the financial impact of
# 'Cancelled' and 'Rescinded' grants identified by the 'Grant_Classification_Logic.py'
# script. It:
#   1. Runs the full classification pipeline to get categorized data.
#   2. Loops through each fiscal year to calculate financial impact metrics.
#   3. Aggregates the results into a final summary table.
#   4. Generates summary visualizations (line plot and stacked bar chart).
#
# =============================================================================
import os
import pandas as pd
import sqlite3
import sys
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick # For formatting the Y-axis
import seaborn as sns
import numpy as np
import config
from Grant_Classification_Logic import definition_pipeline_func


# %%
# =============================================================================
# --- Part 1: Financial Impact Calculation Function ---
# =============================================================================

def calculate_and_report_impact(df_for_period, report_label):
    """
    This is the encapsulated pipeline function.
    It takes a dataframe slice (e.g., for one year) and runs the
    full financial impact and plotting analysis (your Parts 7 & 8).
    
    Returns: A single-row DataFrame with the summary for this period.
    """
    
    print("\n" + "="*50)
    print(f"--- Financial Impact Report for: {report_label} ---")
    print("="*50)

    # --- Part 7 Logic: Calculate Financial Impact ---
    
    # Definition for key columns (using variables for clarity)
    COL_TOTAL_NEGATIVE_AMT = 'Total_Negative_Amount'
    COL_DB_TOTAL_OBLIGATED = 'total_obligated_amount'
    COL_DB_TOTAL_OUTLAYED = 'total_outlayed_amount'
    
    # Impact 1: 'Rescinded' amount (clawback)
    # This is the sum of all negative transactions, representing direct "clawbacks".
    rescinded_impact_values = df_for_period[COL_TOTAL_NEGATIVE_AMT].abs()

    # Impact 2: 'Cancelled' amount (potential obligation loss)
    # This is the "at-risk" money: obligated funds that were not yet spent
    # when the grant was cancelled.
    obligation_loss_values = (
    df_for_period[COL_DB_TOTAL_OBLIGATED] - 
    df_for_period[COL_DB_TOTAL_OUTLAYED]
    ).clip(lower=0)

    # the total losses for each category
    conditions = [
    (df_for_period['Category'] == 'Cancelled'),
    (df_for_period['Category'] == 'Rescinded')
    ]

    choices = [
        obligation_loss_values,    
        rescinded_impact_values      
    ]
    df_for_period['financial_impact'] = np.select(conditions, choices, default=0)


    
    # Filter the DataFrame for this period into 'Cancelled' and 'Rescinded'
    cancelled_df = df_for_period[df_for_period['Category'] == 'Cancelled'].copy()
    rescinded_df = df_for_period[df_for_period['Category'] == 'Rescinded'].copy()

    # Log the high-level counts for this specific period
    print(f"Total Grants in Period: {len(df_for_period)}")
    print(f"  - Cancelled:   {len(cancelled_df)}")
    print(f"  - Rescinded:   {len(rescinded_df)}")
    
    if df_for_period.empty:
        print("No data for this period. Skipping report.")
        # Return None or an empty structure if no data
        return None


    # Total financial impact
    rescinded_losses_amount = rescinded_df['financial_impact'].sum()
    cancelled_losses_amount = cancelled_df['financial_impact'].sum()
    fundscope_total = df_for_period[COL_DB_TOTAL_OBLIGATED].sum()
    finance_scope_total = df_for_period[COL_DB_TOTAL_OUTLAYED].sum()
    total_financial_impact = rescinded_losses_amount  + cancelled_losses_amount


    # --- Print Summary Statistics ---
    print("\n--- Financial Impact Summary ---")
    print(f"  - Rescinded Loss (Clawback): ${rescinded_losses_amount:,.2f}")
    print(f"  - Cancelled Loss (At-Risk): ${cancelled_losses_amount:,.2f}")
    print(f"  - TOTAL FINANCIAL IMPACT:   ${total_financial_impact:,.2f}")
    
    # Get total counts
    total_count = len(df_for_period)
    cancelled_count = len(cancelled_df)
    rescinded_count = len(rescinded_df)
    
    # Calculate percentages
    # Use a small epsilon (1e-9) to avoid division by zero if total_count is 0
    percent_cancelled = (cancelled_losses_amount / (fundscope_total + 1e-9)) * 100
    percent_rescinded = (rescinded_losses_amount / (finance_scope_total + 1e-9)) * 100

    # Create the report DataFrame
    report_data = {
        'Category': ['Cancelled', 'Rescinded'],
        'Count': [cancelled_count, rescinded_count],
        'Financial_Impact': [cancelled_losses_amount, rescinded_losses_amount],
        'Percentage': [percent_cancelled, percent_rescinded]
    }
    df_report = pd.DataFrame(report_data)
    print("\n--- Impact Report DataFrame (for this period) ---")
    print(df_report)
    
    # Create the final single-row summary DataFrame to be returned
    # This is what gets collected in the main loop
    summary_row = pd.DataFrame({
        'Fiscal_Year': [report_label],
        'Total_Grants': [total_count],
        'Cancelled_Count': [cancelled_count],
        'percent_Cancelled(%)': [percent_cancelled],
        'Rescinded_Count': [rescinded_count],
        'percent_Rescinded(%)': [percent_rescinded],
        'Cancelled_Loss': [cancelled_losses_amount],
        'Rescinded_Loss': [rescinded_losses_amount],
        'Total_Impact': [total_financial_impact],
        'Finance_Scope_Total(Outlay)': [finance_scope_total],
        'Fund_Scope_Total(Obligated)': [fundscope_total]
    })
    
    # Set the Fiscal_Year as the index for easier aggregation later
    summary_row = summary_row.set_index('Fiscal_Year')
    
    return summary_row,df_for_period

    # =============================================================================
    # --- NEW: Percentage of Funding Cancelled by City and Program ---
    # =============================================================================

    # Step 1: Create cancelled_dollars column
    df_for_final_impact['cancelled_dollars'] = df_for_final_impact.apply(
        lambda x: x['total_obligated_amount'] if x['Category'] == 'Cancelled' else 0,
        axis=1
    )

    # Step 2: City-level percentage
    city_pct_summary = df_for_final_impact.groupby('recipient_city_name', dropna=False).agg(
        total_funding=('total_obligated_amount', 'sum'),
        cancelled_funding=('cancelled_dollars', 'sum')
    ).reset_index()

    city_pct_summary['pct_funding_cancelled'] = (
        city_pct_summary['cancelled_funding'] / 
        city_pct_summary['total_funding'].replace(0, float('nan'))
    ) * 100

    city_pct_summary = city_pct_summary.sort_values('pct_funding_cancelled', ascending=False)

    print("\n--- City-Level % Funding Cancelled (Top 10) ---")
    print(city_pct_summary.head(10).to_string(index=False))

    # Step 3: Program-level percentage
    program_pct_summary = df_for_final_impact.groupby('award_description', dropna=False).agg(
        total_funding=('total_obligated_amount', 'sum'),
        cancelled_funding=('cancelled_dollars', 'sum')
    ).reset_index()

    program_pct_summary['pct_funding_cancelled'] = (
        program_pct_summary['cancelled_funding'] / 
        program_pct_summary['total_funding'].replace(0, float('nan'))
    ) * 100

    program_pct_summary = program_pct_summary.sort_values('pct_funding_cancelled', ascending=False)

    print("\n--- Program-Level % Funding Cancelled (Top 10) ---")
    print(program_pct_summary.head(10).to_string(index=False))

# =============================================================================
# --- Part 2: Data Preprocessing for Visualization ---
# =============================================================================

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocesses summary_df, removes the grand total row, and resets the index.
    """
    df_plot = df.drop("All Years (Total)", errors='ignore')
    df_plot = df_plot.reset_index().rename(columns={'Fiscal_Year_Index': 'Fiscal_Year'})
    return df_plot

# --- Helper Function: Format Y-axis ---
def format_billions(x, pos):
    """
    Formats the Y-axis ticks into billions (B).
    """
    if x == 0:
        return '0'
    return f'{x*1e-9:.1f}B'


# =============================================================================
# --- Part 3: Visualization Functions ---
# =============================================================================

def plot_counts_trend(df: pd.DataFrame):
    """
    1. Plots the annual trend for "Cancelled_Count" and "Rescinded_Count" (Line Chart).
       (Modification: Added data labels, changed style and color)
    """
    print("Generating Chart 1: Counts Trend (Line Chart)...")
    
    sns.set_style("white") 
    
    # Create Figure and Axes
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Use Pandas' plot functionality
    df.plot(
        kind='line',
        x='Fiscal_Year',
        y=['Cancelled_Count', 'Rescinded_Count'],
        marker='o', # Add data point markers
        ax=ax,
        colormap='coolwarm' 
    )
    
    for i in df.index:
        y_cancelled = df.loc[i, 'Cancelled_Count']
        y_rescinded = df.loc[i, 'Rescinded_Count']
        
        # Add text, 'ha' (horizontal) and 'va' (vertical) alignment helps positioning
        ax.text(i, y_cancelled, f' {y_cancelled}', ha='left', va='center', fontsize=9, color='blue')
        ax.text(i, y_rescinded, f' {y_rescinded}', ha='left', va='center', fontsize=9, color='red')
    
    # Slightly extend the X-axis range so the last point's label is fully visible
    ax.set_xlim(left=ax.get_xlim()[0] - 0.1, right=ax.get_xlim()[1] + 0.3)
    # --- Labels added ---

    
    # Set chart properties
    ax.set_title('Cancelled & Rescinded Counts by Fiscal Year', fontsize=16)
    ax.set_xlabel('Fiscal Year')
    ax.set_ylabel('Count')
    ax.legend(title='Count Type')
    ax.tick_params(axis='x', rotation=45) # Rotate X-axis labels
    
    sns.despine() # Remove top and right borders
    plt.savefig(os.path.join(config.IMAGES_DIR, 'cancelled_rescinded_counts_trend.png'), dpi=300)
    plt.tight_layout()
    plt.show()

def plot_losses_stacked_bar_with_pct(df: pd.DataFrame):
    """
    2. Plots the annual trend for "Cancelled_Loss" and "Rescinded_Loss" (Stacked Bar Chart)
       and annotates each bar with its respective percentage.
       (Modification: Changed style and color)
    """
    print("Generating Chart 2: Losses Trend (Stacked Bar with Percentages)...")
    
    sns.set_style("white")
    
    # Create Figure and Axes
    fig, ax = plt.subplots(figsize=(12, 7)) 
    
    # Plot the stacked bar chart (Y-axis is absolute amount)
    df.plot(
        kind='bar',
        stacked=True,
        x='Fiscal_Year',
        y=['Cancelled_Loss', 'Rescinded_Loss'],
        ax=ax,
        width=0.8,
        colormap='coolwarm' # Modification 3: Change color
    )
    
    # --- Add percentage labels  ---
    total_loss = df['Cancelled_Loss'] + df['Rescinded_Loss']
    cancelled_pct = (df['Cancelled_Loss'] / total_loss).fillna(0)
    rescinded_pct = (df['Rescinded_Loss'] / total_loss).fillna(0)

    cancelled_labels = [f'{p:.0%}' for p in cancelled_pct]
    rescinded_labels = [f'{p:.0%}' for p in rescinded_pct]
    
    for i, container in enumerate(ax.containers):
        labels_to_add = []
        if i == 0: # Cancelled_Loss (Usually the blue end of 'coolwarm')
            pct_values = cancelled_pct
            base_labels = cancelled_labels
        else: # Rescinded_Loss (Usually the red end of 'coolwarm')
            pct_values = rescinded_pct
            base_labels = rescinded_labels
            
        for j, val in enumerate(pct_values):
            if val > 0.05: # Threshold (5%)
                labels_to_add.append(base_labels[j])
            else:
                labels_to_add.append('') # Don't show label if too small

        ax.bar_label(
            container,
            labels=labels_to_add, 
            label_type='center', 
            fmt='%s',  
            color='white', # Both ends of 'coolwarm' are dark, so white text is still suitable
            fontsize=9,
            weight='bold'
        )
    # --- Labels added ---
    
    # Set chart properties
    ax.set_title('Cancelled & Rescinded Losses by Fiscal Year (Stacked Bar)', fontsize=16)
    ax.set_xlabel('Fiscal Year')
    ax.set_ylabel('Loss Amount ($)')
    
    # Format Y-axis to billions (B)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(format_billions))
    
    # Rotate X-axis labels
    ax.tick_params(axis='x', rotation=45)
    
    # Adjust legend position
    ax.legend(title='Loss Type', loc='upper left', bbox_to_anchor=(1.01, 1))
    
    sns.despine() # Remove top and right borders
    plt.savefig(os.path.join(config.IMAGES_DIR, 'cancelled_rescinded_losses_stacked_bar.png'), dpi=300)
    plt.tight_layout()
    plt.show()



# %%
def run_financial_summary(df_classified = None):
    """
    Main pipeline function to generate reports.
    It loops through each year and calls the reporting function.
    """
    

    if df_classified is None:
        print("Running in Standalone Mode - Fetching Data...")
        df_classified, _, _ = definition_pipeline_func(
            config.START_DATE, 
            config.END_DATE, 
            config.START_YEAR, 
            config.END_YEAR
        )
    else:
        print(f"Using provided dataset with {len(df_classified)} rows.")
    print(f"\n[STEP 1] ...Pipeline complete. Received {len(df_classified)} total classified grants.")

    # --- Step 2: Loop through each year and calculate impact ---
    print("\n[STEP 2] Starting loop to calculate financial impact by year...")
    
    # Add a 'Fiscal Year' column to the DataFrame for easier filtering
    if 'award_latest_action_date_fiscal_year' not in df_classified.columns:
        print(f"[ERROR] Required column 'award_latest_action_date_fiscal_year' not in DataFrame.", file=sys.stderr)
        return None
        
    df_classified['Fiscal Year'] = df_classified['award_latest_action_date_fiscal_year'].astype(str)
    
    # Get a unique, sorted list of fiscal years present in the data
    f_years = sorted(df_classified['Fiscal Year'].unique())
    
    # Add an "All Years" category to the list for a grand total report
    f_years_with_total = f_years + ["All Years (Total)"]
    print(f"Identified fiscal years for analysis: {f_years}")
    
    impact_dfs_list = [] # To store the summary row from each loop

    # Loop through each year (and "All Years")
    for year in f_years:
        print(f"\n--- Processing Fiscal Year: {year} ---")
        # Filter the main DataFrame to get data *only* for this year
        df_slice = df_classified[df_classified['Fiscal Year'] == year]
        report_label = f"Fiscal Year {year}"
        # Run the impact calculation function for this slice of data
        yearly_impact_summary,_ = calculate_and_report_impact(df_slice, report_label)
        
        if yearly_impact_summary is not None:
            # Add the resulting summary row to our list
            impact_dfs_list.append(yearly_impact_summary)

    # Finally, process the "All Years" total 
    print(f"\n--- Processing: All Years total  ---")
    years_impact_summary,df_for_final_impact = calculate_and_report_impact(df_classified, "All Years (Total)")
    impact_dfs_list.append(years_impact_summary)


    print("\n" + "="*50)
    print("--- Yearly Impact Loop Complete ---")
    print("="*50)

    # --- Step 3: Combine results and generate final plots ---
    print("\n[STEP 3] Combining all yearly reports into a final summary table...")
    
    if not impact_dfs_list:
        print("No impact data was generated. Cannot create summary.", file=sys.stderr)
        return None

    try:
        summary_df = pd.concat(impact_dfs_list)
        summary_df.index.name = "Fiscal_Year" # Rename the index
        print(f'\n--- FINAL FINANCIAL IMPACT SUMMARY (Wide Table) ---')
        print(summary_df)
        
        # 1. Preprocess the final summary table for plotting
        print("\n[STEP 4] Preprocessing summary data for visualization...")
        df_for_plotting = preprocess_data(summary_df)
    
        print("\n[STEP 5] Generating final visualizations...")
        # 2. Execute final plotting functions
        # Plot 1: Trend of counts
        plot_counts_trend(df_for_plotting)
        # Plot 2: Stacked bar of financial losses
        plot_losses_stacked_bar_with_pct(df_for_plotting)
    except Exception as e:
        print(f"Error during final summary or plotting: {e}", file=sys.stderr)
        return None



    # --- Write DataFrames to SQLite database ---
    # save summary_df to local csv file
    summary_df.to_csv(os.path.join(config.OUTPUT_DIR, "summary_cancelled_rescinded_YOY.csv"))


    print(f"\n--- Writing results to SQLite database ({config.DB_PATH}) ---")

    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            
            # Write the first DataFrame: summary_df
            print(f"Writing table: '{config.TABLE_SUMMARY}'...")
            summary_df.to_sql(
                config.TABLE_SUMMARY,
                con=conn,
                if_exists='replace',  
                index=False           
            )
            
            # Write the second DataFrame: df_for_final_impact
            print(f"Writing table: '{config.TABLE_DETAILS}'...")
            df_for_final_impact.to_sql(
                config.TABLE_DETAILS,
                con=conn,
                if_exists='replace',
                index=False
            )
        
        print("...Database write successful.")
        
        print("\n===============================================")
        print("=== SCRIPT EXECUTION FINISHED SUCCESSFULLY ===")
        print("===============================================")
        return summary_df,df_for_final_impact
    except sqlite3.Error as e:
        print(f"!!! Error occurred while writing to database: {e}")
        

       
if __name__ == "__main__":
    run_financial_summary()





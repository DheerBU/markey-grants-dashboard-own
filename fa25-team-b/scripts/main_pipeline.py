"""
Master Orchestrator Script
==========================
Coordinates the entire Data Science Pipeline.
Using a unified database architecture (usaspending.db).
"""

import sys
import os
import time
import argparse

# Global Config
import config

# Modules
import Download_Transactions
import Data_Processing
import Grant_Classification_Logic
import Financial_impact_report
import Demographics_Data_processing        
import Cities_visual_pipeline # The visualization script
import data_visualizations

def run_full_pipeline(skip_etl=False, run_download=False):
    start_time = time.time()
    print("="*80)
    print("🚀 STARTING MASSACHUSETTS FINANCIAL IMPACT PIPELINE")
    print(f"   Database: {config.DB_PATH}")
    print("="*80)
    # ---------------------------------------------------------
    # PHASE 0: DATA ACQUISITION (Optional)
    # ---------------------------------------------------------
    if run_download:
        print("\n[PHASE 0] DOWNLOADING FRESH DATA FROM API...")
        try:
            Download_Transactions.download_transaction_csv()
        except Exception as e:
            print(f"❌ Critical Error in Data Download: {e}")
            sys.exit(1)
    else:
        print("\n[PHASE 0] SKIPPING DATA DOWNLOAD (Using existing local CSVs)")

    # ---------------------------------------------------------
    # PHASE 1: FINANCIAL DATA ENGINEERING
    # ---------------------------------------------------------
    if not skip_etl:
        print("\n[PHASE 1] BUILDING FINANCIAL DATABASE...")
        try:
            # Only runs the heavy Financial CSV processing here
            Data_Processing.run_pipeline() 
        except Exception as e:
            print(f"❌ Critical Error in Financial ETL: {e}")
            sys.exit(1)
    else:
        print("\n[PHASE 1] SKIPPING FINANCIAL ETL (Using existing DB)")

    # ---------------------------------------------------------
    # PHASE 2: CORE LOGIC & CLASSIFICATION
    # ---------------------------------------------------------
    print("\n[PHASE 2] APPLYING BUSINESS LOGIC (Cancelled/Rescinded)...")
    try:
        df_classified, _, _ = Grant_Classification_Logic.definition_pipeline_func(
            config.START_DATE, config.END_DATE, config.START_YEAR, config.END_YEAR
        )
        print(f"   ✅ Logic applied. Ready for analysis.")
    except Exception as e:
        print(f"❌ Error in Business Logic: {e}")
        sys.exit(1)

    # ---------------------------------------------------------
    # PHASE 3: ANALYSIS & VISUALIZATION
    # ---------------------------------------------------------
    print("\n[PHASE 3] RUNNING ANALYSIS & VISUALIZATION...")

    # Step 3.1: Financial Impact Analysis
    # Calculates losses and saves 'financial_impact_details' table to DB
    try:
        Financial_impact_report.run_financial_summary(df_classified)
    except Exception as e:
        print(f"❌ Error in Financial Analysis: {e}")
        return
    
    # Step 3.2: visualizations generation Pipeline 
    try:
        data_visualizations.generate_visuals()
    except Exception as e:
        print(f"❌ Error in Data Visualizations: {e}")
        return

    # Step 3.2: Census Data Pipeline (Moved here as requested)
    # Fetches population data and adds 'census_combined_ma_places' table to DB
    # Must run BEFORE Cities_visual_pipeline
    try:
        Demographics_Data_processing.Census_Data_Pipeline()
    except Exception as e:
        print(f"❌ Error in Census Pipeline: {e}")
        return

    # Step 3.3: City Visualization (The final merger)
    # Joins 'financial_impact_details' AND 'census_combined_ma_places' from the same DB
    try:
        Cities_visual_pipeline.cities_visualization()
    except Exception as e:
        print(f"❌ Error in City Visualization: {e}")
        return

    # ---------------------------------------------------------
    # FINISH
    # ---------------------------------------------------------
    elapsed = time.time() - start_time
    print("\n" + "="*80)
    print(f"🎉 PIPELINE COMPLETED in {elapsed:.2f} seconds")
    print(f"   Check outputs in: {config.OUTPUT_DIR}")
    print("="*80)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--skip-etl', action='store_true', help="Skip raw CSV loading")
    parser.add_argument('--run_download', action='store_true', help="Fetch fresh data from USAspending API before running")
    args = parser.parse_args()
    
    run_full_pipeline(skip_etl=args.skip_etl, run_download=args.run_download)
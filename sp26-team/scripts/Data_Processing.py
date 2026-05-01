import pandas as pd
import sqlite3
import sys
import os
import time
from sqlalchemy import create_engine, inspect, text
import config

# ==============================================================================
# --- 1. GLOBAL CONFIGURATION ---
# ==============================================================================
# Manage all configurations

# --- Database Configuration ---
DB_PATH = config.DB_PATH
db_engine = None
# --- General Configuration ---
CHUNK_SIZE = 100000

# --- Step 1: Load Transactions CSV ---
CSV_TRANSACTIONS = config.CSV_TRANSACTIONS
TABLE_TRANSACTIONS = config.TABLE_TRANSACTIONS

# Step 1 CSV column definitions
CSV_AWARD_ID = 'Award ID'
CSV_ACTION_DATE = 'Action Date'
CSV_TRANSACTION_AMT = 'Transaction Amount'
CSV_ACTION_TYPE = 'Action Type'
CSV_RECIPIENT_NAME = 'Recipient Name'

STEP1_COLS_TO_USE = [
    CSV_AWARD_ID, CSV_ACTION_DATE, CSV_TRANSACTION_AMT,
    CSV_ACTION_TYPE, CSV_RECIPIENT_NAME
]
STEP1_DTYPE_SPEC = {
    CSV_AWARD_ID: str,
    CSV_ACTION_TYPE: str,
    CSV_RECIPIENT_NAME: str
}

# --- Step 2: Load Prime Summaries CSV ---
CSV_PRIME_AWARD = config.CSV_PRIME_AWARD
TABLE_PRIME_SUMMARIES = 'prime_summaries_2020_plus_csv'
FILTER_START_YEAR = int(config.START_YEAR)
YEAR_COLUMN = 'award_base_action_date_fiscal_year'

# --- Step 3: Create Lean Table ---
# Note: Step 3's input (ORIGINAL) is Step 2's output (TABLE_PRIME_SUMMARIES)
TABLE_LEAN_DATA = 'project_lean_data'
LEAN_TABLE_COLS = [
    'assistance_award_unique_key', 
    'award_id_fain',
    'total_obligated_amount', 
    'total_outlayed_amount', 
    'total_funding_amount',
    'award_latest_action_date', 
    'award_latest_action_date_fiscal_year', 
    'award_base_action_date', 
    'award_base_action_date_fiscal_year',
    'period_of_performance_start_date', 
    'period_of_performance_current_end_date', 
    'primary_place_of_performance_scope',
    'primary_place_of_performance_state_name',
    'primary_place_of_performance_city_name',
    'awarding_agency_code', 
    'awarding_agency_name', 
    'funding_agency_code', 
    'funding_agency_name',
    'recipient_city_code', 
    'recipient_city_name', 
    'recipient_state_code', 
    'recipient_state_name', 
    'assistance_type_code', 
    'assistance_type_description', 
    'prime_award_base_transaction_description',
    'record_type_code',
    'usaspending_permalink', 
    'last_modified_date'
]

# ==============================================================================
# --- 2. PIPELINE FUNCTIONS (STEPS) ---
# ==============================================================================

def step1_load_transactions():
    """
    Step 1: Load the raw Transactions CSV into a temporary table.
    We aggregate by Award ID to get total amounts early if possible, 
    or just load raw data for processing.
    """
    print(f"--- Step 1: Validating CSV file '{CSV_TRANSACTIONS}' ---")
    if not os.path.exists(CSV_TRANSACTIONS):
        print(f"Error: File '{CSV_TRANSACTIONS}' not found.", file=sys.stderr)
        # Raise exception to stop the pipeline
        raise FileNotFoundError(f"Missing required file: {CSV_TRANSACTIONS}")
    
    print("File found. Proceeding with database import...")
    total_rows_written = 0
    
    try:
        print(f"--- Step 1: Connecting to '{DB_PATH}' and writing to table '{TABLE_TRANSACTIONS}' ---")
        
        with sqlite3.connect(DB_PATH) as conn:
            print(f"Reading CSV in chunks of {CHUNK_SIZE} rows...")
            
            csv_iterator = pd.read_csv(
                CSV_TRANSACTIONS,
                usecols=STEP1_COLS_TO_USE,
                dtype=STEP1_DTYPE_SPEC,
                chunksize=CHUNK_SIZE
            )
            
            first_chunk = True
            for chunk_df in csv_iterator:

                # --- Data Type Conversions ---
                # Convert date column, invalid dates will become NaT
                if CSV_ACTION_DATE in chunk_df.columns:
                    chunk_df[CSV_ACTION_DATE] = pd.to_datetime(chunk_df[CSV_ACTION_DATE], errors='coerce')
                
                # Convert amount column, invalid numbers will become NaN
                if CSV_TRANSACTION_AMT in chunk_df.columns:
                    chunk_df[CSV_TRANSACTION_AMT] = pd.to_numeric(chunk_df[CSV_TRANSACTION_AMT], errors='coerce')
                # --- End of Conversions ---

                write_mode = 'replace' if first_chunk else 'append'
                
                chunk_df.to_sql(
                    TABLE_TRANSACTIONS,
                    conn,
                    if_exists=write_mode,
                    index=False
                )
                
                total_rows_written += len(chunk_df)
                first_chunk = False
                print(f"  ... processed {total_rows_written} total rows ...")

            print(f"\nSuccessfully wrote {total_rows_written} total records to '{TABLE_TRANSACTIONS}'.")
            
            print(f"--- Step 1: Creating index on '{CSV_AWARD_ID}' column ---")
            index_sql = f'CREATE INDEX IF NOT EXISTS idx_{TABLE_TRANSACTIONS}_award_id ON {TABLE_TRANSACTIONS} ("{CSV_AWARD_ID}")'
            conn.execute(index_sql)
            print("Index created successfully.")

    except Exception as e:
        print(f"--- Step 1 FAILED ---", file=sys.stderr)
        # Re-raise the exception so the main function can catch it and stop
        raise e

# ------------------------------------------------------------------------------

def step2_load_prime_summaries():
    """
    Step 2: Load data from 'Assistance_PrimeAwardSummaries...' CSV to 'prime_summaries_2020_plus_csv'
    """
    global db_engine # Use the global engine initialized in main
    
    csv_path = CSV_PRIME_AWARD
    table_name = 'prime_summaries_2020_plus_csv'

    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found '{csv_path}'.", file=sys.stderr)
        raise FileNotFoundError(f"Missing required file: {csv_path}")

    print(f"--- Step 2: Starting to process '{csv_path}'... ---")
    
    # --- Step 2a: Drop old table to ensure a reset ---
    try:
        inspector = inspect(db_engine)
        if table_name in inspector.get_table_names():
            print(f"Found existing table '{table_name}'. Deleting to reset...")
            with db_engine.connect() as connection:
                connection.execute(text(f'DROP TABLE "{table_name}"'))
            print(f"Table '{table_name}' successfully deleted.")
    except Exception as e:
        print(f"Error: Could not delete old table '{table_name}': {e}", file=sys.stderr)
        print("Stopping execution to prevent appending to old data.", file=sys.stderr)
        raise e

    # --- Step 2b: Read and write in chunks ---
    try:
        reader = pd.read_csv(csv_path, chunksize=CHUNK_SIZE, dtype=str, low_memory=False)
        
        total_rows_processed = 0
        total_rows_saved = 0
        
        for i, chunk in enumerate(reader):
            total_rows_processed += len(chunk)
            print(f"Processing '{csv_path}' - Chunk {i+1} (Processed {total_rows_processed} rows)...")
            
            if YEAR_COLUMN in chunk.columns:
                fiscal_year_numeric = pd.to_numeric(chunk[YEAR_COLUMN], errors='coerce')
                filtered_chunk = chunk[fiscal_year_numeric.ge(FILTER_START_YEAR)]
            else:
                print(f"Warning: Column '{YEAR_COLUMN}' not found. Skipping year filter for this chunk.")
                filtered_chunk = chunk
            
            if filtered_chunk.empty:
                print("  No matching records in this chunk.")
                continue
                
            rows_saved_in_chunk = len(filtered_chunk)
            total_rows_saved += rows_saved_in_chunk
            
            print(f"  Found {rows_saved_in_chunk} matching records, saving to database (appending)...")
            filtered_chunk.to_sql(
                table_name, 
                db_engine, 
                if_exists='append',
                index=False
            )

        print(f"\n--- '{csv_path}' processing complete ---")
        print(f"Total rows processed: {total_rows_processed}.")
        
        if total_rows_saved == 0:
             print(f"Warning: No data matching filter (Year >= {FILTER_START_YEAR}) was found. Table '{table_name}' is empty.")
        else:
             print(f"Total rows filtered and saved: {total_rows_saved} into table '{table_name}'.")

    except Exception as e:
        print(f"--- Step 2 FAILED ---", file=sys.stderr)
        raise e

# ------------------------------------------------------------------------------

def step3_create_lean_table():
    """
    Step 3: Create 'project_lean_data' lean table from 'prime_summaries_2020_plus_csv'
    """
    original_table = TABLE_PRIME_SUMMARIES
    new_table = TABLE_LEAN_DATA
    columns = LEAN_TABLE_COLS

    # List of date columns to convert using SQLite's DATE() function
    DATE_COLS_TO_CONVERT = [
        'award_latest_action_date', 
        'award_base_action_date', 
        'period_of_performance_start_date', 
        'period_of_performance_current_end_date', 
        'last_modified_date'
    ]


    print(f"--- Step 3: Creating new lean table {new_table} from {original_table} ---")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            
            # 1. Format column names
            # Build the SELECT statement, converting date columns
            select_expressions = []
            for col in columns:
                if col in DATE_COLS_TO_CONVERT:
                    # Convert this column to a date, and keep its original name
                    select_expressions.append(f'DATE("{col}") AS "{col}"')
                else:
                    # Keep this column as is (e.g., year columns)
                    select_expressions.append(f'"{col}"')
            cols_sql = ", ".join(select_expressions)
            
            # 2. Drop old table
            print(f"Dropping old table (if it exists): {new_table}...")
            cursor.execute(f"DROP TABLE IF EXISTS {new_table};")

            # 3. Create new table (CREATE TABLE AS SELECT)
            print(f"Creating new lean table...")
            create_table_query = f"""
            CREATE TABLE {new_table} AS
            SELECT {cols_sql}
            FROM {original_table};
            """
            cursor.execute(create_table_query)
            print("New table created successfully!")

            # 4. Validate row count
            cursor.execute(f"SELECT COUNT(*) FROM {new_table};")
            count = cursor.fetchone()[0]
            print(f"Table '{new_table}' contains a total of {count} rows.")
            
            # 5. (Important) Create index for 'award_id_fain'
            print(f"Creating index for 'award_id_fain' column...")
            cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_fain_lean ON {new_table} (award_id_fain);")
            print("Index created successfully.")
            
    except sqlite3.Error as e:
        print(f"An SQLite error occurred: {e}", file=sys.stderr)
        print(f"Please check table name '{original_table}' and column names.", file=sys.stderr)
        raise e
    except Exception as e:
        print(f"--- Step 3 FAILED ---", file=sys.stderr)
        raise e

# ==============================================================================
# --- 3. MAIN PIPELINE EXECUTION ---
# ==============================================================================

def run_pipeline():
    """
    Runs the entire ETL (Extract, Transform, Load) pipeline in sequence.
    """
    global db_engine
    
    print("==================================================")
    print(f"ETL DATA PIPELINE STARTED")
    print(f"Database: {DB_PATH}")
    print("==================================================")
    
    try:
        # --- Initialization ---
        # Create SQLAlchemy engine for Step 2
        db_engine = create_engine(f"sqlite:///{DB_PATH}")

        # --- Run Step 1 ---
        print("\n[PIPELINE] === STARTING STEP 1: Load Transactions CSV ===")
        step1_load_transactions()
        print(f"[PIPELINE] === STEP 1 FINISHED ===")

        # --- Run Step 2 ---
        # (Load Prime Summaries, Step 3 depends on this)
        print("\n[PIPELINE] === STARTING STEP 2: Load Prime Summaries CSV ===")
        step2_load_prime_summaries()
        print(f"[PIPELINE] === STEP 2 FINISHED ===")

        # --- Run Step 3 ---
        # (Create lean table, depends on Step 2)
        print("\n[PIPELINE] === STARTING STEP 3: Create Lean Data Table ===")
        step3_create_lean_table()
        print(f"[PIPELINE] === STEP 3 FINISHED ===")

    except Exception as e:
        print("\n==================================================", file=sys.stderr)
        print(f"ETL PIPELINE FAILED", file=sys.stderr)
        print(f"Error: {e}", file=sys.stderr)
        print("==================================================", file=sys.stderr)
        sys.exit(1) # Exit and return error code

    # --- Success ---
    print("\n==================================================")
    print(f"ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("==================================================")


if __name__ == "__main__":
    run_pipeline()

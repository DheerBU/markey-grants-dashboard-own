
import sqlite3
import pandas as pd
import os

def create_lite_db():
    source_db = 'usaspending.db'
    target_db = 'usaspending_lite.db'
    
    if os.path.exists(target_db):
        os.remove(target_db)
        
    print(f"Connecting to {source_db}...")
    conn_source = sqlite3.connect(source_db)
    conn_target = sqlite3.connect(target_db)
    
    try:
        # 1. Copy temp_aggregated_transactions (Select only used columns)
        print("Copying temp_aggregated_transactions...")
        # Used cols: "Action Date", "Transaction Amount", "Award ID", "Action Type"
        query_trans = 'SELECT "Action Date", "Transaction Amount", "Award ID", "Action Type" FROM temp_aggregated_transactions'
        df_trans = pd.read_sql_query(query_trans, conn_source)
        df_trans.to_sql('temp_aggregated_transactions', conn_target, index=False)
        print(f"  - Rows: {len(df_trans)}")
        
        # 2. Copy project_lean_data (Select only used columns)
        print("Copying project_lean_data...")
        # Used cols: award_id_fain, total_obligated_amount, total_outlayed_amount, recipient_city_name, awarding_agency_name, award_description
        query_lean = 'SELECT award_id_fain, total_obligated_amount, total_outlayed_amount, recipient_city_name, awarding_agency_name, award_description FROM project_lean_data'
        df_lean = pd.read_sql_query(query_lean, conn_source)
        df_lean.to_sql('project_lean_data', conn_target, index=False)
        print(f"  - Rows: {len(df_lean)}")
        
        print("Lite DB created successfully.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn_source.close()
        conn_target.close()

if __name__ == "__main__":
    create_lite_db()

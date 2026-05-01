"""
Script to add awarding_agency_name column to the usaspending_lite.db
by reading from the geocoded grants CSV file.
"""
import sqlite3
import pandas as pd
import os

def add_agency_column():
    # Paths
    lite_db = os.path.join(os.path.dirname(__file__), 'usaspending_lite.db')
    geocoded_csv = '/Users/enochngan/ds-markey-grants/ds-markey-grants/fa25-team-a/data/grants_geocoded_checkpoint.csv'
    
    if not os.path.exists(geocoded_csv):
        print(f"Error: Geocoded CSV not found at {geocoded_csv}")
        return False
    
    if not os.path.exists(lite_db):
        print(f"Error: Lite database not found at {lite_db}")
        return False
    
    print(f"Reading geocoded CSV from {geocoded_csv}...")
    # Read only the columns we need
    df_geocoded = pd.read_csv(
        geocoded_csv,
        usecols=['award_id_fain', 'awarding_agency_name'],
        dtype={'award_id_fain': str, 'awarding_agency_name': str}
    )
    
    # Remove duplicates, keeping first occurrence
    df_geocoded = df_geocoded.drop_duplicates(subset=['award_id_fain'], keep='first')
    print(f"  - Loaded {len(df_geocoded)} unique awards")
    
    print(f"Connecting to lite database...")
    conn = sqlite3.connect(lite_db)
    
    try:
        # Add the new column if it doesn't exist
        cursor = conn.cursor()
        cursor.execute("""
            ALTER TABLE project_lean_data 
            ADD COLUMN awarding_agency_name TEXT
        """)
        print("  - Added awarding_agency_name column")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("  - Column already exists, updating values...")
        else:
            raise
    
    # Update the column with values from the CSV
    print("Updating awarding_agency_name values...")
    df_geocoded.to_sql('temp_agency_data', conn, index=False, if_exists='replace')
    
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE project_lean_data
        SET awarding_agency_name = (
            SELECT awarding_agency_name FROM temp_agency_data
            WHERE temp_agency_data.award_id_fain = project_lean_data.award_id_fain
        )
        WHERE award_id_fain IN (SELECT award_id_fain FROM temp_agency_data)
    """)
    
    updated_rows = cursor.rowcount
    conn.commit()
    
    # Clean up temp table
    cursor.execute("DROP TABLE temp_agency_data")
    conn.commit()
    
    print(f"  - Updated {updated_rows} rows")
    print("Done!")
    conn.close()
    return True

if __name__ == "__main__":
    add_agency_column()

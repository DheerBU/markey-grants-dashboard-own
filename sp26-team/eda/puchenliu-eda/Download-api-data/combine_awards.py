import pandas as pd

# Input and output file paths (using relative project directories)
grants_path = "./data/MA_federal_grants.csv"
payments_path = "./data/MA_federal_payments.csv"
output_path = "./processed/combined_awards.csv"

# Load grant metadata
grants = pd.read_csv(grants_path)
# Load payment records
payments = pd.read_csv(payments_path)

# Combine both datasets into a single DataFrame
combined = pd.concat([grants, payments], ignore_index=True)

# Remove duplicate awards based on Award ID
combined = combined.drop_duplicates(subset=["Award ID"])

# Save the merged dataset
combined.to_csv(output_path, index=False)

print(f"Combined dataset saved to {output_path}")
print(f"Total records: {combined.shape[0]}, Columns: {combined.shape[1]}")
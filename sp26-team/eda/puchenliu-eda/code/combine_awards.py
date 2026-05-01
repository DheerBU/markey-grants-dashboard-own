import pandas as pd

grants_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_grants.csv"
payments_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_payments.csv"
output_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_awards.csv"

grants = pd.read_csv(grants_path)
payments = pd.read_csv(payments_path)

combined = pd.concat([grants, payments], ignore_index=True)

combined = combined.drop_duplicates(subset=["Award ID"])

combined.to_csv(output_path, index=False)

print(f"Combined dataset saved to {output_path}")
print(f"Total records: {combined.shape[0]}, Columns: {combined.shape[1]}")
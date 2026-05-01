import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

### Setup and Data Loading ###
# Define the file path for the dataset
data_path = "/Users/liupuchen/VsCode/PythonProject/701-project/MA_federal_awards.csv"
# Load the dataset into a pandas DataFrame
df = pd.read_csv(data_path)

# Output basic information about the loaded data
print("Data loaded")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())
print(df.head())

### Descriptive Statistics ###
# Display summary statistics for the 'Award Amount' column
print("Award Amount stats:")
print(df["Award Amount"].describe())
# Display summary statistics for the 'Total Obligation' column
print("Total Obligation stats:")
print(df["Total Obligation"].describe())

# Prepare descriptive statistics for visualization
stats = df["Award Amount"].describe().to_frame().T

### Visualization: Descriptive Statistics Table ###
plt.figure(figsize=(12,3)) 
plt.axis("off")  # Hide axes for table display
# Format statistics in scientific notation for clarity
formatted_stats = stats.applymap(lambda x: f"{x:.2e}")
# Create a table to display descriptive statistics
table = plt.table(cellText=formatted_stats.values,
                  colLabels=formatted_stats.columns,
                  rowLabels=formatted_stats.index,
                  loc="center")
# Customize table font size and scaling
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1.5, 0.9) 
plt.title("Award Amount Descriptive Statistics")
plt.tight_layout()
# Save the statistics table as an image file
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/award_amount_stats_table.png")
print("Descriptive statistics table saved as award_amount_stats_table.png")

### Visualization: Distribution of Award Amounts (Log Scale) ###
plt.figure(figsize=(8,5))
# Cap values at the 95th percentile to reduce the effect of extreme outliers
df["Award Amount"].clip(upper=df["Award Amount"].quantile(0.95)).hist(bins=50)
plt.yscale("log")  # Use logarithmic scale for y-axis to handle skewed distribution
plt.title("Distribution of Award Amounts (95th percentile capped, log scale)")
plt.xlabel("Award Amount")
plt.ylabel("Frequency (log scale)")
plt.tight_layout()
# Save the histogram plot
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/award_amount_distribution_log.png")
print("Award amount distribution plot (log scale) saved as award_amount_distribution_log.png")

### Visualization: Distribution with Signed Logarithmic Scale ###
# Separate positive and negative award amounts for signed log transformation
pos = df["Award Amount"][df["Award Amount"] > 0]
neg = df["Award Amount"][df["Award Amount"] < 0]

plt.figure(figsize=(8,5))
# Plot histogram of log10 of positive award amounts, capped at 95th percentile
plt.hist(np.log10(pos.clip(upper=pos.quantile(0.95))), bins=50, alpha=0.7, label="Positive Awards")
# Plot histogram of negative award amounts using negative log10 scale for symmetry
plt.hist(-np.log10((-neg).clip(upper=(-neg).quantile(0.95))), bins=50, alpha=0.7, label="Cancelled (Negative Awards)")
plt.axvline(0, color="black", linestyle="--")  # Reference line at zero
plt.title("Distribution of Award Amounts (signed log10 scale)")
plt.xlabel("log10(Award Amount) | -log10(|Award Amount|) for negatives")
plt.ylabel("Frequency")
plt.legend()
plt.tight_layout()
# Save the signed log scale distribution plot
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/award_amount_distribution_signed_logx.png")
print("Award amount distribution with signed log10 x-axis saved as award_amount_distribution_signed_logx.png")

### Analysis: Top Awarding Agencies ###
print("Top 10 Awarding Agencies by Award Amount:")
# Aggregate total award amounts by agency and sort to find top 10
top_agencies = df.groupby("Awarding Agency")["Award Amount"].sum().sort_values(ascending=False).head(10)
print(top_agencies)

plt.figure(figsize=(10,6))
# Create a horizontal bar chart for top agencies
top_agencies.plot(kind="barh", color="skyblue")
plt.title("Top 10 Agencies by Total Award Amount")
plt.xlabel("Total Award Amount")
plt.ylabel("Agency")
plt.tight_layout()
# Save the bar chart of top awarding agencies
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/top10_agencies.png")
print("Top 10 agencies plot saved as top10_agencies.png")

### Trend Analysis: Award Amounts Over Time ###
# Convert 'Last Modified Date' to datetime format, coercing errors to NaT
df["Last Modified Date"] = pd.to_datetime(df["Last Modified Date"], errors="coerce")
# Extract year from the 'Last Modified Date'
df["Year"] = df["Last Modified Date"].dt.year
# Group by year and sum award amounts to observe trends
trend = df.groupby("Year")["Award Amount"].sum()

plt.figure(figsize=(8,5))
# Plot total award amount by year as a bar chart
trend.plot(kind="bar")
plt.title("Total Award Amount by Year")
plt.ylabel("Award Amount")
plt.xlabel("Year")
plt.tight_layout()
# Save the trend plot
plt.savefig("/Users/liupuchen/VsCode/PythonProject/701-project/award_trend.png")
print("Award trend plot saved as award_trend.png")

### Identification and Export of Cancelled Awards ###
# Define cancelled awards as those with zero total obligation and either 'revision' award type or zero award amount
cancelled = df[(df["Total Obligation"] == 0) & ((df["Award Type"].str.lower() == "revision") | (df["Award Amount"] == 0))]

# File path to save cancelled awards
cancelled_path = "/Users/liupuchen/VsCode/PythonProject/701-project/cancelled_awards.csv"

# Export cancelled awards to CSV without index
cancelled.to_csv(cancelled_path, index=False)

print(f"Found {cancelled.shape[0]} cancelled awards. Saved to {cancelled_path}")
# Display a preview of cancelled awards with selected columns
print(cancelled[["Award ID", "Awarding Agency", "Award Amount", "Last Modified Date"]].head())
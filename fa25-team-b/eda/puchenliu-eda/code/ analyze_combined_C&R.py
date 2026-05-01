import os
import re
import pandas as pd
import matplotlib.pyplot as plt

### Define base directory for file paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

### Load datasets for cancelled and rescinded awards
cancelled = pd.read_csv(os.path.join(BASE_DIR, "cancelled_awards.csv"))
rescinded = pd.read_csv(os.path.join(BASE_DIR, "rescinded.csv"))

# Add a Status column to distinguish between cancelled and rescinded records
cancelled["Status"] = "Cancelled"
rescinded["Status"] = "Rescinded"

# Convert 'Action Date' columns to datetime where present, coercing errors to NaT
for df in (cancelled, rescinded):
    if "Action Date" in df.columns:
        df["Action Date"] = pd.to_datetime(df["Action Date"], errors="coerce")

### Function to determine the most appropriate amount column for cancelled awards
def _pick_amount_col_for_cancelled(df_can: pd.DataFrame):
    # First, check if 'Transaction Amount' column exists and has non-zero values
    if "Transaction Amount" in df_can.columns:
        s = pd.to_numeric(df_can["Transaction Amount"], errors="coerce")
        if s.abs().sum() > 0:
            return "Transaction Amount", s

    # Search for columns related to cancellation or rescinding amounts using regex
    candidates = [c for c in df_can.columns if re.search(r"(cancel|rescind|deoblig|withdraw|terminat).*(amount|oblig|value|total)?", c, flags=re.I)]
    for c in candidates:
        s = pd.to_numeric(df_can[c], errors="coerce")
        # Return the first column with non-null and non-zero absolute sum values
        if s.notna().sum() and s.abs().sum() > 0:
            return c, s

    # If none found, look for any columns containing 'amount' or 'oblig' as a fallback
    more = [c for c in df_can.columns if re.search(r"(amount|oblig)", c, flags=re.I)]
    for c in more:
        s = pd.to_numeric(df_can[c], errors="coerce")
        if s.notna().sum() and s.abs().sum() > 0:
            return c, s

    # If no suitable column found, return None and a zero-filled series
    return None, pd.Series(0.0, index=df_can.index)

# Identify the amount column and corresponding numeric series for cancelled awards
cancel_col, cancel_series = _pick_amount_col_for_cancelled(cancelled)
print(f"[info] Cancelled Amount column: {cancel_col if cancel_col else 'NONE (all zeros)'}; abs sum={cancel_series.abs().sum():,.2f}")

# Process rescinded amounts: convert 'Transaction Amount' to numeric and take absolute values
resc_amount = pd.to_numeric(rescinded.get("Transaction Amount"), errors="coerce").abs()
rescinded["Value"] = resc_amount.fillna(0)

# Assign absolute values of the selected cancelled amount column to 'Value' column
cancelled["Value"] = cancel_series.abs().fillna(0)

### Prepare dataframes for plotting by selecting relevant columns
need_cols = ["Action Date", "Award Type", "Recipient Name", "Status", "Value"]
cancelled_plot = cancelled[[c for c in need_cols if c in cancelled.columns]].copy()
rescinded_plot = rescinded[[c for c in need_cols if c in rescinded.columns]].copy()

# Combine cancelled and rescinded data for unified analysis
df_plot = pd.concat([cancelled_plot, rescinded_plot], ignore_index=True)

# Ensure required columns exist with default values if missing
if "Action Date" not in df_plot.columns:
    df_plot["Action Date"] = pd.NaT
if "Award Type" not in df_plot.columns:
    df_plot["Award Type"] = "(Unknown)"
if "Recipient Name" not in df_plot.columns:
    df_plot["Recipient Name"] = "(Unknown)"

### Define colors for plotting based on status categories
COLORS = {"Cancelled": "#FF7F50", "Rescinded": "#6495ED"}

### Aggregate total values by Status for bar plot
status_summary = df_plot.groupby("Status")["Value"].sum().reindex(["Cancelled","Rescinded"]).fillna(0)

# Plot total amount comparison between Cancelled and Rescinded awards
plt.figure(figsize=(6,5))
status_summary.plot(kind="bar", color=[COLORS.get(k, "#999999") for k in status_summary.index])
plt.title("Total Amount (Magnitude): Cancelled vs Rescinded")
plt.ylabel("Amount ($)")
plt.yscale("log")  # Use logarithmic scale to accommodate wide range of values
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "combined_total_amount.png"))
plt.close()

### Aggregate values by Award Type and Status for detailed comparison
award_stats = df_plot.groupby(["Award Type","Status"])['Value'].sum().unstack().reindex(columns=["Cancelled","Rescinded"]).fillna(0)

# Create a shortened version of award type labels for readability in plot
award_stats_short = award_stats.copy()
award_stats_short.index = [label if len(str(label)) < 30 else str(label)[:27] + "..." for label in award_stats_short.index]

# Plot Cancelled vs Rescinded amounts by Award Type
plt.figure(figsize=(12,6))
award_stats_short.plot(kind="bar", color=COLORS)
plt.title("Cancelled vs Rescinded by Award Type (Magnitude)")
plt.ylabel("Amount ($)")
plt.yscale("log")  # Log scale for better visualization of differences
plt.xticks(rotation=45, ha="right")  # Rotate x-axis labels for better readability
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "combined_awardtype.png"))
plt.close()

# Inform user of completion and generated output files
print("The combined analysis is completed and the chart is generated：")
print(" - combined_total_amount.png")
print(" - combined_awardtype.png")
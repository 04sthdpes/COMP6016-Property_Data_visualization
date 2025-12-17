import pandas as pd

# --------- Configuration ---------
input_csv = "static/csv/main_14_25/final_reference_mapping.csv"   # Update if needed
output_csv = "static/csv/main_14_25/reference_report_usage.csv"
min_file_usage_threshold = 1              #  Only keep reports used in ≥ N files
# ---------------------------------

#  Load the input file
df = pd.read_csv(input_csv)

# Extract (report_no, filename) pairs
report_file_pairs = []
for _, row in df.iterrows():
    filename = str(row["FileName"]).strip()
    reportnos = str(row.get("ReportNo", "")).split(",")

    for r in reportnos:
        r_clean = r.strip()
        if r_clean.isdigit():
            report_file_pairs.append((r_clean, filename))

# Convert to DataFrame
usage_df = pd.DataFrame(report_file_pairs, columns=["ReportNo", "FileName"])

#  Group and aggregate filenames
report_usage = usage_df.groupby("ReportNo")["FileName"].agg(
    NoOfFilesUsedIn=lambda x: len(set(x)),
    FileNames=lambda x: ", ".join(sorted(set(x)))
).reset_index()

#  Filter and sort
filtered_usage = report_usage[report_usage["NoOfFilesUsedIn"] >= min_file_usage_threshold]
filtered_usage = filtered_usage.sort_values(by="NoOfFilesUsedIn", ascending=False)

#  Save to CSV
filtered_usage.to_csv(output_csv, index=False)
print(f" Saved {len(filtered_usage)} rows to {output_csv}")

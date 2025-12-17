import pandas as pd

# Input and output paths
input_csv = 'static/csv/main_14_25/reference_reportonly.csv'  # Make sure this path is correct
output_csv = 'static/csv/main_14_25/report_to_referenced_by.csv'

# Load the input CSV file
df = pd.read_csv(input_csv)

# Dictionary to store mapping from report number to filenames
report_to_files_map = {}

for _, row in df.iterrows():
    file = row["FileName"].strip()
    if pd.isna(row["ReportNo"]):
        continue
    report_nos = [int(r.strip()) for r in str(row["ReportNo"]).split(",") if r.strip().isdigit()]
    for report in report_nos:
        if report not in report_to_files_map:
            report_to_files_map[report] = []
        report_to_files_map[report].append(file)

# Convert the mapping to a DataFrame
report_reference_df = pd.DataFrame([
    {"FileName": report, "ReferencedBy": ", ".join(sorted(set(files)))}
    for report, files in sorted(report_to_files_map.items())
])

# Save the output CSV
report_reference_df.to_csv(output_csv, index=False)
print(f"Report reference mapping saved to: {output_csv}")

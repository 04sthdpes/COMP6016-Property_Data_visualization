import csv
from collections import defaultdict

# Input and output paths
import csv

# Input and output CSV file paths
input_csv = 'static/csv/main_14_25/references_14_25.csv'
output_csv = 'static/csv/main_14_25/reference_reportonly.csv'

# Step 1: Group ReportNo by FileName
file_to_reports = defaultdict(list)

with open(input_csv, mode="r", encoding="utf-8") as infile:
    reader = csv.DictReader(infile)
    for row in reader:
        file_name = row["FileName"].strip()
        report_no = row["ReportNo"].strip()
        if file_name and report_no:
            file_to_reports[file_name].append(report_no)

# Step 2: Write grouped data to new CSV
with open(output_csv, mode="w", newline='', encoding="utf-8") as outfile:
    writer = csv.DictWriter(outfile, fieldnames=["FileName", "ReportNo"])
    writer.writeheader()
    for file_name, report_list in file_to_reports.items():
        unique_reports = sorted(set(report_list), key=lambda x: int(x))  # optional sorting
        writer.writerow({
            "FileName": file_name,
            "ReportNo": ", ".join(unique_reports)
        })

print(f" Grouped report numbers saved to: {output_csv}")

import csv

# Input and output file paths
input_file = "static/csv/main_14_25/references_14_25.csv"
output_file = "static/csv/main_14_25/rowreferences_14_25.csv"

# Dictionary to group merged data by FileName
reference_map = {}

with open(input_file, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        filename = row["FileName"].strip()
        report_no = row["ReportNo"].strip()
        ahuri_link = row["AHURILink"].strip()
        reference = row["Reference"].strip()

        if filename not in reference_map:
            reference_map[filename] = {
                "ReportNo": [],
                "AHURILink": [],
                "Reference": []
            }

        reference_map[filename]["ReportNo"].append(report_no)
        reference_map[filename]["AHURILink"].append(ahuri_link)
        reference_map[filename]["Reference"].append(reference)

# Write merged output
with open(output_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["FileName", "ReportNo", "AHURILink", "Reference"])

    for filename, data in reference_map.items():
        merged_report_nos = ", ".join(data["ReportNo"])
        merged_links = ", ".join(data["AHURILink"])
        merged_refs = ", ".join(data["Reference"])
        writer.writerow([filename, merged_report_nos, merged_links, merged_refs])

output_file

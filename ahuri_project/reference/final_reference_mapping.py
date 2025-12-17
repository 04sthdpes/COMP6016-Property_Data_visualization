import pandas as pd

# Load input CSVs
reference_df = pd.read_csv("static/csv/main_14_25/reference_reportonly.csv")
referenced_by_df = pd.read_csv("static/csv/main_14_25/report_to_referenced_by.csv")

# Create a lookup dictionary for referenced_by based on file number (without .pdf)
referenced_by_map = dict(zip(referenced_by_df["FileName"].astype(str), referenced_by_df["ReferencedBy"]))

# Prepare output data
output_data = []

for _, row in reference_df.iterrows():
    filename = row["FileName"].strip()
    report_no_list = [r.strip() for r in str(row["ReportNo"]).split(",") if r.strip().isdigit()]
    
    numeric_key = filename.replace(".pdf", "")
    referenced_by = referenced_by_map.get(numeric_key, "")

    output_data.append({
        "FileName": filename,
        "ReportNo": ", ".join(report_no_list),
        "ReferencedBy": referenced_by
    })

# Convert to DataFrame and export to CSV
final_df = pd.DataFrame(output_data)
output_csv_path = "static/csv/main_14_25/final_reference_mapping.csv"
final_df.to_csv(output_csv_path, index=False)

output_csv_path

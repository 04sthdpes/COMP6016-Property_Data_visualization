import csv

# Input CSV files (both ranges)
input_csv_files = [
    'static/csv/2019_25/ahuri_authors_universities_19_25.csv',
    'static/csv/2014_18/ahuri_authors_universities_19_18.csv'
]

# Output CSV file path
output_csv = 'static/csv/ahuri_authors_with_lead_flag_combined.csv'

# Load all data into memory from both input files
rows = []
for input_csv in input_csv_files:
    with open(input_csv, mode='r', encoding='utf-8') as input_file:
        reader = csv.DictReader(input_file)
        for row in reader:
            rows.append(row)

# Determine the lead author per FileName (first occurrence)
lead_author_dict = {}
for row in rows:
    file_name = row.get('FileName', '').strip()
    author = row.get('Author', '').strip()
    if file_name and file_name not in lead_author_dict:
        lead_author_dict[file_name] = author

# Write combined output CSV with Lead Author flag (Yes/No)
with open(output_csv, mode='w', newline='', encoding='utf-8') as output_file:
    fieldnames = ['FileName', 'Title', 'Author', 'University', 'LeadAuthor']
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()

    for row in rows:
        file_name = row.get('FileName', '').strip()
        title = row.get('Title', '').strip()
        author = row.get('Author', '').strip()
        university = row.get('University', '').strip()

        # Mark as "Yes" if this is the lead author, else "No"
        lead_author_flag = 'Yes' if author == lead_author_dict.get(file_name, '') else 'No'

        writer.writerow({
            'FileName': file_name,
            'Title': title,
            'Author': author,
            'University': university,
            'LeadAuthor': lead_author_flag
        })

print(f" Successfully combined both CSVs and created output with Lead Author flag!\nSaved to: {output_csv}")
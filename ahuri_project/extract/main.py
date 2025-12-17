import csv
import os

# Input and output file paths
input_csv = os.path.join('static', 'csv', '2019_25', 'ahuri_authors_universities_19_25.csv')
output_csv = os.path.join('static', 'csv','2019_25', 'ahuri_extractdata_19_25.csv')

# Custom defaultdict replacement
grouped_data = {}

# Clean header keys
def clean_headers(row):
    return {key.replace(' ', '_'): value for key, value in row.items()}

# Read and process the input CSV
with open(input_csv, mode='r', encoding='utf-8') as infile:
    reader = csv.DictReader(infile)
    for row in reader:
        row = clean_headers(row)
        file_name = row['FileName']

        if file_name not in grouped_data:
            grouped_data[file_name] = {
                'Title': row['Title'],
                'DOI': row['DOI'],
                'PublicationDate': row['PublicationDate'],
                'Keywords': row['Keywords'],
                'Authors': set(),
                'Universities': set()
            }

        grouped_data[file_name]['Authors'].add(row['Author'])
        grouped_data[file_name]['Universities'].add(row['University'])

# Write to output CSV
with open(output_csv, mode='w', encoding='utf-8', newline='') as outfile:
    fieldnames = ['FileName', 'Title','DOI', 'PublicationDate', 'Authors', 'Universities', 'Keywords']
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    for file_name, info in grouped_data.items():
        writer.writerow({
            'FileName': file_name,
            'Title': info['Title'],            
            'DOI': info['DOI'],
            'Keywords': info['Keywords'],
            'PublicationDate': info['PublicationDate'],
            'Authors': ', '.join(info['Authors']),
            'Universities': ', '.join(info['Universities']),
        })

print(f"✅ Grouped CSV exported to: {output_csv}")

import csv

# Input and output CSV file paths
input_csv = 'static/csv/2014_18/ahuri_metadata_2014-2018.csv'
output_csv = 'static/csv/2014_18/ahuri_authors_universities_19_18.csv'

# Open input CSV for reading
with open(input_csv, mode='r', encoding='utf-8') as input_file:
    reader = csv.DictReader(input_file)

    # Open output CSV for writing
    with open(output_csv, mode='w', newline='', encoding='utf-8') as output_file:
        fieldnames = ['FileName', 'Title', 'PublicationDate', 'DOI', 'Author', 'University','Keywords']
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()

        # Process each row manually
        for row in reader:
            file_name = row.get('FileName', 'N/A')
            title = row.get('Title', '').strip()
            # Skip rows without valid Title
            if not title or title.upper() == 'N/A' or title == 'Not Found':
                continue            
            pub_date = row.get('PublicationDate', 'N/A')
            keywords = row.get('Keywords', 'N/A')
            doi = row.get('DOI', 'N/A')
            authors_field = row.get('Authors (with Universities)', '').strip()

            if authors_field and authors_field != "Not Found":
                # Split and clean parts
                parts = [part.strip() for part in authors_field.split(';') if part.strip()]

                if all(',' in part for part in parts):
                    # --- Format: "Author, University; Author, University;"
                    for pair in parts:
                        author, university = [p.strip() for p in pair.split(',', 1)]
                        writer.writerow({
                            'FileName': file_name,
                            'Title': title,
                            'PublicationDate': pub_date,
                            'DOI': doi,
                            'Author': author,
                            'University': university,
                            'Keywords': keywords
                        })
                else:
                    # --- Format: "Author; University; Author; University"
                    for i in range(0, len(parts) - 1, 2):
                        author = parts[i]
                        university = parts[i + 1]
                        writer.writerow({
                            'FileName': file_name,
                            'Title': title,
                            'PublicationDate': pub_date,
                            'DOI': doi,
                            'Author': author,
                            'University': university,
                            'Keywords': keywords
                        })

                    # Handle unmatched author (odd count)
                    if len(parts) % 2 == 1:
                        writer.writerow({
                            'FileName': file_name,
                            'Title': title,
                            'PublicationDate': pub_date,
                            'DOI': doi,
                            'Author': parts[-1],
                            'University': 'N/A',
                            'Keywords': keywords
                        })
            else:
                # Authors missing
                writer.writerow({
                    'FileName': file_name,
                    'Title': title,
                    'PublicationDate': pub_date,
                    'DOI': doi,
                    'Author': 'N/A',
                    'University': 'N/A',
                    'Keywords': keywords
                })

print(f"✅ Successfully created individual author-university rows!\nSaved to: {output_csv}")

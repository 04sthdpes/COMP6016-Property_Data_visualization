import os
import fitz  # PyMuPDF
import csv
import re
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
# ---------------------- Utility Function to Clean Text ----------------------
def clean_text(text):
    if not isinstance(text, str):
        return "Not Found"
    text = re.sub(r'\s+', ' ', text)
    return text.strip(' ,;:.!?')


# ---------------------- Filter Lines to Avoid Title Noise ----------------------
def parse_authors_block_filtered(block, report_title):
    """Extracts and filters author-university data while allowing lowercase initials."""
    lines = block.strip().split('\n')
    output = []
    title_lower = report_title.lower()

    for line in lines:
        cleaned = clean_text(line)
        if not cleaned:
            continue
        if cleaned.lower() in title_lower or cleaned.lower().startswith("title"):
            continue
        if len(cleaned.split()) < 2:
            continue

        # Ensure the first letter of the author's name is uppercase
        words = cleaned.split()
        if words[0][0].islower():
            words[0] = words[0].capitalize()  # Capitalize the first letter
            cleaned = " ".join(words)

        output.append(cleaned)

    return '; '.join(output)

# ---------------------- Extract Author-University Pairs ----------------------
def parse_authors_universities_single_column_filtered(author_block):
    """Extracts author-university pairs while handling various formatting styles."""
    output = ""
    line = ""
    i = 0
    length = len(author_block)
    last_line = ""

    def is_garbage_line(txt):
        """Checks if a line is irrelevant based on keywords."""
        txt_lower = txt.lower()
        if any(kw in txt_lower for kw in ['final report', 'ahuri', 'title', 'report no', 'doi', 'isbn', 'key words']):
            return True
        return False

    while i < length:
        char = author_block[i]
        if char != '\n':
            line += char
        else:
            clean_line = clean_text(line)

            if is_garbage_line(clean_line):
                line = ""
                i += 1
                continue

            if ',' in clean_line:
                output += clean_line + "; "
                last_line = ""
            elif len(last_line) > 0:
                author_name = clean_text(last_line)
                university_name = clean_line

                # Capitalize lowercase author initials
                words = author_name.split()
                if words[0][0].islower():
                    words[0] = words[0].capitalize()
                    author_name = " ".join(words)

                if len(author_name) > 0 and len(university_name) > 0:
                    output += author_name + ", " + university_name + "; "
                last_line = ""
            else:
                last_line = clean_line  

            line = ""  
        i += 1

    if len(line) > 0:
        clean_line = clean_text(line)
        if not is_garbage_line(clean_line):
            if ',' in clean_line:
                output += clean_line + "; "
            elif len(last_line) > 0:
                author_name = clean_text(last_line)
                university_name = clean_line

                words = author_name.split()
                if words[0][0].islower():
                    words[0] = words[0].capitalize()
                    author_name = " ".join(words)

                if len(author_name) > 0 and len(university_name) > 0:
                    output += author_name + ", " + university_name + "; "

    if len(output) > 2:
        output = output[:-2]  

    return output

def is_final_report(pdf_path):
    images = convert_from_path(pdf_path, first_page=1, last_page=1)
    image = images[0]

    # Convert to RGB and crop red banner area (left side where "Final Report" is vertically written)
    cropped = image.crop((0, 0, image.width // 4, image.height))

    # OCR the cropped portion
    ocr_text = pytesseract.image_to_string(cropped, config='--psm 6').lower()
    return 'final report' in ocr_text
# ---------------------- Metadata Extraction ----------------------
def extract_metadata_from_pdf(pdf_path):
    """Extracts metadata, including publication date, title, authors, and DOI."""
    print(f"🔍 Processing: {os.path.basename(pdf_path)}")
    doc = fitz.open(pdf_path)

    # Extract text from the first page
    page1_text = doc[0].get_text("text")

    # -------- Extract Publication Date --------
    pub_date = "Not Found"
    pub_year = None
    if pub_date == "Not Found":
        date_match = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d{2}\b", page1_text)
        if date_match:
            pub_date = clean_text(date_match.group(0))
    else:
        date_match = re.search(r"(?i)\bPublication Date\b\s*[:\n]*\s*([A-Za-z]+\s+\d{4})", page1_text)
        if date_match:
            pub_date = clean_text(date_match.group(1))
            year_match = re.search(r"\b(20[0-2]\d)\b", pub_date)
            if year_match:
                pub_year = int(year_match.group(1))

        if not pub_year:
            inline_date = re.search(r"(?i)\bPublication Date\b\s*[:\n]*(.*?)(?:DOI|\n|$)", page1_text, re.DOTALL)
            if inline_date:
                pub_date = clean_text(inline_date.group(1).split(',')[0])
                year_match = re.search(r"\b(20[0-2]\d)\b", pub_date)
                if year_match:
                    pub_year = int(year_match.group(1))

        if not pub_year:
            fallback_match = re.search(r"(©|Published by).*?(20[0-2]\d)", page1_text, re.IGNORECASE)
            if fallback_match:
                pub_year = int(fallback_match.group(2))
                pub_date = str(pub_year)

        if not pub_year:
            print("⚠️ Skipping - No valid publication year found")
            return None
    
    print(f"\U0001F50D Processing: {os.path.basename(pdf_path)}")
    final_report_flag = is_final_report(pdf_path)
    # print(f"\U0001F9BE Final Report Detected: {'Yes' if final_report_flag else 'No'}")
     # -------- Extract Data from Page 2 --------
    page2_text = doc[1].get_text("text")
    title, authors, doi, keywords = "Not Found", "Not Found", "Not Found", "Not Found"
    
    if final_report_flag:                
        # --- Extract Authors ---
        authors_match = re.search(r"(?i)\b(Authors|Authored by)\b\s*[:\n\-]+([\s\S]+?)(?:\n{2,}|\bTitle\b|ISBN|$)", page2_text, re.DOTALL)
        if authors_match:
            author_block = authors_match.group(2).strip()
            authors = parse_authors_block_filtered(author_block, title)
        
        # --- Extract Title ---
        title_match = re.search(r"(?i)\bTitle\b\s*[:\-]*([\s\S]+?)(?=\bISBN\b|\bDOI\b)", page2_text)
        if title_match:
            title = clean_text(title_match.group(1))

        # --- Extract DOI ---
        doi_match = re.search(r"(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", page2_text, re.IGNORECASE)
        if doi_match:
            doi = clean_text(doi_match.group(1))
            
        keyword_match = re.search(r"(?i)\bKey\s*words?\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bEditor\b|\bPublisher\b|\bFormat\b|\bDOI\b|\bURL\b|\Z)", page2_text)
        if keyword_match:
            extracted = clean_text(keyword_match.group(1))
            if extracted:
                keywords = extracted
            else:
                subject_match = re.search(r"(?i)\bSubject\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bPublisher\b|\Z)", page2_text)
                if subject_match:
                    keywords = clean_text(subject_match.group(1))
                else:
                    keywords = "Not Found"
        else:
            subject_match = re.search(r"(?i)\bSubject\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bPublisher\b|\Z)", page2_text)
            if subject_match:
                keywords = clean_text(subject_match.group(1))  
            else:
                keywords = "Not Found"
        if keyword_match:
            keywords = clean_text(keyword_match.group(1))
    else:
         # --- Extract Title ---
        title_match = re.search(r"(?i)\bTitle\b\s*[:\-]*([\s\S]+?)(?=\bAuthors\b|\bISBN\b|\bDOI\b)", page2_text, re.DOTALL)
        if title_match:
            title = clean_text(title_match.group(1))

        # --- Extract Authors ---
        authors_match = re.search(r"(?i)\b(Authors|Authored by)\b\s*[:\n\-]+([\s\S]+?)(?:\n{2,}|\bDOI\b|ISBN|$)", page2_text, re.DOTALL)
        if authors_match:
            author_block = authors_match.group(2).strip()
            authors = parse_authors_block_filtered(author_block, title)

        # --- Extract DOI ---
        doi_match = re.search(r"(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", page2_text, re.IGNORECASE)
        if doi_match:
            doi = clean_text(doi_match.group(1))
        
        keyword_match = re.search(r"(?i)\bKey\s*words?\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bEditor\b|\bPublisher\b|\bFormat\b|\bDOI\b|\bURL\b|\Z)", page2_text)
        if keyword_match:
            extracted = clean_text(keyword_match.group(1))
            if extracted:
                keywords = extracted
            else:
                subject_match = re.search(r"(?i)\bSubject\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bPublisher\b|\Z)", page2_text)
                if subject_match:
                    keywords = clean_text(subject_match.group(1))
                else:
                    keywords = "Not Found"
        else:
            subject_match = re.search(r"(?i)\bSubject\b\s*[:\-]?[ \t]*([\s\S]+?)(?=\n{2,}|\bSeries\b|\bPublisher\b|\Z)", page2_text)
            if subject_match:
                keywords = clean_text(subject_match.group(1))  
            else:
                keywords = "Not Found"
    return {
        "FileName": os.path.basename(pdf_path),
        "Title": title,
        "Authors (with Universities)": authors,
        "PublicationDate": pub_date,
        "DOI": doi,
        "Keywords": keywords
    }

# ---------------------- Process All PDFs ----------------------
def extract_all_metadata(pdf_folder, output_csv):
    """Extracts metadata from all PDFs and saves it in a structured CSV format."""
    files = os.listdir(pdf_folder)
    pdf_files = [os.path.join(pdf_folder, f) for f in files if f.lower().endswith('.pdf')]

    print(f"\n📂 Found {len(pdf_files)} PDF(s) to process\n")

    with open(output_csv, mode='w', encoding='utf-8', newline='') as csvfile:
        fieldnames = ["FileName", "Title", "Authors (with Universities)","Keywords", "PublicationDate", "DOI"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for pdf_path in pdf_files:
            metadata = extract_metadata_from_pdf(pdf_path)
            if metadata:
                writer.writerow(metadata)

    print(f"\n✅ Metadata saved to: {output_csv}")

# ---------------------- Run Script ----------------------
if __name__ == "__main__":
    pdf_directory = 'static/pdfs/2014_18'  
    csv_output = 'static/csv/2014_18/ahuri_metadata_2014-2018.csv'
    extract_all_metadata(pdf_directory, csv_output)

import os
import fitz  # PyMuPDF
import csv
import re

# ----------- CONFIGURATION --------
pdf_dir = "static/pdfs/2014_18"  # Path to folder with PDFs
output_dir = "static/csv/2014_18"
os.makedirs(output_dir, exist_ok=True)

csv_output = os.path.join(output_dir, "tables_captions_2014_18.csv")

# ----------- Regex Patterns -----------
table_pattern = re.compile(r"^(Table|Tab\.)\s*[A-Za-z0-9]+[:\.]\s+", re.IGNORECASE)
figure_pattern = re.compile(r"^(Figure|Fig\.)\s*[A-Za-z0-9]+[:\.]?", re.IGNORECASE)
source_pattern = re.compile(r"^source\s*[:\-–]\s*.+", re.IGNORECASE)
series_pattern = re.compile(r"(series\s*[:\-]?\s*)?ahuri\s+final\s+report(\s*[;:\-]?\s*no\.?\s*\d+)?", re.IGNORECASE)

# ----------- Storage Structures -----------
final_table_data = []
skipped_reports = []
seen_captions = set()
toc_pages = set()

def is_final_report(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        if doc.page_count < 2:
            return False

        page2_text = doc.load_page(1).get_text("text").lower()

        if series_pattern.search(page2_text) or "ahuri final report no" in page2_text:
            return True
    except Exception as e:
        print(f"⚠️ Error checking page 2 of {os.path.basename(pdf_path)}: {e}")

    return False
# ----------- Helper: Detect ToC Pages -----------
def is_toc_page(page):
    text = page.get_text("text").lower()
    toc_keywords = ["table of contents", "list of tables", "contents", "list of figures"]
    return any(keyword in text for keyword in toc_keywords)
# ----------- Helper: Find Source Across Pages -----------
def find_source(doc, start_page, start_block_index):
    page_num = start_page
    while page_num < len(doc):
        page = doc[page_num]
        blocks = page.get_text("blocks")
        start_index = start_block_index + 1 if page_num == start_page else 0

        for j in range(start_index, len(blocks)):
            next_text = blocks[j][4].strip()

            # Stop if another Table or Figure caption is found
            if table_pattern.match(next_text) or figure_pattern.match(next_text):
                return "Not Found"

            # Capture the Source
            if source_pattern.match(next_text):
                return next_text

        page_num += 1

    return "Not Found"

# ----------- MAIN PROCESSING LOOP -----------
print("\n Starting extraction from PDFs...\n")

for pdf_filename in os.listdir(pdf_dir):
    if not pdf_filename.lower().endswith(".pdf"):
        continue

    pdf_path = os.path.join(pdf_dir, pdf_filename)
    print(f" Processing: {pdf_filename}")

    if not is_final_report(pdf_path):
        print(f"Skipping non-final report: {pdf_filename}")
        skipped_reports.append({"FileName": pdf_filename, "Reason": "Not a Final Report"})
        continue

    print(f"✅ Final Report confirmed: {pdf_filename}")

    
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f" Failed to open {pdf_filename}: {e}")
        continue

    num_pages = len(doc)

    # Detect ToC pages
    for page_num in range(num_pages):
        if is_toc_page(doc[page_num]):
            toc_pages.add(page_num)

    # Extract captions and sources
    for page_num in range(num_pages):
        if page_num in toc_pages:
            continue

        page = doc[page_num]
        blocks = page.get_text("blocks")
        if not blocks:
            continue

        for i, block in enumerate(blocks):
            raw_text = block[4].strip()

            # Clean patterns like "Table A,3:" -> "Table A3:"
            text = re.sub(r'(Table|Tab\.)\s*([A-Za-z]+),\s*([0-9]+)', r'\1 \2\3', raw_text)
            # Match table caption
            match = table_pattern.match(text)
            if match:
                if text in seen_captions:
                    continue

                seen_captions.add(text)

                # Extract Table No. and Caption text
                table_no = match.group(0).strip()
                caption_text = text[len(table_no):].strip()

                # Skip empty captions
                if not caption_text or len(caption_text) < 3:
                    continue

                current_source = find_source(doc, page_num, i)

                final_table_data.append({
                    "FileName": pdf_filename,
                    "Page": page_num + 1,
                    "TableNo": table_no,
                    "Caption": caption_text,
                    "Source": current_source
                })

print("\n Extraction complete.\n")

# ----------- WRITE TO CSV -----------
print(" Saving data to CSV...\n")

with open(csv_output, mode="w", newline="", encoding="utf-8") as csvfile:
    fieldnames = ["FileName", "Page", "TableNo", "Caption", "Source"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    for row in final_table_data:
        writer.writerow(row)

print(f"📁 Output written to: {csv_output}")

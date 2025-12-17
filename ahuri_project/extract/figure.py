
import os
import fitz  # PyMuPDF
import csv
import re
from collections import defaultdict

# ----------- CONFIGURATION --------
pdf_dir = "static/pdfs/2019_25"
output_dir = "static/csv/2019_25"
os.makedirs(output_dir, exist_ok=True)

# ----------- REGEX PATTERNS -----------
figure_pattern = re.compile(r"^(Figure|Fig\.)\s*[A-Za-z0-9]+\s*:\s+", re.IGNORECASE)
table_pattern = re.compile(r"^\s*(Table|Tab\.)\s*[A-Za-z0-9]+[:\.]?", re.IGNORECASE)
source_pattern = re.compile(r"^\s*sources?\s*[:\-–]\s*.+", re.IGNORECASE)
series_pattern = re.compile(r"(series\s*[:\-]?\s*)?ahuri\s+final\s+report(\s*[;:\-]?\s*no\.?\s*\d+)?", re.IGNORECASE)
year_pattern = re.compile(r'\b(2019|202[0-5])\b')

# ----------- STORAGE -----------
data_by_year = defaultdict(list)
skipped_reports = []

# ----------- FINAL REPORT DETECTOR -----------
def is_final_report(doc):
    if doc.page_count < 2:
        return False
    page2_text = doc.load_page(1).get_text("text").lower()
    return bool(series_pattern.search(page2_text) or "ahuri final report no" in page2_text)

# ----------- YEAR EXTRACTOR -----------
def extract_year(doc):
    text = doc[0].get_text("text")
    match = year_pattern.search(text)
    return match.group(1) if match else "Unknown"

# ----------- TOC DETECTOR -----------
def is_toc_page(page):
    text = page.get_text("text").lower()
    return any(kw in text for kw in ["table of contents", "list of figures", "contents"])

# ----------- SOURCE DETECTOR -----------
def find_source_for_figure(doc, start_page, start_block_index):
    page_num = start_page
    while page_num < len(doc):
        page = doc.load_page(page_num)
        blocks = page.get_text("blocks")
        start_index = start_block_index + 1 if page_num == start_page else 0
        for j in range(start_index, len(blocks)):
            text = blocks[j][4].strip()
            if figure_pattern.match(text) or table_pattern.match(text):
                return "Not Found"
            if source_pattern.match(text):
                return text
        page_num += 1
    return "Not Found"

# ----------- MAIN EXTRACTION -----------
def extract_figure_caption(pdf_path):
    filename = os.path.basename(pdf_path)
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        skipped_reports.append({"FileName": filename, "Reason": str(e)})
        return

    if not is_final_report(doc):
        skipped_reports.append({"FileName": filename, "Reason": "Not a Final Report"})
        return

    year = extract_year(doc)
    seen_captions = set()
    toc_pages = {i for i in range(doc.page_count) if is_toc_page(doc.load_page(i))}

    for page_num in range(doc.page_count):
        if page_num in toc_pages:
            continue

        try:
            page = doc.load_page(page_num)
            blocks = page.get_text("blocks")
        except Exception:
            continue

        for i, block in enumerate(blocks):
            raw_text = block[4].strip()
            if figure_pattern.match(raw_text):
                if raw_text in seen_captions:
                    continue
                seen_captions.add(raw_text)
                source_text = find_source_for_figure(doc, page_num, i)
                data_by_year[year].append({
                    "FileName": filename,
                    "Page": page_num + 1,
                    "Caption": raw_text,
                    "Source": source_text
                })

# ----------- PROCESS ALL PDFs -----------
for file in os.listdir(pdf_dir):
    if file.lower().endswith(".pdf"):
        extract_figure_caption(os.path.join(pdf_dir, file))

# ----------- WRITE YEAR-WISE CSVs -----------
for year, entries in data_by_year.items():
    output_path = os.path.join(output_dir, f"figures_captions_{year}.csv")
    with open(output_path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["FileName", "Page", "Caption", "Source"])
        writer.writeheader()
        writer.writerows(entries)

# ----------- WRITE SKIPPED FILES -----------
skipped_path = os.path.join(output_dir, "skipped_non_final_reports.csv")
with open(skipped_path, "w", newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=["FileName", "Reason"])
    writer.writeheader()
    writer.writerows(skipped_reports)

output_dir

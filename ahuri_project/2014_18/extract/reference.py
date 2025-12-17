import fitz  # PyMuPDF
import re
import csv
import os

def normalize_text_for_links(text):
    text = text.replace("-\n", "")  # Remove hyphenated line breaks
    text = re.sub(r"\n+", " ", text)  # Replace newlines with space
    text = re.sub(r"\s+", " ", text)  # Normalize whitespace
    return text.strip()

def find_clean_ahuri_links(text):
    text = normalize_text_for_links(text)

    # Match AHURI links with/without protocol and with optional whitespace
    pattern = re.compile(
        r"(https?://)?(www\s*\.\s*ahuri\s*\.\s*edu\s*\.\s*au\s*/\s*research\s*/\s*final[-\s]*reports\s*/\s*(\d+))",
        re.IGNORECASE
    )

    matches = pattern.findall(text)
    clean_links = []

    for proto, full_url, report_no in matches:
        url_prefix = proto if proto else "https://"
        fixed_url = re.sub(r"\s*/\s*", "/", full_url)  # remove spacing around slashes
        fixed_url = re.sub(r"\s*\.\s*", ".", fixed_url)  # remove spacing around dots
        fixed_url = re.sub(r"\s+", "", fixed_url)  # final trim
        clean_links.append((url_prefix + fixed_url, report_no))

    return list(set(clean_links))

def extract_ahuri_reference(pdf_path):
    doc = fitz.open(pdf_path)
    file_name = os.path.basename(pdf_path)

    capture = False
    reference_text = ""

    for page_num in range(len(doc)):
        text = doc[page_num].get_text("text")
        if not capture and re.search(r"\bReferences\b", text, re.IGNORECASE):
            capture = True
        if capture:
            reference_text += text + "\n"

    reference_text = normalize_text_for_links(reference_text)

    # Split references naively at periods that end a citation
    blocks = re.split(r"(?<=\.)\s+(?=[A-Z])", reference_text)

    # ahuri_pattern = re.compile(r"AHURI\s*Final\s*Report\s*No\.?\s*(\d+)", re.IGNORECASE)
    ahuri_pattern = re.compile(r"(AHURI\s*Final\s*Report\s*No\.?)\s*(\d+)", re.IGNORECASE)


    results = []
    for block in blocks:
        block = block.strip()
        links = find_clean_ahuri_links(block)
        ahuri_match = ahuri_pattern.search(block)

        if links:
            for link, link_report_no in links:
                results.append((file_name, link_report_no, link, block))
        # if ahuri_match and links:
        #     report_no = ahuri_match.group(1)
        #     for link, link_report_no in links:
        #         if report_no == link_report_no:
        #             results.append((file_name, report_no, link, block))

    return results

def extract_references_from_folder(pdf_folder, output_csv):
    all_refs = []
    for file in os.listdir(pdf_folder):
        if file.lower().endswith(".pdf"):
            pdf_path = os.path.join(pdf_folder, file)
            print(f"📄 Processing: {file}")
            file_refs = extract_ahuri_reference(pdf_path)
            all_refs.extend(file_refs)

    all_refs = list(set(all_refs))  # Deduplicate

    with open(output_csv, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["FileName", "ReportNo", "AHURILink", "Reference"])
        for row in all_refs:
            writer.writerow(row)

    print(f"\n✅ Extracted {len(all_refs)} AHURI references to: {output_csv}")

# ---------------------- Run It ----------------------
if __name__ == "__main__":
    pdf_folder = "static/pdfs/2014_18/"
    output_csv = "static/csv/2014_18/reference2014_18.csv"
    extract_references_from_folder(pdf_folder, output_csv)

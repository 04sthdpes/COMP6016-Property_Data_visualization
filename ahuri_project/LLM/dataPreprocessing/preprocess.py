import csv
import re
import json
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# One-time setup (if not already done)
nltk.download("punkt")
nltk.download("stopwords")
nltk.download("wordnet")

stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

# File paths
metadata_file = "static/csv/main_14_25/extractdata_14_25.csv"
reference_file = "static/csv/main_14_25/rowreferences_14_25.csv"
output_text_file = "static/csv/main_14_25/merged_preprocessed.csv"
output_metadata_file = "static/csv/main_14_25/metadata.json"

def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[.,]", "", text)
    text = re.sub(r"[\n\t]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def process_text(text):
    tokens = word_tokenize(text)
    return " ".join([lemmatizer.lemmatize(t) for t in tokens if t not in stop_words])

documents = {}
metadata_dict = {}

# Load metadata CSV
with open(metadata_file, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        fname = row["FileName"].strip().lower()
        title = clean_text(row.get("Title", ""))
        authors = clean_text(row.get("Author", row.get("Authors", "")))
        keywords = clean_text(row.get("Keywords", ""))
        pub_date = row.get("PublicationDate", "").strip()
        university = clean_text(row.get("Universities", ""))
        doi = clean_text(row.get("DOI", ""))

        metadata_dict[fname] = {
            "title": row.get("Title", "").strip(),
            "authors": row.get("Author", row.get("Authors", "")).strip(),
            "university": row.get("Universities", "").strip(),
            "publication_date": pub_date,
            "doi": row.get("DOI", "").strip(),
            "keywords": row.get("Keywords", "").strip(),
            "reference": []  # Always initialize as empty list
        }

        combined = f"{title} {authors} {keywords} {pub_date} {university} {doi}"
        documents[fname] = combined

# Load references and attach to metadata
with open(reference_file, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        fname = row["FileName"].strip().lower()
        report_no = row.get("ReportNo", "").strip()
        ahuri_link = row.get("AHURILink", "").strip()
        reference_text = row.get("Reference", "").strip()

        # Append to document text
        ref_combined = clean_text(f"{report_no} {ahuri_link} {reference_text}")
        documents[fname] = documents.get(fname, "") + " " + ref_combined

        ref_entry = {
            "report_no": report_no,
            "ahuri_link": ahuri_link,
            "reference_text": reference_text
        }

        # Append to metadata
        if fname in metadata_dict:
            metadata_dict[fname]["reference"].append(ref_entry)

# Save preprocessed text
with open(output_text_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["filename", "combined_text"])
    for fname, text in documents.items():
        writer.writerow([fname, process_text(text)])

# Save structured JSON metadata
with open(output_metadata_file, "w", encoding="utf-8") as f:
    json.dump(metadata_dict, f, indent=2)

print(" Files saved: merged_preprocessed.csv, metadata.json")

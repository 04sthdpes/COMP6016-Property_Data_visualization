import os
import json
import pickle
import csv
import numpy as np
import logging
from sklearn.metrics.pairwise import cosine_similarity

#  Logging setup
logging.basicConfig(
    filename="vector_anomalies.log",
    filemode="w",
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# Load metadata
with open("static/csv/main_14_25/metadata.json", "r", encoding="utf-8") as f:
    metadata = json.load(f)

#Load TF-IDF vectors
with open("tfidf_embeddings/tfidf_matrix.pkl", "rb") as f:
    tfidf_matrix = pickle.load(f)
with open("tfidf_embeddings/filenames.pkl", "rb") as f:
    filenames = pickle.load(f)

filename_to_vector = {}
for idx, fname in enumerate(filenames):
    filename_to_vector[fname] = tfidf_matrix[idx].toarray().flatten()

# Helper
def safe_str(s):
    return s.lower().strip() if isinstance(s, str) else ""

#  Inverted index for fields
fields_to_index = {
    "title": {},
    "authors": {},
    "keywords": {},
    "university": {},
    "report_no": {}
}

for fname, meta in metadata.items():
    for field in fields_to_index:
        value = meta.get(field, "")
        if isinstance(value, list):
            for v in value:
                v = safe_str(v)
                if v:
                    fields_to_index[field].setdefault(v, set()).add(fname)
        else:
            v = safe_str(value)
            if v:
                fields_to_index[field].setdefault(v, set()).add(fname)

# Build links with match reason
link_with_similarity = []

for source_fname, source_meta in metadata.items():
    matched_files = {}
    added_links = set()

    def add_matches(field, term, reason):
        for fname in fields_to_index.get(field, {}).get(term, set()):
            if fname != source_fname:
                matched_files.setdefault(fname, set()).add(reason)

    # Direct fields
    for field in ["title", "authors", "university", "report_no"]:
        term = safe_str(source_meta.get(field, ""))
        if term:
            add_matches(field, term, field)

    # Keywords
    for kw in source_meta.get("keywords", []):
        add_matches("keywords", safe_str(kw), "keywords")

    # References
    for ref in source_meta.get("reference", []):
        ref_no = safe_str(ref.get("report_no", ""))
        if ref_no:
            add_matches("report_no", ref_no, "reference_no")

        ref_text = safe_str(ref.get("reference_text", ""))
        for field, index in fields_to_index.items():
            for term in index:
                if term in ref_text:
                    add_matches(field, term, f"ref_text:{field}")

    for target_fname, reasons in matched_files.items():
        vec_source = filename_to_vector.get(source_fname)
        vec_target = filename_to_vector.get(target_fname)

        if vec_source is None or vec_target is None:
            logging.warning(f"Missing vector: source={source_fname} or target={target_fname}")
            continue
        if np.any(np.isnan(vec_source)) or np.any(np.isnan(vec_target)):
            logging.warning(f"NaN detected: source={source_fname}, target={target_fname}")
            continue
        if np.any(np.isinf(vec_source)) or np.any(np.isinf(vec_target)):
            logging.warning(f"Inf detected: source={source_fname}, target={target_fname}")
            continue

        norm_source = np.linalg.norm(vec_source)
        norm_target = np.linalg.norm(vec_target)

        if norm_source == 0 or norm_target == 0:
            logging.warning(f"Zero norm detected: source={source_fname}, target={target_fname}")
            continue

        vec_source = vec_source / norm_source
        vec_target = vec_target / norm_target
        sim_score = cosine_similarity(vec_source.reshape(1, -1), vec_target.reshape(1, -1))[0][0]

        target_meta = metadata[target_fname]

        link_with_similarity.append({
            "source_filename": source_fname,
            "target_filename": target_fname,
            "similarity_score": round(float(sim_score), 4),
            "match_reason": ", ".join(sorted(reasons)),

            "source_title": source_meta.get("title", ""),
            "source_author": source_meta.get("authors", ""),
            "source_university": source_meta.get("university", ""),
            "source_date": source_meta.get("publication_date", ""),
            "source_keywords": ", ".join(source_meta.get("keywords", [])) if isinstance(source_meta.get("keywords", []), list) else "",
            "source_references": json.dumps(source_meta.get("reference", [])) if isinstance(source_meta.get("reference", []), list) else "[]",

            "target_title": target_meta.get("title", ""),
            "target_author": target_meta.get("authors", ""),
            "target_university": target_meta.get("university", ""),
            "target_date": target_meta.get("publication_date", ""),
            "target_keywords": ", ".join(target_meta.get("keywords", [])) if isinstance(target_meta.get("keywords", []), list) else "",
            "target_references": json.dumps(target_meta.get("reference", [])) if isinstance(target_meta.get("reference", []), list) else "[]"
        })

#  Save to CSV
output_file = "static/linked_many_to_many_with_similarity.csv"
fields = [
    "source_filename", "target_filename", "similarity_score", "match_reason",
    "source_title", "source_author", "source_university", "source_date", "source_keywords", "source_references",
    "target_title", "target_author", "target_university", "target_date", "target_keywords", "target_references"
]

with open(output_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(link_with_similarity)

print(f" Completed! {len(link_with_similarity)} entries saved to {output_file}")

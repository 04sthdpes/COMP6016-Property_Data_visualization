import json
import os
import re
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer

# === Step 1: Load Metadata ===
metadata_path = "static/csv/main_14_25/metadata.json"

if not os.path.exists(metadata_path):
    raise FileNotFoundError(f"File not found: {metadata_path}")

with open(metadata_path, "r", encoding="utf-8") as f:
    metadata = json.load(f)

# === Step 2: Prepare Corpus ===
filenames = []
corpus = []

for fname, meta in metadata.items():
    parts = []

    # Collect relevant metadata fields
    parts.append(meta.get("title", ""))
    parts.append(meta.get("authors", ""))
    parts.append(meta.get("university", ""))
    parts.append(meta.get("keywords", ""))
    parts.append(meta.get("publication_date", ""))

    # Add reference info if available
    if isinstance(meta.get("reference"), list):
        for ref in meta["reference"]:
            parts.append(ref.get("report_no", ""))
            parts.append(ref.get("ahuri_link", ""))

    # Join and clean
    combined_text = " ".join(parts)
    combined_text = re.sub(r"\s+", " ", combined_text).strip().lower()

    # Save for embedding
    filenames.append(fname)
    corpus.append(combined_text)

# === Step 3: TF-IDF Embedding ===
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(corpus)

# === Step 4: Save Embeddings and Vectorizer ===
output_dir = "tfidf_embeddings"
os.makedirs(output_dir, exist_ok=True)

# Save sparse matrix
with open(os.path.join(output_dir, "tfidf_matrix.pkl"), "wb") as f:
    pickle.dump(tfidf_matrix, f)

# Save filenames mapping
with open(os.path.join(output_dir, "filenames.pkl"), "wb") as f:
    pickle.dump(filenames, f)

# Save vectorizer itself
with open(os.path.join(output_dir, "tfidf_vectorizer.pkl"), "wb") as f:
    pickle.dump(vectorizer, f)

print(f"TF-IDF embedding complete. Saved in '{output_dir}' folder.")

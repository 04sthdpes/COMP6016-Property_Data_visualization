import pandas as pd
import numpy as np
import json
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import warnings

# Suppress numerical warnings for cleaner output
warnings.filterwarnings("ignore", category=RuntimeWarning)
# Paths
REFERENCE_PATH = "static/csv/main_14_25/final_reference_mapping.csv"
METADATA_PATH = "static/csv/main_14_25/metadata.json"
OUTPUT_PATH = "static/csv/main_14_25/weighted_reference_similarity.csv"

# Load reference CSV
ref_df = pd.read_csv(REFERENCE_PATH)
ref_df = ref_df.rename(columns={"FileName": "filename"})

# Load metadata JSON
with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)

# Step 1: Build list of all unique report numbers
all_reports = set()
for _, row in ref_df.iterrows():
    for col in ["ReportNo"]:
        if pd.notna(row[col]):
            refs = [r.strip() for r in str(row["ReportNo"]).split(",") if r.strip()]
            all_reports.update(refs)
sorted_reports = sorted(all_reports)
report_index = {report: idx for idx, report in enumerate(sorted_reports)}

# Step 2: Create binary matrix for references
binary_matrix = []
doc_names = []
for _, row in ref_df.iterrows():
    vector = [0] * len(sorted_reports)
    # refs = []
    for col in ["ReportNo"]:
        if pd.notna(row[col]):
            refs = [r.strip() for r in str(row["ReportNo"]).split(",") if r.strip()]
    for ref in refs:
        if ref in report_index:
            vector[report_index[ref]] = 1
    binary_matrix.append(vector)
    doc_names.append(row["filename"])
ref_matrix = np.array(binary_matrix)

# Step 3: Align reference matrix with metadata
documents = list(metadata.keys())
titles = [metadata[doc].get("title", "") for doc in documents]
keywords = [metadata[doc].get("keywords", "") for doc in documents]
doc_to_index = {name: i for i, name in enumerate(doc_names)}
aligned_ref_vectors = []
for doc in documents:
    if doc in doc_to_index:
        aligned_ref_vectors.append(ref_matrix[doc_to_index[doc]])
    else:
        aligned_ref_vectors.append([0] * len(sorted_reports))
aligned_ref_matrix = np.array(aligned_ref_vectors)
ref_similarity = cosine_similarity(aligned_ref_matrix)

# Step 4: Title similarity
title_vectorizer = TfidfVectorizer()
title_matrix = title_vectorizer.fit_transform(titles)
title_similarity = cosine_similarity(title_matrix)

# Step 5: Keyword similarity (treat comma-separated phrases as distinct)
keyword_vectorizer = TfidfVectorizer(tokenizer=lambda x: x.split(", "), preprocessor=lambda x: x, token_pattern=None)
keyword_matrix = keyword_vectorizer.fit_transform(keywords)
keyword_similarity = cosine_similarity(keyword_matrix)

# Step 6: Weighted combination
combined_similarity = (
    0.8 * ref_similarity +
    0.1 * title_similarity +
    0.1 * keyword_similarity
)

# Step 7: Build results table
results = []
for i in range(len(documents)):
    for j in range(i + 1, len(documents)):
        score = round(combined_similarity[i][j], 3)
        if score > 0:
            results.append({
                "SourceFile": documents[i],
                "TargetFile": documents[j],
                "SimilarityScore": score
            })

# Step 8: Sort and save
similarity_df = pd.DataFrame(results)
similarity_df = similarity_df.sort_values(by="SimilarityScore", ascending=False)
similarity_df.to_csv(OUTPUT_PATH, index=False)

print(f"Saved weighted similarity results to: {OUTPUT_PATH}")

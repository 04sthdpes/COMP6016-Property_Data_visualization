# COMP6016-25S1-G14-RSMPropertyData
# NLP BASED SEMANTIC SEARCH SYSTEM FOR AHURI RESEARCH REPORT (2014 - 2025) USING EXTRACTED STRUCTURE DATA

A Django-based semantic search and metadata linking platform for AHURI (Australian Housing and Urban Research Institute) research reports (2014–2025). This system extracts structured metadata from PDF files, generates vector embeddings using TF-IDF, visualizes bidirectional document links based on similarity and reference.

---
## Project Overview

This system automates the end-to-end pipeline from PDF retrieval to data visualization:

- Automated AHURI report downloads (2014–2025)
- Metadata, text, figure, table, and reference extraction
- Author and university identification
- Bidirectional PDF Linking based on Title, Authors, University ,Report Numbers & References , Similarity Score (Cosine)
- Legend Box explaining link match reasons (e.g., `ref_text:title`)
- Reference mapping and citation networks
- TF-IDF-based similarity analysis
- Vector anomaly logging (NaN, Inf, Zero Vectors)
- Django web interface for exploration and search

---

## Prerequisites

- Python 3.x  
- Django 4.x or higher  
- Git  
- Internet connection (for downloading PDFs)

---

## Quick Start

### 1. Setup Environment

```bash
git clone <repository-url>
cd ahuri_project

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

```

### 2. Download AHURI Reports (2019–2025)

```bash
python3 download/download.py
```
### 3. Download AHURI Reports (2014–2018)

```bash
python3 2014_18/download/download.py
```
---

## Data Extraction Pipeline

### Phase 1: Extract 2014–2018 Reports

```bash
python3 2014_18/extract/extract_pdf.py
python3 2014_18/extract/author_uni_separate.py
python3 2014_18/extract/main.py
python3 2014_18/extract/table.py
python3 2014_18/extract/figure.py
python3 2014_18/extract/merge_figure.py
python3 2014_18/extract/reference.py
```

### Phase 2: Extract 2019–2025 Reports

```bash
python3 extract/extract_pdf.py
python3 extract/author_uni_separate.py
python3 extract/main.py
python3 extract/table.py
python3 extract/figure.py
python3 extract/merge_figure_2019_25.py
python3 extract/reference.py
```

### Phase 3: Merge Data

```bash
python3 merge/extract_data_14_25.py
python3 merge/figure_14_25.py
python3 merge/table_14_25.py
python3 merge/reference_14_25.py
python3 merge/merge_reference_row_14_25.py
```

---
### Author lead flag

```bash
python3 author/author_lead.py
```
---

## Data Processing & Similarity Analysis

```bash
python3 LLM/dataPreprocessing/preprocess.py
python3 LLM/dataPreprocessing/embed_tfidf.py
python3 LLM/dataPreprocessing/link_pdf.py
```

### Reference Mapping

```bash
python3 reference/reference_separate.py
python3 reference/report_referenceby.py
python3 reference/final_reference_mapping.py
python3 reference/reference_report_usage.py
```

### Similarity Calculation

```bash
python3 LLM/similarity_weight.py
python3 LLM/evaluation.py
```

---

## Launch Django Web App

```bash
python manage.py runserver
```

Visit: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

##  Project Structure


```
ahuri_project/
├── 2014_18/                 # 2014–2018 extraction
├── author/                  # Author role analysis
├── download/                # PDF downloaders
├── extract/                 # 2019–2025 extraction
├── merge/                   # Merge scripts
├── reference/               # Reference mapping
├── LLM/                     # TF-IDF & similarity
├── semantic_search/         # Search extensions
├── static/, templates/      # Web assets
├── tfidf_embeddings/        # Vector files
├── db.sqlite3               # Database
├── requirements.txt         # Dependencies
```


---
##  Output Files
- `metadata.json` - Extract detail with title, author, university, date of published, DOI and AHURI reference list
- `merged_preprocessed.csv` – Final dataset
- `final_reference_mapping.csv` – Reference relationships
- `ahuri_authors_with_lead_flag_combined.csv` – Author Leadership analysis
- `weighted_reference_similarity.csv` - Similarity with the report based on weight of refernce 0.8 , title 0.1 and keyword 0.1
- `tfidf_matrix.pkl` – Similarity matrix
- `filenames.pkl`, `tfidf_vectorizer.pkl` – TF-IDF model files

---

##  Features

### Data Extraction

- PDF parsing for multiple AHURI layouts
- Metadata, figures, and tables extraction
- Bidirectional reference mapping

### Analysis

- TF-IDF embeddings and cosine similarity
- Weighted scoring (Reference: 80%, Title/Keyword: 20%)
- Author leadership across reports

### Web Application

- Django MVC backend
- Tailwind CSS responsive frontend
- Semantic search & citation exploration
- Report filtering

---

##  Troubleshooting

- **PDF errors**: Confirm internet & URL formats
- **Memory**: Run with sufficient RAM (TF-IDF may consume more)
- **Encoding**: Ensure UTF-8 for all file handling

---

## Future Plans

- Real-time report syncing
- Topic modeling and advanced NLP
- Use BERT/embedding-based semantic search
- REST API integration
- Visualization dashboards

---

##  Contributing

```bash
git checkout -b feature/your-feature
git commit -am "Add feature"
git push origin feature/your-feature
```
Then open a **Pull Request**.

---

## Authors

COMP6016 - Group 14  

Dipesh Shrestha (21108697)

Curtin University (Semester 1, 2025)

---
##  License

This project is under the [MIT License](LICENSE).

---

## Support

- Raise an issue in Bitbucket
- Review this README
- Refer to the Troubleshooting section above

---

> For any issues, contact the group supervisor or file a ticket on Jira.

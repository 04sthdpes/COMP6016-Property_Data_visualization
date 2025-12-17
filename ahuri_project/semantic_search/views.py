import pandas as pd
import os
import json
import pickle
import re
import csv
from django.views.generic import TemplateView
from django.core.paginator import Paginator
from sklearn.metrics.pairwise import cosine_similarity
from gpt4all import GPT4All
import numpy as np
import spacy
from django.template.loader import render_to_string
from django.conf import settings
from django.http import JsonResponse

# Load spaCy English model once
nlp = spacy.load("en_core_web_sm")
# Load TF-IDF and metadata
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMBED_PATH = os.path.join(BASE_DIR, "tfidf_embeddings")

with open(os.path.join(EMBED_PATH, "tfidf_matrix.pkl"), "rb") as f:
    tfidf_matrix = pickle.load(f)

with open(os.path.join(EMBED_PATH, "tfidf_vectorizer.pkl"), "rb") as f:
    vectorizer = pickle.load(f)

with open(os.path.join(EMBED_PATH, "filenames.pkl"), "rb") as f:
    filenames = pickle.load(f)

 # Load CSV into a list of dicts
df = pd.read_csv("static/csv/link/linked_many_to_many_with_similarity.csv")
metadata = df.to_dict(orient="records")
# Load local LLM
llm = GPT4All("mistral-7b-instruct-v0.1.Q4_0.gguf")
class SemanticLLMView(TemplateView):
    template_name = "index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "")
        results = []

        if query:
            query_lower = query.lower()
            query_tokens = self.clean_tokens(query_lower)
            year = self.extract_year(query)
            year_range = self.extract_year_range(query)
            matched_rows = []

            
            for row in metadata:
                source_title = str(row.get("source_title", "")).strip().lower()
                source_author = str(row.get("source_author", "")).strip().lower()
                source_university = str(row.get("source_university", "")).strip().lower()
                source_date = str(row.get("source_date", "")).strip()
                entry_year = source_date[-4:] if len(source_date) >= 4 else ""
                # Match year-only or year-range
                year_match = year and entry_year == year
                range_match = year_range and entry_year.isdigit() and year_range[0] <= int(entry_year) <= year_range[1]
                # print(" ENTRY_YEAR:", entry_year, "| QUERY:", query, "| YEAR-MATCH:", year_match)

               # Check partial token matches
                title_match = any(token in source_title for token in query_tokens)
                  #  University match stricter: token matches full words only
                # university_match = any(token == word for token in query_tokens for word in source_university.split())

                # #  Author match stricter: full phrase (joined query_tokens)
                author_phrase = " ".join(query_tokens).strip()
                author_match = author_phrase in source_author
                # author_match = any(token in source_author for token in query_tokens)
                university_match = any(token in source_university for token in query_tokens)
                
                # Scenario 1: Exact year + university match ➜ High confidence match
                if year_match and university_match:
                    matched_rows.append(row)
                    print("Match: year_match AND university_match")
                    continue
                # Scenario 2: Exact year + title or author match ➜ Slightly weaker than university match
                if year_match and author_match:
                    matched_rows.append(row)
                    print("Match: year_match AND  author")
                    continue
                
                if year_match and title_match:
                    matched_rows.append(row)
                    print("Match: year_match AND title")
                    continue
                # Scenario 3: Year range + university match ➜ Example: "2021 to 2023 from Melbourne"
                if range_match and university_match:
                    matched_rows.append(row)
                    print("Match: range_match AND university")
                    continue
                if range_match and title_match:
                    matched_rows.append(row)
                    print("Match: range_match AND title")
                    continue
                if range_match and author_match:
                    matched_rows.append(row)
                    print("Match: range_match AND author")
                    continue
                # Scenario 4: Year range + title or author ➜ Example: "2020 to 2024 by Smith"
                # if range_match and (title_match or author_match):
                #     matched_rows.append(row)
                #     print("Match: range_match AND (title or author)")
                #     continue
                # Scenario 5: No year specified, but free-text match in university, title, or author ➜ General semantic search
                if not year and not year_range and (title_match or author_match or university_match):
                    matched_rows.append(row)
                    print("Match: fallback token match")
                    continue
                # Scenario 6 (fixed): Fallback only if no university, title, or author match is present
                if year_match and not (title_match or author_match or university_match):
                    matched_rows.append(row)
                    print("Match: year_only fallback (no other match found)")
                    continue
                # Scenario 7 (fixed): Fallback only if no university, title, or author match is present
                if range_match and not (title_match or author_match or university_match):
                    matched_rows.append(row)
                    print("Match: range_only fallback (no other match found)")
                    continue
                               
            if not matched_rows:
                context["results"] = []
                context["summary"] = "No matching reports found."
                context["query"] = query
                return context

            #  Group by unique source_filename (avoid duplication)
            grouped = {}
            for row in matched_rows:
                key = row["source_filename"]
                if key not in grouped:
                    grouped[key] = {
                        "title": row["source_title"],
                        "author": row["source_author"],
                        "university": row["source_university"],
                        "date": row["source_date"],
                        "links": []
                    }
                grouped[key]["links"].append({
                    "title": row["target_title"],
                    "author": row["target_author"],
                    "university": row["target_university"],
                    "date": row["target_date"],
                    "similarity": round(row["similarity_score"], 3)
                })

            results = list(grouped.values())

            #  Generate LLM summary
            prompt = self.build_prompt(query, results)
            try:
                summary = llm.generate(prompt, max_tokens=300).strip()
            except Exception as e:
                summary = f"LLM failed: {e}"

            context["results"] = results
            context["summary"] = summary

        else:
            context["results"] = []
            context["summary"] = "Please enter a query."

        context["query"] = query
        return context
    def extract_year(self, query):
        match = re.search(r"\b(20[0-2][0-9])\b", query)
        return match.group(1) if match else None
    def extract_year_range(self, query):
        match = re.search(r"(20[0-2][0-9])\D+(20[0-2][0-9])", query)
        if match:
            y1, y2 = int(match.group(1)), int(match.group(2))
            return min(y1, y2), max(y1, y2)
        return None
    def clean_tokens(self, query):
        doc = nlp(query)
        return [token.text for token in doc if not token.is_stop and token.is_alpha]

    def build_prompt(self, query, results):
        prompt = f"User query: \"{query}\"\n\nRelevant AHURI reports:\n"
        for i, item in enumerate(results[:3], 1):
            prompt += (
                f"{i}. Title: {item['title']}\n"
                f"   Author(s): {item['author']}\n"
                f"   University: {item['university']}\n"
                # f"   Date: {item['date']}\n"
                # f"   ➤ Linked reports:\n"
            )
            for link in item["links"][:2]:  # limit to top 3 links
                prompt += (
                    f"      - {link['title']} ({link['date']}) | Score: {link['similarity']}\n"
                )
            prompt += "\n"
        prompt += "\nSummarize the matched reports and their relevance."
        return prompt

  
class LinkedPDFsBidirectionalView(TemplateView):
    template_name = "linked_reports_bidirectional.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip().lower()
        page_number = self.request.GET.get("page", 1)

        csv_path = os.path.join("static", "csv", "link", "linked_many_to_many_with_similarity.csv")
        forward_links = {}
        backward_links = {}
        all_metadata = {}

        if os.path.exists(csv_path):
            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    source = row["source_filename"]
                    target = row["target_filename"]

                    # Store metadata for both sides
                    all_metadata[source] = {
                        "title": row["source_title"],
                        "author": row["source_author"],
                        "university": row["source_university"],
                        "date": row["source_date"],
                        "keywords": row.get("source_keywords", ""),
                        "references": json.loads(row.get("source_references", "[]"))
                    }
                    all_metadata[target] = {
                        "title": row["target_title"],
                        "author": row["target_author"],
                        "university": row["target_university"],
                        "date": row["target_date"],
                        "keywords": row.get("source_keywords", ""),
                        "references": json.loads(row.get("source_references", "[]"))
                    }

                    # Build forward links
                    forward_links.setdefault(source, []).append({
                        "target_filename": target,
                        "target_title": row["target_title"],
                        "target_author": row["target_author"],
                        "target_university": row["target_university"],
                        "target_date": row["target_date"],
                        "target_keywords": row.get("target_keywords", ""),
                        "target_references": json.loads(row.get("target_references", "[]")),
                        "similarity_score": row["similarity_score"],
                        "match_reason": row.get("match_reason", "")
                    })

                    # Build backward links
                    backward_links.setdefault(target, []).append({
                        "source_filename": source,
                        "source_title": row["source_title"],
                        "source_author": row["source_author"],
                        "source_university": row["source_university"],
                        "source_date": row["source_date"],
                        "source_keywords": row.get("source_keywords", ""),
                        "source_references": json.loads(row.get("source_references", "[]")),
                        "similarity_score": row["similarity_score"],
                        "match_reason": row.get("match_reason", "")
                    })

        # Combine both links
        grouped = []
        for filename, meta in all_metadata.items():
            title = meta["title"]
            if query and query not in title.lower():
                continue

            grouped.append({
                "source_filename": filename,
                "source_title": meta["title"],
                "source_author": meta["author"],
                "source_university": meta["university"],
                "source_date": meta["date"],
                "linked_to": forward_links.get(filename, []),
                "linked_from": backward_links.get(filename, []),
                "source_keywords": meta["keywords"],
                "source_references": meta["references"],
                "linked_to": forward_links.get(filename, []),
                "linked_from": backward_links.get(filename, [])
            })

        paginator = Paginator(grouped, 5)
        page_obj = paginator.get_page(page_number)

        context["query"] = query
        context["page_obj"] = page_obj
        context["results"] = page_obj.object_list
        return context


class SimilarityView(TemplateView):
    template_name = "similarity_table.html"

    template_name = "similarity_table.html"

    def get_similarity_data(self):
        csv_path = os.path.join(settings.BASE_DIR, "static/csv/main_14_25/weighted_reference_similarity.csv")
        meta_path = os.path.join(settings.BASE_DIR, "static/csv/main_14_25/metadata.json")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            similarity_rows = list(reader)

        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        enriched_rows = []
        for row in similarity_rows:
            try:
                score = float(row["SimilarityScore"])
            except ValueError:
                continue

            if score <= 0.1:
                continue
            src = row["SourceFile"]
            tgt = row["TargetFile"]
            src_title = metadata.get(src, {}).get("title", "")
            src_kw = metadata.get(src, {}).get("keywords", "")
            tgt_title = metadata.get(tgt, {}).get("title", "")
            tgt_kw = metadata.get(tgt, {}).get("keywords", "")
            src_pdf_path = f"/static/pdfs/2014_25/{src}"
            tgt_pdf_path = f"/static/pdfs/2014_25/{tgt}"

            enriched_rows.append({
                "source_file": src,
                "source_title": src_title,
                "source_keywords": src_kw,
                "source_pdf": src_pdf_path,
                "target_file": tgt,
                "target_title": tgt_title,
                "target_keywords": tgt_kw,
                "target_pdf": tgt_pdf_path,
                "similarity": row["SimilarityScore"]
            })

        return enriched_rows

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip().lower()
        data = self.get_similarity_data()

        if query:
            data = [row for row in data if
                    query in row["source_file"].lower() or
                    query in row["source_title"].lower() or
                    query in row["source_keywords"].lower()]

        paginator = Paginator(data, 10)
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)

        context["page_obj"] = page_obj
        context["query"] = query
        return context

    def get(self, request, *args, **kwargs):
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            context = self.get_context_data()
            html = render_to_string("partials/similarity_table_rows.html", context)
            return JsonResponse({"html": html})
        return super().get(request, *args, **kwargs)


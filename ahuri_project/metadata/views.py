from django.views.generic import TemplateView
import csv
import os
from collections import defaultdict
from django.http import FileResponse, Http404
from django.views import View
from django.conf import settings
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.template.loader import render_to_string

class AllDataView(TemplateView):
    template_name = "all_data.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Path to the CSV file
        csv_file_path = os.path.join(settings.BASE_DIR, 'static', 'csv','main_14_25', 'extractdata_14_25.csv')

        # Check if file exists
        if not os.path.exists(csv_file_path):
            raise Http404("CSV file not found.")

        data = []
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Normalize and clean each row
                cleaned_row = {
                    "FileName": row.get("FileName", "").strip(),
                    "Title": row.get("Title", "").strip(),
                    "Keywords": row.get("Keywords", "").strip(),
                    "DOI": row.get("DOI", "").strip(),
                    "PublicationDate": row.get("PublicationDate", "").strip(),
                    "Authors": row.get("Authors", "").strip(),
                    "Universities": row.get("Universities", "").strip(),
                }
                data.append(cleaned_row)

        context["data"] = data
        return context
    
class TableListView(TemplateView):
    template_name = "table.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Path to the CSV file
        csv_file_path = os.path.join("static/csv/main_14_25", "table_caption_14_25.csv")
        metadata_csv_path = os.path.join("static/csv/main_14_25", "extractdata_14_25.csv")
        
         # Read metadata CSV into a dictionary
        metadata = {}
        with open(metadata_csv_path, mode='r', encoding='utf-8') as meta_file:
            reader = csv.DictReader(meta_file)
            for row in reader:
                fname = row["FileName"].strip()
                metadata[fname] = {
                    "Title": row.get("Title", "Unknown Title"),
                    "PublicationDate": row.get("PublicationDate", "Unknown PublicationDate")
                }
        data = []
        seen_captions = set()  # Store unique captions
        # Read CSV File
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
        
            for row in reader:
                caption = row["Caption"].strip()
                  # **Skip duplicate captions**
                if caption and caption in seen_captions:
                    continue  # Skip this row (duplicate caption)
                seen_captions.add(caption)  # Mark caption as seen
                
                # Get title from metadata or set to 'Unknown Title'
                file_name = row["FileName"].strip()
                meta = metadata.get(file_name, {"Title": "Unknown Title", "PublicationDate": "Unknown PublicationDate"})
       
                corrected_row = {
                    "FileName": row["FileName"],                  
                    "Caption": caption,
                    "TableNo": row["TableNo"],
                    "Source": row["Source"],
                    "Title": meta["Title"],
                    "PublicationDate": meta["PublicationDate"]
                }
                data.append(corrected_row)
        context["data"] = data
        return context
  
class FigureListView(TemplateView):
    template_name = "figure.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Path to the CSV file
        csv_file_path = os.path.join("static/csv/main_14_25", "figure_caption_14_25.csv")
        metadata_csv_path = os.path.join("static/csv/main_14_25", "extractdata_14_25.csv")
         # Read metadata CSV into a dictionary
        metadata = {}
        with open(metadata_csv_path, mode='r', encoding='utf-8') as meta_file:
            reader = csv.DictReader(meta_file)
            for row in reader:
                fname = row["FileName"].strip()
                metadata[fname] = {
                    "Title": row.get("Title", "Unknown Title"),
                    "PublicationDate": row.get("PublicationDate", "Unknown PublicationDate")
                }
       
        data = []
        seen_captions = set()  # Store unique captions
        # Read CSV File
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                caption = row["Caption"].strip()
                  # **Skip duplicate captions**
                if caption and caption in seen_captions:
                    continue  # Skip this row (duplicate caption)
                seen_captions.add(caption)  # Mark caption as seen
                
                # Get title from metadata or set to 'Unknown Title'
                file_name = row["FileName"].strip()
                meta = metadata.get(file_name, {"Title": "Unknown Title", "PublicationDate": "Unknown PublicationDate"})
                corrected_row = {
                    "FileName": row["FileName"],
                    "Caption": caption,
                    "Source": row["Source"],
                    "Title": meta["Title"],
                    "PublicationDate": meta["PublicationDate"]
                }
                data.append(corrected_row)
        context["data"] = data
        return context
 
class CitationListView(TemplateView):
    template_name = "reference.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Path to the CSV file
        csv_file_path = os.path.join("static/csv/main_14_25", "references_14_25.csv")
        metadata_csv_path = os.path.join("static/csv/main_14_25", "extractdata_14_25.csv")
         # Read metadata CSV into a dictionary
        metadata = {}
        with open(metadata_csv_path, mode='r', encoding='utf-8') as meta_file:
            reader = csv.DictReader(meta_file)
            for row in reader:
                fname = row["FileName"].strip()
                metadata[fname] = {
                    "Title": row.get("Title", "Unknown Title"),
                    "PublicationDate": row.get("PublicationDate", "Unknown PublicationDate")
                }
        data = []
              # Read CSV File
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                
                # Get title from metadata or set to 'Unknown Title'
                file_name = row["FileName"].strip()
                meta = metadata.get(file_name, {"Title": "Unknown Title", "PublicationDate": "Unknown PublicationDate"})    
                corrected_row = {
                    "FileName": row["FileName"],
                    # "Page": row["Page"],                    
                    "Title": meta["Title"],
                    "PublicationDate": meta["PublicationDate"],
                    "ReportNo": row["ReportNo"],
                    "AHURILink": row["AHURILink"],
                    "Reference": row["Reference"],
                }
                data.append(corrected_row)
        context["data"] = data
        return context
    
 
class ViewPDFView(View):
    def get(self, request, filename):
        pdf_path = os.path.join(settings.BASE_DIR, "static/pdfs/2014_25", filename)  # Adjust path if needed
        
        if os.path.exists(pdf_path):
            return FileResponse(open(pdf_path, "rb"), content_type="application/pdf")

        raise Http404("File not found")
    
class AuthorReportsView(TemplateView):
    template_name = "author_reports.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_author_data())
        return context

    def get_author_data(self):
        # Load CSV data
        csv_path = os.path.join(settings.BASE_DIR, 'static/csv/ahuri_authors_with_lead_flag_combined.csv')
        data = []
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)

        # Search filter
        query = self.request.GET.get('q', '').strip().lower()
        if query !=  '':
            data = [row for row in data if query in row.get('Author', '').lower()]

        # Pagination
        paginator = Paginator(data, 10)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return {'page_obj': page_obj, 'query': query}

    def get(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            context = self.get_author_data()
            html = render_to_string('partials/author_table.html', context)
            return JsonResponse({'html': html})

        return super().get(request, *args, **kwargs)


class ReferenceReportView(TemplateView):
    template_name = "reference_reports.html"
    def get_csv_data(self):
        file_path = os.path.join(settings.BASE_DIR, "static/csv/main_14_25/final_reference_mapping.csv")
        data = []
        with open(file_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                referenced_raw = row["ReferencedBy"].strip()
                referenced_list = [f.strip() for f in referenced_raw.split(",")] if referenced_raw else []
                data.append({
                    "FileName": row["FileName"].strip(),
                    "ReportNo": row["ReportNo"].strip(),
                    "ReferencedBy": referenced_list
                })
        return data

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip().lower()
        data = self.get_csv_data()

        if query:
            data = [row for row in data if query in row["FileName"].lower()]

        paginator = Paginator(data, 10)
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)

        context["page_obj"] = page_obj
        context["query"] = query
        return context

    def get(self, request, *args, **kwargs):
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            context = self.get_context_data()
            html = render_to_string("partials/reference_table.html", context)
            return JsonResponse({"html": html})
        return super().get(request, *args, **kwargs)
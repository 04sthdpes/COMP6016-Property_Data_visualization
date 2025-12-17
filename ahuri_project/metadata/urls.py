# metadata/urls.py
from django.urls import path
from .views import AllDataView, TableListView, FigureListView, ViewPDFView,CitationListView, AuthorReportsView, ReferenceReportView

urlpatterns = [     # URL for viewing PDFs
    path("all_data/", AllDataView.as_view(), name="all_data"),
    path('table_caption/', TableListView.as_view(), name='table_caption'),
    path('figure_caption/', FigureListView.as_view(), name='figure_caption'),
    path('citation_list/', CitationListView.as_view(), name='citation_list'),
    path('author_lead/', AuthorReportsView.as_view(), name='author_lead'),
    path('reference_map/', ReferenceReportView.as_view(), name='reference_map'),
    path('pdf/<str:filename>/', ViewPDFView.as_view(), name='view_pdf')
]

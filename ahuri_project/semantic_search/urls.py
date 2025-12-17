from django.urls import path
from .views import LinkedPDFsBidirectionalView,SemanticLLMView, SimilarityView

urlpatterns = [
    path('', SemanticLLMView.as_view(), name='home'), 
    path("linked-reports-bi/",LinkedPDFsBidirectionalView.as_view(), name="linked-reports-bi"),
    path("similarity-view/",SimilarityView.as_view(), name="similarity-view"),
    # path('linked_report', LinkedPDFsView.as_view(), name='linked_report'), 
]

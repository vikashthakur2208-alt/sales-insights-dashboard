from django.urls import path

from .views import (
    AnalysisConvertedView,
    AnalysisMonthlyView,
    AnalysisRegionView,
    AnalysisSummaryView,
    SalesListView,
    SalesUploadView,
)

urlpatterns = [
    path("upload/", SalesUploadView.as_view(), name="sales-upload"),
    path("sales/", SalesListView.as_view(), name="sales-list"),
    path("analysis/summary/", AnalysisSummaryView.as_view(), name="analysis-summary"),
    path("analysis/monthly/", AnalysisMonthlyView.as_view(), name="analysis-monthly"),
    path("analysis/regions/", AnalysisRegionView.as_view(), name="analysis-regions"),
    path("analysis/converted/", AnalysisConvertedView.as_view(), name="analysis-converted"),
]

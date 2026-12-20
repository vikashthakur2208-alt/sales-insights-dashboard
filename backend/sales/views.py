import requests
from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Sale
from .serializers import SaleSerializer
from .services import CSVValidationError, clean_sales_csv, monthly_trend, region_summary

ALLOWED_EXTENSIONS = {".csv"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


class SalesUploadView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"error": "File required hai."}, status=400)

        # Security: extension aur size check
        name = upload.name.lower()
        if not any(name.endswith(ext) for ext in ALLOWED_EXTENSIONS):
            return Response({"error": "Sirf .csv file allowed hai."}, status=400)
        if upload.size > MAX_UPLOAD_BYTES:
            return Response({"error": "File 5 MB se badi hai."}, status=400)

        try:
            df = clean_sales_csv(upload)
        except CSVValidationError as exc:
            return Response({"error": str(exc)}, status=400)

        records = [
            Sale(
                date=row.date.date(),
                region=row.region,
                product=row.product,
                quantity=int(row.quantity),
                amount=row.amount,
                currency=row.currency,
                uploaded_by=request.user,
            )
            for row in df.itertuples()
        ]
        with transaction.atomic():
            Sale.objects.bulk_create(records, batch_size=500)

        return Response(
            {"message": f"{len(records)} rows save ho gayi.", "rows": len(records)},
            status=status.HTTP_201_CREATED,
        )


class SalesListView(ListAPIView):
    serializer_class = SaleSerializer

    def get_queryset(self):
        return Sale.objects.filter(uploaded_by=self.request.user)


class AnalysisSummaryView(APIView):
    def get(self, request):
        qs = Sale.objects.filter(uploaded_by=request.user)
        total = sum(float(s.amount) for s in qs)  # small data ke liye ok
        return Response({
            "total_sales": round(total, 2),
            "total_orders": qs.count(),
            "currency_note": "Amounts original currency me hain.",
        })


class AnalysisMonthlyView(APIView):
    def get(self, request):
        qs = Sale.objects.filter(uploaded_by=request.user)
        return Response(monthly_trend(qs))


class AnalysisRegionView(APIView):
    def get(self, request):
        qs = Sale.objects.filter(uploaded_by=request.user)
        return Response(region_summary(qs))


class AnalysisConvertedView(APIView):
    """Total sales ko target currency me convert karke return karta hai (Node service se)."""

    def get(self, request):
        target = request.query_params.get("to", "INR").upper()
        qs = Sale.objects.filter(uploaded_by=request.user)
        total_usd = sum(float(s.amount) for s in qs if s.currency == "USD")

        try:
            resp = requests.get(
                f"{settings.CURRENCY_SERVICE_URL}/convert",
                params={"amount": total_usd, "from": "USD", "to": target},
                timeout=5,
            )
            resp.raise_for_status()
        except requests.RequestException:
            return Response({"error": "Currency service unavailable."}, status=503)

        return Response(resp.json())

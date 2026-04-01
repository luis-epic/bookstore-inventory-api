from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Book
from .serializers import BookSerializer
from .services import ExchangeRateError, calculate_selling_price


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        category = request.query_params.get("category")
        queryset = self.get_queryset()
        if category:
            queryset = queryset.filter(category__icontains=category)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        threshold = request.query_params.get("threshold", "10")
        try:
            threshold_value = int(threshold)
        except ValueError:
            return Response({"detail": "threshold must be an integer."}, status=status.HTTP_400_BAD_REQUEST)
        if threshold_value < 0:
            return Response({"detail": "threshold must be >= 0."}, status=status.HTTP_400_BAD_REQUEST)

        queryset = self.get_queryset().filter(stock_quantity__lte=threshold_value)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="calculate-price")
    def calculate_price(self, request, pk=None):
        book = self.get_object()
        try:
            result = calculate_selling_price(book)
            return Response(result, status=status.HTTP_200_OK)
        except ExchangeRateError:
            return Response(
                {"detail": "Exchange rate service unavailable and no fallback configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok"}, status=status.HTTP_200_OK)

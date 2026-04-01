import re

from rest_framework import serializers

from .models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "isbn",
            "cost_usd",
            "selling_price_local",
            "stock_quantity",
            "category",
            "supplier_country",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "selling_price_local", "created_at", "updated_at")

    def validate_isbn(self, value):
        normalized = re.sub(r"[^0-9Xx]", "", value)
        if len(normalized) not in (10, 13):
            raise serializers.ValidationError("ISBN must contain 10 or 13 characters.")
        if len(normalized) == 10 and not re.fullmatch(r"[0-9]{9}[0-9Xx]", normalized):
            raise serializers.ValidationError("Invalid ISBN-10 format.")
        if len(normalized) == 13 and not normalized.isdigit():
            raise serializers.ValidationError("Invalid ISBN-13 format.")
        return value

    def validate_cost_usd(self, value):
        if value <= 0:
            raise serializers.ValidationError("cost_usd must be greater than 0.")
        return value

    def validate_stock_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("stock_quantity cannot be negative.")
        return value

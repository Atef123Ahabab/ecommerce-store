from rest_framework import serializers
from products.models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id", "seller", "organization", "name", "description",
            "price", "stock", "category", "brand", "tags", "images",
            "status", "created_at",
        ]
        read_only_fields = ["id", "seller", "organization", "status", "created_at"]


class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "name", "description", "price", "stock",
            "category", "brand", "tags", "images",
        ]

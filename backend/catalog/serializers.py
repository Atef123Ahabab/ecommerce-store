from rest_framework import serializers
from .models import (
    Category, Brand, Product, ProductVariant,
    ProductImage, ProductSpecification,
)


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "display_order", "children"]

    def get_children(self, obj):
        return CategorySerializer(obj.children.all(), many=True).data


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "slug", "logo"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "display_order", "alt_text", "variant"]


class ProductSpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpecification
        fields = ["id", "name", "value", "display_order", "variant"]


class ProductVariantSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    specifications = ProductSpecificationSerializer(many=True, read_only=True)
    effective_price = serializers.SerializerMethodField()

    class Meta:
        model = ProductVariant
        fields = [
            "id", "sku", "watt", "size", "color", "pole", "capacity",
            "voltage", "price", "stock", "images", "specifications",
            "effective_price",
        ]

    def get_effective_price(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            profile = getattr(request.user, "profile", None)
            role = getattr(profile, "role", None)
            if role in ("ADMIN", "DEALER", "DISTRIBUTOR", "SALES_REP") and obj.dealer_price:
                return obj.dealer_price
        return obj.price


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    subcategory = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    specifications = ProductSpecificationSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "sku", "model_number", "name", "slug", "description",
            "features", "warranty", "datasheet_url", "catalogue_pdf",
            "status", "is_featured", "is_new_arrival",
            "category", "subcategory", "brand",
            "variants", "images", "specifications",
            "created_at",
        ]


class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "category", "subcategory", "brand", "sku", "model_number",
            "name", "description", "features", "warranty",
            "datasheet_url", "catalogue_pdf",
        ]


class WishlistSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        from .models import Wishlist
        model = Wishlist
        fields = ["id", "product", "product_name", "created_at"]
        read_only_fields = ["id", "created_at"]


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        from .models import Review
        model = Review
        fields = ["id", "rating", "title", "body", "username", "created_at"]
        read_only_fields = ["id", "username", "created_at"]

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
    price = serializers.DecimalField(max_digits=12, decimal_places=2, write_only=True)
    stock = serializers.IntegerField(write_only=True, default=0, min_value=0)
    dealer_price = serializers.DecimalField(max_digits=12, decimal_places=2, write_only=True, required=False, allow_null=True)

    class Meta:
        model = Product
        fields = [
            "category", "subcategory", "brand", "sku", "model_number",
            "name", "description", "features", "warranty",
            "datasheet_url", "catalogue_pdf",
            "price", "stock", "dealer_price",
        ]

    def validate_images(self, files):
        from PIL import Image
        from io import BytesIO
        if len(files) > 5:
            raise serializers.ValidationError("Maximum 5 images per product.")
        for f in files:
            if f.size > 5 * 1024 * 1024:
                raise serializers.ValidationError("Image exceeds 5 MB.")
            try:
                Image.open(BytesIO(f.read())).verify()
                f.seek(0)
            except Exception:
                raise serializers.ValidationError("Invalid image file.")
        return files


class WishlistSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)
    product_image = serializers.SerializerMethodField()

    class Meta:
        from .models import Wishlist
        model = Wishlist
        fields = ["id", "product", "product_name", "product_slug", "product_image", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_product_image(self, obj):
        first = obj.product.images.first()
        return first.image if first else None


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        from .models import Review
        model = Review
        fields = ["id", "rating", "title", "body", "username", "created_at"]
        read_only_fields = ["id", "username", "created_at"]

from rest_framework import generics, permissions, status, serializers
from rest_framework.parsers import MultiPartParser, FormParser
import cloudinary
import cloudinary.uploader
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.db import IntegrityError
from django.core.paginator import Paginator

from .models import Product, Category
from .serializers import ProductSerializer, ProductCreateSerializer, CategorySerializer, WishlistSerializer, ReviewSerializer


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        return bool(profile and profile.role == "ADMIN")


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.filter(parent__isnull=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Product.objects.filter(status="APPROVED").select_related(
            "category", "subcategory", "brand"
        ).prefetch_related(
            "variants", "images", "specifications"
        ).order_by("-created_at")

        q = self.request.query_params
        if q.get("q"):
            term = q["q"]
            qs = qs.filter(
                Q(name__icontains=term)
                | Q(description__icontains=term)
                | Q(sku__icontains=term)
                | Q(model_number__icontains=term)
                | Q(brand__name__icontains=term)
            )
        if q.get("category"):
            qs = qs.filter(Q(category__slug=q["category"]) | Q(subcategory__slug=q["category"]))
        if q.get("brand"):
            qs = qs.filter(brand__slug=q["brand"])
        if q.get("minPrice"):
            qs = qs.filter(variants__price__gte=float(q["minPrice"]))
        if q.get("maxPrice"):
            qs = qs.filter(variants__price__lte=float(q["maxPrice"]))
        if q.get("featured") == "true":
            qs = qs.filter(is_featured=True)
        if q.get("new") == "true":
            qs = qs.filter(is_new_arrival=True)
        for attr in ("watt", "voltage", "pole", "color", "size", "capacity"):
            if q.get(attr):
                qs = qs.filter(**{f"variants__{attr}__iexact": q[attr]})

        sort = q.get("sort", "newest")
        if sort == "price_asc":
            qs = qs.order_by("variants__price")
        elif sort == "price_desc":
            qs = qs.order_by("-variants__price")
        elif sort == "oldest":
            qs = qs.order_by("created_at")
        # Any filter/sort that joins the variants relation needs DISTINCT.
        has_variant_join = any(
            q.get(a) for a in ("watt", "voltage", "pole", "color", "size", "capacity", "minPrice", "maxPrice")
        ) or sort in ("price_asc", "price_desc")
        if has_variant_join:
            qs = qs.distinct()
        return qs

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        try:
            page = max(int(request.query_params.get("page", 1)), 1)
            limit = min(max(int(request.query_params.get("limit", 12)), 1), 50)
        except (TypeError, ValueError):
            return Response({"detail": "Invalid page or limit."},
                            status=status.HTTP_400_BAD_REQUEST)
        paginator = Paginator(qs, limit)
        page_obj = paginator.get_page(page)
        serializer = self.get_serializer(page_obj.object_list, many=True, context={"request": request})
        return Response({
            "results": serializer.data,
            "page": page,
            "limit": limit,
            "total": paginator.count,
            "pages": paginator.num_pages,
        })


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.filter(status="APPROVED")
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class ProductCreateView(generics.CreateAPIView):
    serializer_class = ProductCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        from .models import ProductVariant, ProductImage
        from PIL import Image
        from io import BytesIO

        price = serializer.validated_data.pop("price")
        stock = serializer.validated_data.pop("stock", 0)
        dealer_price = serializer.validated_data.pop("dealer_price", None)

        files = self.request.FILES.getlist("images")
        if len(files) > 5:
            raise serializers.ValidationError({"images": "Maximum 5 images."})
        for f in files:
            if f.size > 5 * 1024 * 1024:
                raise serializers.ValidationError({"images": "Image exceeds 5 MB."})
            try:
                Image.open(BytesIO(f.read())).verify()
                f.seek(0)
            except Exception:
                raise serializers.ValidationError({"images": "Invalid image file."})

        product = serializer.save(status="PENDING")

        variant = ProductVariant.objects.create(
            product=product, price=price, dealer_price=dealer_price, stock=stock,
        )

        uploaded = []
        for idx, f in enumerate(files):
            try:
                result = cloudinary.uploader.upload(f, folder="ecommerce-store/products")
            except Exception as e:
                product.delete()
                raise serializers.ValidationError({"images": f"Image upload failed: {e}"})
            uploaded.append((idx, result["secure_url"]))

        for idx, url in uploaded:
            ProductImage.objects.create(
                product=product, image=url,
                display_order=idx, alt_text=product.name,
            )


class ModerateProductView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status")
        if new_status not in ("APPROVED", "REJECTED", "DRAFT"):
            return Response({"detail": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        product.status = new_status
        product.save()
        return Response(ProductSerializer(product, context={"request": request}).data)


class PendingProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        return Product.objects.filter(status="PENDING").order_by("-created_at")


class UploadDatasheetView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        f = request.FILES.get("file")
        if not f:
            return Response({"detail": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        kind = request.data.get("kind", "datasheet")  # datasheet | catalogue
        if kind not in ("datasheet", "catalogue"):
            return Response({"detail": "Invalid kind"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            result = cloudinary.uploader.upload(
                f,
                folder=f"ecommerce-store/{kind}",
                resource_type="raw",
            )
            url = result["secure_url"]
        except Exception as e:
            return Response({"detail": f"Upload failed: {e}"}, status=status.HTTP_400_BAD_REQUEST)

        if kind == "datasheet":
            product.datasheet_url = url
        else:
            product.catalogue_pdf = url
        product.save()
        return Response({"kind": kind, "url": url})


class WishlistView(generics.ListCreateAPIView):
    serializer_class = WishlistSerializer

    def create(self, request, *args, **kwargs):
        from django.db import IntegrityError
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response(
                {"error": "This product is already in your wishlist."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        from .models import Wishlist
        return Wishlist.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response({"detail": "Product already in wishlist."},
                            status=status.HTTP_400_BAD_REQUEST)


class WishlistDeleteView(generics.DestroyAPIView):
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        from .models import Wishlist
        return Wishlist.objects.filter(user=self.request.user)


class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer

    def create(self, request, *args, **kwargs):
        from django.db import IntegrityError
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response(
                {"error": "You have already reviewed this product."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        from .models import Review
        return Review.objects.filter(product_id=self.kwargs["product_id"])

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response({"detail": "You have already reviewed this product."},
                            status=status.HTTP_400_BAD_REQUEST)

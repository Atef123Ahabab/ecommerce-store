import cloudinary.uploader
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.core.paginator import Paginator

from products.models import Product
from products.serializers import ProductSerializer, ProductCreateSerializer
from organizations.models import Membership


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        return bool(profile and profile.role == "ADMIN")


class ProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Product.objects.filter(status="APPROVED").order_by("-created_at")
        q = self.request.query_params
        if q.get("q"):
            term = q["q"]
            qs = qs.filter(
                Q(name__icontains=term)
                | Q(description__icontains=term)
                | Q(brand__icontains=term)
                | Q(category__icontains=term)
            )
        if q.get("category"):
            qs = qs.filter(category__iexact=q["category"])
        if q.get("brand"):
            qs = qs.filter(brand__iexact=q["brand"])
        if q.get("tag"):
            qs = qs.filter(tags__contains=[q["tag"]])
        if q.get("minPrice"):
            qs = qs.filter(price__gte=q["minPrice"])
        if q.get("maxPrice"):
            qs = qs.filter(price__lte=q["maxPrice"])
        sort = q.get("sort", "newest")
        if sort == "oldest":
            qs = qs.order_by("created_at")
        elif sort == "price_asc":
            qs = qs.order_by("price")
        elif sort == "price_desc":
            qs = qs.order_by("-price")
        return qs

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        page = int(request.query_params.get("page", 1))
        limit = min(int(request.query_params.get("limit", 12)), 50)
        paginator = Paginator(qs, limit)
        page_obj = paginator.get_page(page)
        serializer = self.get_serializer(page_obj.object_list, many=True)
        return Response({
            "results": serializer.data,
            "page": page,
            "limit": limit,
            "total": paginator.count,
            "pages": paginator.num_pages,
        })


class ProductCreateView(generics.CreateAPIView):
    serializer_class = ProductCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        membership = Membership.objects.filter(user=user).first()
        org = membership.organization if membership else None
        if org is None:
            from organizations.models import Organization
            org, _ = Organization.objects.get_or_create(name=f"{user.username}'s organization")
            Membership.objects.get_or_create(user=user, organization=org,
                                              defaults={"role": "OWNER"})

        urls = []
        for f in self.request.FILES.getlist("images"):
            ctype = (getattr(f, "content_type", "") or "").lower()
            if not ctype.startswith("image/"):
                raise Exception("Only image uploads are allowed")
            result = cloudinary.uploader.upload(f, folder="ecommerce-store/products")
            urls.append(result["secure_url"])

        if not urls:
            urls = self.request.data.get("images") or []

        serializer.save(seller=user, organization=org, images=urls, status="PENDING")


class ModerateProductView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status")
        if new_status not in ("APPROVED", "REJECTED"):
            return Response({"detail": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        product.status = new_status
        product.save()
        return Response(ProductSerializer(product).data)


class PendingProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        return Product.objects.filter(status="PENDING").order_by("-created_at")

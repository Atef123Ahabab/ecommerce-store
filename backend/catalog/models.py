from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    parent = models.ForeignKey(
        "self", null=True, blank=True, related_name="children", on_delete=models.CASCADE
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    logo = models.URLField(blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT)
    subcategory = models.ForeignKey(
        Category, null=True, blank=True, related_name="subproducts", on_delete=models.PROTECT
    )
    brand = models.ForeignKey(Brand, null=True, blank=True, related_name="products", on_delete=models.SET_NULL)
    sku = models.CharField(max_length=64, unique=True)
    model_number = models.CharField(max_length=64, blank=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    features = models.JSONField(default=list, blank=True)  # bullet list
    warranty = models.CharField(max_length=120, blank=True)
    datasheet_url = models.URLField(blank=True)  # PDF datasheet
    catalogue_pdf = models.URLField(blank=True)  # catalogue PDF
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")
    is_featured = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "category"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:200]
        if not self.sku:
            self.sku = f"LM-{self.pk or 'NEW'}-{slugify(self.name)[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def price(self):
        v = self.variants.order_by("price").first()
        return v.price if v else 0

    @property
    def dealer_price(self):
        v = self.variants.order_by("price").first()
        return v.dealer_price if v else None

    def __str__(self):
        return f"{self.name} ({self.sku})"


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, related_name="variants", on_delete=models.CASCADE)
    watt = models.CharField(max_length=32, blank=True)
    size = models.CharField(max_length=64, blank=True)
    color = models.CharField(max_length=64, blank=True)
    pole = models.CharField(max_length=32, blank=True)       # MCB pole
    capacity = models.CharField(max_length=64, blank=True)   # capacitor / box
    voltage = models.CharField(max_length=32, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    dealer_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=64, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.sku:
            base = self.product.sku
            suffix = "-".join(filter(None, [self.watt, self.color, self.pole, self.size, self.capacity]))
            self.sku = f"{base}-{slugify(suffix)}".strip("-") or base
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} — {self.sku}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="images", on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, null=True, blank=True, related_name="images", on_delete=models.CASCADE)
    image = models.URLField()  # Cloudinary secure_url
    display_order = models.PositiveIntegerField(default=0)
    alt_text = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["display_order"]


class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, related_name="specifications", on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, null=True, blank=True, related_name="specifications", on_delete=models.CASCADE)
    name = models.CharField(max_length=120)   # e.g. "Voltage"
    value = models.CharField(max_length=255)  # e.g. "220V"
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]
        unique_together = [("product", "variant", "name")]



class Wishlist(models.Model):
    user = models.ForeignKey("auth.User", related_name="wishlist", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="wishlisted_by", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("user", "product")]
        ordering = ["-created_at"]


class Review(models.Model):
    product = models.ForeignKey(Product, related_name="reviews", on_delete=models.CASCADE)
    user = models.ForeignKey("auth.User", related_name="reviews", on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(default=5)
    title = models.CharField(max_length=200, blank=True)
    body = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("product", "user")]

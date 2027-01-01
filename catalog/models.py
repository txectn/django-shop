from django.conf import settings
from django.db import models
from django.utils.text import slugify
from core.models import BaseModel

from django.core.exceptions import ValidationError

# Category
class Category(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    description = models.TextField(blank=True)

    thumbnail = models.ImageField(
        upload_to="categories/",
        null=True,
        blank=True,
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )

    def __str__(self):
        return self.name

# Brand
class Brand(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    thumbnail = models.ImageField(
        upload_to="brands/",
        null=True,
        blank=True,
    )

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Product Model
class ProductModel(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Collection
class Collection(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    thumbnail = models.ImageField(
        upload_to="collections/",
        null=True,
        blank=True,
    )

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Tag
class Tag(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Option Name
class OptionName(BaseModel):
    name = models.CharField(
        max_length=100,
        unique=True,
    )

    def __str__(self):
        return self.name

# Option Value
# class OptionValue(BaseModel):
#     value = models.CharField(
#         max_length=100,
#         unique=True,
#     )

#     def __str__(self):
#         return self.value

# Option
class Option(BaseModel):
    name = models.ForeignKey(
        OptionName, 
        on_delete=models.CASCADE,
        related_name="options",
    )

    value = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["name", "value"],
                name="unique_option_name_value",
            )
        ]

    def __str__(self):
        return f"{self.name}: {self.value}"

# Product
class Product(BaseModel):
    name = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
    )

    subtitle = models.CharField(
        max_length=255,
        blank=True,
    )

    description = models.TextField()

    thumbnail = models.ImageField(
        upload_to="products/thumbnails/",
        null=True,
        blank=True,
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    compare_at_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    currency = models.ForeignKey(
        "catalog.Currency",
        on_delete=models.PROTECT,
        related_name="products",
    )

    shipping = models.ForeignKey(
        "shipping.Shipping",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )

    categories = models.ManyToManyField(
        Category,
        blank=True,
        related_name="products",
    )

    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )

    product_model = models.ForeignKey(
        ProductModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )

    collections = models.ManyToManyField(
        Collection,
        blank=True,
        related_name="products",
    )

    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="products",
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or "product"
            slug = base_slug
            counter = 2

            while Product.objects.filter(slug=slug).exclude(
                pk=self.pk
            ).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# Product Media
class Media(BaseModel):

    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="media",
    )

    file = models.FileField(
        upload_to="products/media/",
    )

    media_type = models.CharField(
        max_length=10,
        choices=MediaType.choices,
    )

    alt_text = models.CharField(
        max_length=255,
        blank=True,
    )

    position = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["position", "id"]

        constraints = [
            models.UniqueConstraint(
                fields=["product", "position"],
                name="unique_product_media_position",
            )
        ]

    def save(self, *args, **kwargs):
        if self.position is None:
            last_position = (
                Media.objects
                .filter(product=self.product)
                .aggregate(max_position=models.Max("position"))
                ["max_position"]
            )

            self.position = (last_position or 0) + 1

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} - Media {self.pk}"

# Product Variant
class Variant(BaseModel):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
    )

    thumbnail = models.ImageField(
        upload_to="products/variants/",
        null=True,
        blank=True,
    )

    sku = models.CharField(
        max_length=100,
        unique=True,
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    compare_at_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    # options = models.ManyToManyField(
    #     Option,
    #     related_name="variants",
    # )

    options = models.ManyToManyField(
        Option,
        through="VariantOption",
        related_name="variants",
    )

    currency = models.ForeignKey(
        "catalog.Currency",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="variants",
    )

    position = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "id"]

        constraints = [
            models.UniqueConstraint(
                fields=["product", "position"],
                name="unique_product_variant_position",
            )
        ]

    def save(self, *args, **kwargs):
        if self.position is None:
            last_position = (
                Variant.objects
                .filter(product=self.product)
                .aggregate(max_position=models.Max("position"))
                ["max_position"]
            )

            self.position = (last_position or 0) + 1

        super().save(*args, **kwargs)

    @property
    def effective_currency(self):
        return self.currency or self.product.currency

    def __str__(self):
        return f"{self.product.name} - {self.sku}"

# Variant Option
class VariantOption(BaseModel):
    variant = models.ForeignKey(
        Variant,
        on_delete=models.CASCADE,
        related_name="variant_options",
    )
    option = models.ForeignKey(
        Option,
        on_delete=models.CASCADE,
        related_name="variant_option_links",
    )
    # Denormalized so the DB can enforce uniqueness.
    # Auto-populated in save(); never edit by hand.
    option_name = models.ForeignKey(
        OptionName,
        on_delete=models.CASCADE,
        related_name="variant_option_links",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["variant", "option_name"],
                name="unique_variant_option_name",
            )
        ]

    def clean(self):
        super().clean()
        if self.variant_id and self.option_id:
            self.option_name_id = self.option.name_id
            qs = VariantOption.objects.filter(
                variant_id=self.variant_id,
                option_name_id=self.option_name_id,
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError(
                    f"This variant already has an option for "
                    f"'{self.option.name}'."
                )

    def save(self, *args, **kwargs):
        if self.option_id:
            self.option_name_id = self.option.name_id
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.variant.sku} - {self.option}"

# Product Reviews
class Review(BaseModel):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="product_reviews",
    )

    rating = models.PositiveSmallIntegerField()

    comment = models.TextField(blank=True)

    likes = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    rating__gte=1,
                    rating__lte=5,
                ),
                name="review_rating_between_1_and_5",
            ),
            models.UniqueConstraint(
                fields=["product", "user"],
                name="unique_user_product_review",
            ),
        ]

    def __str__(self):
        return f"{self.user} - {self.product.name} ({self.rating})"

# Currency
class Currency(BaseModel):
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=10)

    class Meta:
        verbose_name_plural = "Currencies"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} ({self.symbol})"
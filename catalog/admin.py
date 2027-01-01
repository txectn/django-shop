from django.contrib import admin
from unfold.admin import ModelAdmin, StackedInline, TabularInline

from inventory.models import Inventory

from .models import (
    Brand,
    Category,
    Collection,
    Currency,
    Media,
    Option,
    OptionName,
    # OptionValue,
    Product,
    ProductModel,
    Review,
    Tag,
    Variant,
    VariantOption,
)

# Product Tab 1: Media
class MediaInline(TabularInline):
    model = Media
    extra = 0
    tab = True

    fields = (
        "file",
        "media_type",
        "alt_text",
        "position",
    )

    ordering = ("position", "id")

# Product Tab 2: Variants -> Inventory
class VariantInventoryInline(TabularInline):
    model = Inventory
    fk_name = "variant"
    extra = 0

    # Product is automatically derived from the variant.
    fields = (
        "quantity",
        "reserved_quantity",
    )

# Product Tab 3: Variants -> Options
class VariantOptionInline(TabularInline):
    model = VariantOption
    extra = 0
    autocomplete_fields = ("option",)
    exclude = ("option_name",)   # auto-filled, not user-editable
    fields = ("option",)

# Product Tab 3: Variants
class VariantInline(StackedInline):
    model = Variant
    extra = 0
    tab = True
    show_count = True

    inlines = [
        VariantOptionInline,
        VariantInventoryInline,
    ]

    # filter_horizontal = ("options",)

    fields = (
        ("sku", "is_active"),
        "position",
        ("price", "compare_at_price", "cost"),
        ("currency", "thumbnail"),
        # "options",
    )

# Product Tab 3: Product-Level Inventory
class ProductInventoryInline(TabularInline):
    model = Inventory
    fk_name = "product"
    extra = 0
    tab = True

    fields = (
        "quantity",
        "reserved_quantity",
    )

    def get_queryset(self, request):
        return super().get_queryset(request).filter(
            variant__isnull=True
        )

# Product Admin
@admin.register(Product)
class ProductAdmin(ModelAdmin):
    compressed_fields = True

    list_display = (
        "name",
        "brand",
        "price",
        "currency",
        "shipping",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "brand",
        "currency",
        "categories",
        "collections",
    )

    search_fields = (
        "name",
        "slug",
        "subtitle",
        "variants__sku",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    autocomplete_fields = (
        "currency",
        "shipping",
        "brand",
        "product_model",
        "categories",
        "collections",
        "tags",
    )

    inlines = [
        MediaInline,
        VariantInline,
        ProductInventoryInline,
    ]

    fieldsets = (
        (
            "Basic Info",
            {
                "fields": (
                    ("name", "slug"),
                    "subtitle",
                    "description",
                    ("brand", "product_model"),
                    ("is_active", "thumbnail"),
                ),
            },
        ),
        (
            "Pricing & Shipping",
            {
                "fields": (
                    ("price", "compare_at_price", "cost"),
                    ("currency", "shipping"),
                ),
            },
        ),
        (
            "Taxonomy",
            {
                "fields": (
                    "categories",
                    "collections",
                    "tags",
                ),
            },
        ),
        (
            "Metadata",
            {
                "classes": ("collapse",),
                "fields": ("metadata",),
            },
        ),
    )

#==================================================
# Supporting Catalog Admins
#==================================================

# For ForeignKey relationships Product Inline
class ProductInline(admin.TabularInline):
    model = Product
    extra = 0

    fields = (
        "name",
        "slug",
        "price",
        "is_active",
    )

    readonly_fields = (
        "name",
        "slug",
        "price",
        "is_active",
    )


# For Category-Product relationships
class ProductCategoryInline(admin.TabularInline):
    model = Product.categories.through
    extra = 0
    autocomplete_fields = ("product",)

    fields = ("product",)

# For Collection-Product relationships
class ProductCollectionInline(admin.TabularInline):
    model = Product.collections.through
    extra = 0
    autocomplete_fields = ("product",)

    fields = ("product",)

# For Tag-Product relationships
class ProductTagInline(admin.TabularInline):
    model = Product.tags.through
    extra = 0
    autocomplete_fields = ("product",)

    fields = ("product",)

# Category
@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ("name", "slug", "parent")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("parent",)
    inlines = [ProductCategoryInline]

# Brand
@admin.register(Brand)
class BrandAdmin(ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductInline]

# Product Model
@admin.register(ProductModel)
class ProductModelAdmin(ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

# Collection
@admin.register(Collection)
class CollectionAdmin(ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductCollectionInline]

# Tag
@admin.register(Tag)
class TagAdmin(ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductTagInline]

# Currency
@admin.register(Currency)
class CurrencyAdmin(ModelAdmin):
    list_display = ("code", "name", "symbol")
    search_fields = ("code", "name")

# Option
@admin.register(OptionName)
class OptionNameAdmin(ModelAdmin):
    search_fields = ("name",)

# Option Value
# @admin.register(OptionValue)
# class OptionValueAdmin(ModelAdmin):
#     search_fields = ("value",)

# Option
@admin.register(Option)
class OptionAdmin(ModelAdmin):
    list_display = ("name", "value")
    search_fields = ("name__name", "value__value")
    autocomplete_fields = ("name",)

# Review
@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = (
        "product",
        "user",
        "rating",
        "likes",
        "created_at",
    )

    list_filter = ("rating",)

    search_fields = (
        "product__name",
        "user__username",
    )

    autocomplete_fields = ("product",)

# Variant
@admin.register(Variant)
class VariantAdmin(ModelAdmin):
    compressed_fields = True

    list_display = (
        "sku",
        "product",
        "price",
        "currency",
        "is_active",
        "position",
        "created_at",
    )

    list_filter = (
        "is_active",
        "currency",
        "product",
    )

    search_fields = (
        "sku",
        "product__name",
    )

    autocomplete_fields = (
        "product",
        "currency",
        # "options",
    )

    list_select_related = (
        "product",
        "currency",
    )

    readonly_fields = ("product",)

    # filter_horizontal = ("options",)

    inlines = [
        VariantOptionInline,
        VariantInventoryInline,
    ]

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    ("product", "sku"),
                    ("is_active", "position"),
                    "thumbnail",
                    # "options",
                ),
            },
        ),
        (
            "Pricing",
            {
                "fields": (
                    ("price", "compare_at_price", "cost"),
                    "currency",
                ),
            },
        ),
    )

from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Inventory


@admin.register(Inventory)
class InventoryAdmin(ModelAdmin):

    list_display = (
        "product",
        "variant",
        "quantity",
        "reserved_quantity",
        "available_stock",
        "created_at",
    )

    list_filter = (
        "product",
    )

    search_fields = (
        "product__name",
        "variant__sku",
    )

    autocomplete_fields = (
        "product",
    )

    list_select_related = (
        "product",
        "variant",
    )

    @admin.display(
        description="Available Stock",
        ordering="quantity",
    )
    def available_stock(self, obj):
        return obj.available_quantity

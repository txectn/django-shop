from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Shipping, ShippingZone


# ==========================================================
# Shipping Zone Admin
# ==========================================================

@admin.register(ShippingZone)
class ShippingZoneAdmin(ModelAdmin):

    list_display = (
        "country",
        "region",
        "city",
        "created_at",
    )

    list_filter = (
        "country",
        "region",
    )

    search_fields = (
        "country",
        "region",
        "city",
    )


# ==========================================================
# Shipping Admin
# ==========================================================

@admin.register(Shipping)
class ShippingAdmin(ModelAdmin):

    list_display = (
        "name",
        "shipping_zone",
        "default_rate",
        "inner_zone_rate",
        "outer_zone_rate",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "shipping_zone",
    )

    search_fields = (
        "name",
        "description",
        "shipping_zone__country",
        "shipping_zone__region",
        "shipping_zone__city",
    )

    autocomplete_fields = (
        "shipping_zone",
    )

    list_select_related = (
        "shipping_zone",
    )

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "name",
                    "description",
                    "is_active",
                ),
            },
        ),
        (
            "Shipping Rates",
            {
                "fields": (
                    "default_rate",
                    "inner_zone_rate",
                    "outer_zone_rate",
                ),
            },
        ),
        (
            "Shipping Location",
            {
                "fields": (
                    "shipping_zone",
                ),
            },
        ),
    )

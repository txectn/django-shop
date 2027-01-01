from django.db import models

from core.models import BaseModel

# Shipping Zone
class ShippingZone(BaseModel):
    country = models.CharField(max_length=100)

    region = models.CharField(
        max_length=150,
        blank=True,
    )

    city = models.CharField(
        max_length=150,
        blank=True,
    )

    class Meta:
        ordering = ["country", "region", "city"]
        verbose_name = "Shipping Zone"
        verbose_name_plural = "Shipping Zones"

    def __str__(self):
        location = [self.city, self.region, self.country]
        return ", ".join(part for part in location if part)

# Shipping
class Shipping(BaseModel):
    name = models.CharField(max_length=255)

    description = models.TextField(blank=True)

    default_rate = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    inner_zone_rate = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    outer_zone_rate = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    is_active = models.BooleanField(default=True)

    shipping_zone = models.ForeignKey(
        ShippingZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipping_methods",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Shipping"
        verbose_name_plural = "Shipping"

    def __str__(self):
        return self.name
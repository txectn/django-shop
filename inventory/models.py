from django.db import models

from core.models import BaseModel

# Inventory
class Inventory(BaseModel):
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="inventory",
    )

    variant = models.ForeignKey(
        "catalog.Variant",
        on_delete=models.CASCADE,
        related_name="inventory",
        null=True,
        blank=True,
    )

    quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Inventory"
        constraints = [
            models.UniqueConstraint(
                fields=["product", "variant"],
                name="unique_product_variant_inventory",
            ),
        ]

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity

    def __str__(self):
        return f"{self.product} - {self.available_quantity}"
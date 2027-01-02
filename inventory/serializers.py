
from rest_framework import serializers

from .models import Inventory


class InventorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Inventory
        fields = "__all__"
        read_only_fields = ("id",)

    def validate(self, attrs):
        product = attrs.get(
            "product",
            getattr(self.instance, "product", None),
        )

        variant = attrs.get(
            "variant",
            getattr(self.instance, "variant", None),
        )

        if variant and product:
            if variant.product_id != product.pk:
                raise serializers.ValidationError({
                    "variant": (
                        "This variant does not belong "
                        "to the selected product."
                    )
                })

        if (
            attrs.get(
                "reserved_quantity",
                getattr(self.instance, "reserved_quantity", 0),
            )
            >
            attrs.get(
                "quantity",
                getattr(self.instance, "quantity", 0),
            )
        ):
            raise serializers.ValidationError({
                "reserved_quantity": (
                    "Reserved quantity cannot exceed total quantity."
                )
            })

        return attrs

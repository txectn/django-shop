
from rest_framework import serializers

from .models import Shipping, ShippingZone


# ==========================================================
# Shipping Zone
# ==========================================================

class ShippingZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingZone
        fields = "__all__"


# ==========================================================
# Shipping
# ==========================================================

class ShippingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipping
        fields = "__all__"

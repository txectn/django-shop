import os
import json
import subprocess
import tempfile

from PIL import Image, UnidentifiedImageError

from rest_framework import serializers

from .models import (
    Brand,
    Category,
    Collection,
    Currency,
    Media,
    Option,
    OptionName,
    Product,
    ProductModel,
    Review,
    Tag,
    Variant,
    VariantOption,
)

from django.db import transaction

# ==========================================================
# Media Validation
# ==========================================================

MAX_IMAGE_SIZE = 1 * 1024 * 1024       # 1 MB
MAX_VIDEO_SIZE = 10 * 1024 * 1024      # 10 MB

IMAGE_FORMATS = {
    "JPEG": {".jpg", ".jpeg"},
    "PNG": {".png"},
    "WEBP": {".webp"},
    "GIF": {".gif"},
}

VIDEO_FORMATS = {
    ".mp4",
    ".webm",
    ".mov",
}


def validate_file_size(file, max_size):
    if file.size > max_size:
        raise serializers.ValidationError(
            f"File size cannot exceed {max_size // (1024 * 1024)} MB."
        )


def validate_image(file):
    validate_file_size(file, MAX_IMAGE_SIZE)

    extension = os.path.splitext(file.name)[1].lower()

    try:
        with Image.open(file) as image:
            image.verify()

        file.seek(0)

        with Image.open(file) as image:
            image_format = image.format
            width, height = image.size

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
    ):
        raise serializers.ValidationError("Invalid or corrupted image.")

    finally:
        file.seek(0)

    if extension not in IMAGE_FORMATS.get(image_format, set()):
        raise serializers.ValidationError(
            "Image extension does not match its actual format."
        )

    if width < 100 or height < 100:
        raise serializers.ValidationError(
            "Image dimensions must be at least 100 × 100 pixels."
        )

    if width > 8000 or height > 8000:
        raise serializers.ValidationError(
            "Image dimensions cannot exceed 8000 × 8000 pixels."
        )


def validate_video(file):
    validate_file_size(file, MAX_VIDEO_SIZE)

    extension = os.path.splitext(file.name)[1].lower()

    if extension not in VIDEO_FORMATS:
        raise serializers.ValidationError(
            "Allowed video formats are MP4, WEBM and MOV."
        )

    try:
        with tempfile.NamedTemporaryFile(suffix=extension) as temp:
            for chunk in file.chunks():
                temp.write(chunk)

            temp.flush()

            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=width,height",
                    "-of", "json",
                    temp.name,
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=True,
            )

        data = json.loads(result.stdout)
        streams = data.get("streams", [])

        if not streams:
            raise serializers.ValidationError(
                "Invalid video or no video stream found."
            )

        width = streams[0]["width"]
        height = streams[0]["height"]

    except FileNotFoundError:
        raise serializers.ValidationError(
            "FFprobe is not installed or unavailable."
        )

    except (
        subprocess.SubprocessError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise serializers.ValidationError(
            "Invalid or unsupported video file."
        )

    finally:
        file.seek(0)

    if width < 240 or height < 240:
        raise serializers.ValidationError(
            "Video dimensions must be at least 240 × 240 pixels."
        )

    if width > 3840 or height > 2160:
        raise serializers.ValidationError(
            "Maximum video resolution is 3840 × 2160."
        )

# ==========================================================
# Category
# ==========================================================

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Brand
# ==========================================================

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Product Model
# ==========================================================

class ProductModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductModel
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Collection
# ==========================================================

class CollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Tag
# ==========================================================

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Option Name
# ==========================================================

class OptionNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = OptionName
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Option
# ==========================================================

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = "__all__"
        read_only_fields = ("id",)

# ==========================================================
# Product Review
# ==========================================================

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ("id",)

        extra_kwargs = {
            "rating": {
                "min_value": 1,
                "max_value": 5,
            }
        }


# ==========================================================
# Currency
# ==========================================================

class CurrencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Currency
        fields = "__all__"
        read_only_fields = ("id",)

# ==========================================================
# Product Media
# ==========================================================

class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = "__all__"
        read_only_fields = ("id", "product")

    def validate(self, attrs):
        file = attrs.get("file")

        media_type = attrs.get(
            "media_type",
            getattr(self.instance, "media_type", None),
        )

        # Existing media without a new file.
        if file is None and self.instance:
            if media_type == self.instance.media_type:
                return attrs

            file = self.instance.file

        if not file:
            raise serializers.ValidationError({
                "file": "A media file is required."
            })

        # Image validation
        if media_type == "image":
            validate_image(file)

        # Video validation
        elif media_type == "video":
            validate_video(file)

        else:
            raise serializers.ValidationError({
                "media_type": "Only image and video are allowed."
            })

        return attrs


# ==========================================================
# Variant Option
# ==========================================================

class VariantOptionSerializer(serializers.ModelSerializer):
    option_name = serializers.PrimaryKeyRelatedField(
        read_only=True,
    )

    class Meta:
        model = VariantOption
        fields = "__all__"
        read_only_fields = ("id", "option_name")

    def validate(self, attrs):
        variant = attrs.get(
            "variant",
            getattr(self.instance, "variant", None),
        )
        option = attrs.get(
            "option",
            getattr(self.instance, "option", None),
        )

        if variant and option:
            queryset = VariantOption.objects.filter(
                variant=variant,
                option_name=option.name,
            )

            if self.instance:
                queryset = queryset.exclude(pk=self.instance.pk)

            if queryset.exists():
                raise serializers.ValidationError({
                    "option": (
                        f"This variant already has an option "
                        f"for '{option.name}'."
                    )
                })

        return attrs


# ==========================================================
# Variant
# ==========================================================

class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = "__all__"
        read_only_fields = ("id",)


# ==========================================================
# Product
# ==========================================================

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = ("id",)


# class ProductListSerializer(serializers.ModelSerializer):
#     class Meta: 
#         model = Product
#         fields = ["id", ]

# Product Admin Serializer
class ProductAdminSerializer(serializers.ModelSerializer):
    media = MediaSerializer(many=True, required=False)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "subtitle",
            "description",
            "thumbnail",
            "price",
            "compare_at_price",
            "cost",
            "currency",
            "shipping",
            "categories",
            "brand",
            "product_model",
            "collections",
            "tags",
            "metadata",
            "is_active",
            "media",
        ]
        read_only_fields = ["id"]

    @transaction.atomic
    def create(self, validated_data):
        media_data = validated_data.pop("media", [])

        # Create product
        product = Product.objects.create(**validated_data)

        # Create product media
        for media_item in media_data:
            Media.objects.create(
                product=product,
                **media_item,
            )

        return product
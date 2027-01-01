from django.conf import settings
from django.db import models
from django.utils.text import slugify

# ==========================================================
# Base Model
# ==========================================================

class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

from django.conf import settings
from django.db import models


class StorageLocation(models.Model):
    class BackendType(models.TextChoices):
        LOCAL = "local", "Local filesystem"
        S3_COMPATIBLE = "s3_compatible", "S3-compatible object storage"
        AZURE_BLOB = "azure_blob", "Azure Blob Storage"
        GOOGLE_CLOUD = "google_cloud", "Google Cloud Storage"

    name = models.CharField(max_length=100, unique=True)
    backend_type = models.CharField(max_length=30, choices=BackendType.choices)
    location_uri = models.CharField(
        max_length=500,
        help_text="A local base path or object-storage URI; never store credentials here.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class ResourceTag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Resource(models.Model):
    class ResourceType(models.TextChoices):
        PDF = "pdf", "PDF"
        POWERPOINT = "powerpoint", "PowerPoint"
        WORD = "word", "Word"
        EXCEL = "excel", "Excel"
        WEBSITE_LINK = "website_link", "Website link"
        VIDEO = "video", "Video"
        IMAGE = "image", "Image"

    class Language(models.TextChoices):
        ENGLISH = "en", "English"
        HINDI = "hi", "Hindi"
        MARATHI = "mr", "Marathi"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    resource_type = models.CharField(max_length=20, choices=ResourceType.choices)
    language = models.CharField(max_length=2, choices=Language.choices)
    category = models.CharField(max_length=100, blank=True)
    tags = models.ManyToManyField(ResourceTag, related_name="resources", blank=True)
    original_source = models.URLField(max_length=2048, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_resources",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("-created_at", "-pk")
        indexes = [
            models.Index(
                fields=("resource_type", "language", "category", "is_active"),
                name="resource_filter_idx",
            )
        ]

    def __str__(self):
        return self.title


class ResourceStorageReference(models.Model):
    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name="storage_references",
    )
    storage_location = models.ForeignKey(
        StorageLocation,
        on_delete=models.PROTECT,
        related_name="resource_references",
    )
    object_key = models.CharField(max_length=1024)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("storage_location", "object_key"),
                name="resource_storage_key_uniq",
            )
        ]

    def __str__(self):
        return "{}:{}".format(self.storage_location, self.object_key)

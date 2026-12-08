from django.contrib import admin

from apps.resources.models import (
    Resource,
    ResourceStorageReference,
    ResourceTag,
    StorageLocation,
)


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "resource_type",
        "category",
        "language",
        "is_active",
        "created_by",
        "updated_at",
    )
    list_filter = ("resource_type", "language", "category", "is_active")
    search_fields = ("title", "description", "original_source", "tags__name")
    filter_horizontal = ("tags",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(ResourceTag)
class ResourceTagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ("name", "backend_type", "is_active", "updated_at")
    list_filter = ("backend_type", "is_active")
    search_fields = ("name", "location_uri")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ResourceStorageReference)
class ResourceStorageReferenceAdmin(admin.ModelAdmin):
    list_display = ("resource", "storage_location", "object_key")
    list_filter = ("storage_location",)
    search_fields = ("resource__title", "storage_location__name", "object_key")

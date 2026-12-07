from django.db import transaction
from rest_framework import serializers

from .models import Resource, ResourceStorageReference, ResourceTag, StorageLocation


class StorageLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageLocation
        fields = (
            "id",
            "name",
            "backend_type",
            "location_uri",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class ResourceStorageReferenceSerializer(serializers.ModelSerializer):
    storage_location = serializers.PrimaryKeyRelatedField(
        queryset=StorageLocation.objects.filter(is_active=True)
    )

    class Meta:
        model = ResourceStorageReference
        fields = ("id", "storage_location", "object_key")
        read_only_fields = ("id",)


class TagListField(serializers.ListField):
    child = serializers.CharField(max_length=50, trim_whitespace=True)

    def to_representation(self, value):
        names = value.order_by("name").values_list("name", flat=True)
        return super().to_representation(names)


class ResourceSerializer(serializers.ModelSerializer):
    tags = TagListField(required=False)
    storage_references = ResourceStorageReferenceSerializer(
        many=True,
        required=False,
    )
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Resource
        fields = (
            "id",
            "title",
            "description",
            "resource_type",
            "language",
            "category",
            "tags",
            "storage_references",
            "original_source",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_tags(self, tags):
        return list(dict.fromkeys(tag.strip() for tag in tags))

    @staticmethod
    def set_tags(resource, tag_names):
        tags = [
            ResourceTag.objects.get_or_create(name=name)[0]
            for name in tag_names
        ]
        resource.tags.set(tags)

    @staticmethod
    def set_storage_references(resource, references):
        resource.storage_references.all().delete()
        ResourceStorageReference.objects.bulk_create(
            [
                ResourceStorageReference(resource=resource, **reference)
                for reference in references
            ]
        )

    @transaction.atomic
    def create(self, validated_data):
        tag_names = validated_data.pop("tags", [])
        references = validated_data.pop("storage_references", [])
        resource = Resource.objects.create(**validated_data)
        self.set_tags(resource, tag_names)
        self.set_storage_references(resource, references)
        return resource

    @transaction.atomic
    def update(self, instance, validated_data):
        tag_names = validated_data.pop("tags", None)
        references = validated_data.pop("storage_references", None)

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)
        instance.save()

        if tag_names is not None:
            self.set_tags(instance, tag_names)
        if references is not None:
            self.set_storage_references(instance, references)
        return instance

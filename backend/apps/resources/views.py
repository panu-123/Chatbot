from django.db.models import Q
from rest_framework import generics, mixins, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Resource, StorageLocation
from .permissions import IsEmployeeOrAdmin, IsEmployeeOrAdminOrReadOnly
from .serializers import ResourceSerializer, StorageLocationSerializer


class ResourcePagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 100


class ResourceQuerysetMixin:
    def get_queryset(self):
        queryset = (
            Resource.objects.select_related("created_by")
            .prefetch_related("tags", "storage_references")
        )
        user = self.request.user
        include_inactive = (
            user.is_authenticated
            and (getattr(user, "account_type", None) == "employee" or user.is_staff)
            and self.request.query_params.get("include_inactive", "").lower()
            == "true"
        )
        if not include_inactive:
            queryset = queryset.filter(is_active=True)

        for parameter in ("resource_type", "language"):
            value = self.request.query_params.get(parameter)
            if value:
                queryset = queryset.filter(**{parameter: value})

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__iexact=category)

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(category__icontains=search)
                | Q(original_source__icontains=search)
                | Q(tags__name__icontains=search)
            ).distinct()
        return queryset


class ResourceListCreateView(
    ResourceQuerysetMixin,
    generics.ListCreateAPIView,
):
    serializer_class = ResourceSerializer
    permission_classes = (IsEmployeeOrAdminOrReadOnly,)
    pagination_class = ResourcePagination

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ResourceDetailView(
    ResourceQuerysetMixin,
    generics.RetrieveUpdateAPIView,
):
    serializer_class = ResourceSerializer
    permission_classes = (IsEmployeeOrAdminOrReadOnly,)


class ResourceDeactivateView(APIView):
    permission_classes = (IsEmployeeOrAdmin,)

    def post(self, request, pk):
        resource = generics.get_object_or_404(
            Resource,
            pk=pk,
            is_active=True,
        )
        resource.is_active = False
        resource.save(update_fields=("is_active", "updated_at"))
        return Response(
            {"detail": "Resource deactivated."},
            status=status.HTTP_200_OK,
        )


class StorageLocationListCreateView(generics.ListCreateAPIView):
    queryset = StorageLocation.objects.all()
    serializer_class = StorageLocationSerializer
    permission_classes = (IsEmployeeOrAdmin,)


class StorageLocationDetailView(generics.RetrieveUpdateAPIView):
    queryset = StorageLocation.objects.all()
    serializer_class = StorageLocationSerializer
    permission_classes = (IsEmployeeOrAdmin,)

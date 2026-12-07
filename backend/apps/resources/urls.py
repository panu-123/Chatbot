from django.urls import path

from .views import (
    ResourceDeactivateView,
    ResourceDetailView,
    ResourceListCreateView,
    StorageLocationDetailView,
    StorageLocationListCreateView,
)


urlpatterns = [
    path("", ResourceListCreateView.as_view(), name="resource-list"),
    path("<int:pk>/", ResourceDetailView.as_view(), name="resource-detail"),
    path(
        "<int:pk>/deactivate/",
        ResourceDeactivateView.as_view(),
        name="resource-deactivate",
    ),
    path(
        "storage-locations/",
        StorageLocationListCreateView.as_view(),
        name="storage-location-list",
    ),
    path(
        "storage-locations/<int:pk>/",
        StorageLocationDetailView.as_view(),
        name="storage-location-detail",
    ),
]

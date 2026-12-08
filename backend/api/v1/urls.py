from django.urls import include, path

from .views import health_check


urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("auth/", include("apps.authentication.urls")),
    path("resources/", include("apps.resources.urls")),
    path("chatbot/", include("apps.chatbot.urls")),
]

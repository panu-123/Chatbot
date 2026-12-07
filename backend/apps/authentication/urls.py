from django.urls import path

from .views import (
    CsrfTokenView,
    CurrentUserView,
    EmployeeCreationView,
    LoginView,
    LogoutView,
    RegistrationView,
)


urlpatterns = [
    path("csrf/", CsrfTokenView.as_view(), name="auth-csrf"),
    path("register/", RegistrationView.as_view(), name="auth-register"),
    path("employees/", EmployeeCreationView.as_view(), name="auth-employees"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", CurrentUserView.as_view(), name="auth-current-user"),
]

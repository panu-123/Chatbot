from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_resource_administrator(user):
    return bool(
        user.is_authenticated
        and user.is_active
        and (
            getattr(user, "account_type", None) == "employee"
            or user.is_staff
        )
    )


class IsEmployeeOrAdminOrReadOnly(BasePermission):
    message = "Only employees and administrators can modify resources."

    def has_permission(self, request, view):
        if not request.user.is_authenticated or not request.user.is_active:
            return False
        return request.method in SAFE_METHODS or is_resource_administrator(
            request.user
        )


class IsEmployeeOrAdmin(BasePermission):
    message = "Only employees and administrators can manage storage locations."

    def has_permission(self, request, view):
        return is_resource_administrator(request.user)

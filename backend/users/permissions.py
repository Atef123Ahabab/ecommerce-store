from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Allows access only to admin users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, "profile")
            and (getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False) or (getattr(request.user, "profile", None) and request.user.profile.role == "ADMIN"))
        )


class IsUser(BasePermission):
    """
    Allows access only to regular users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, "profile")
            and request.user.profile.role in ("CUSTOMER", "SELLER")
        )

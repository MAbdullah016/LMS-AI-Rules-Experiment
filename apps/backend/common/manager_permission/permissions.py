from common.manager_permission.base_permission import ApplicationBasePermission


class IsAuthenticated(ApplicationBasePermission):
    """Allows access only to authenticated users."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return True


class IsSuperUser(ApplicationBasePermission):
    message = "Only a superuser can manage users."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user and request.user.is_authenticated and request.user.is_superuser
        )

class AllowAny(ApplicationBasePermission):
    """
    Allow any access.
    This isn't strictly required, since you could use an empty
    permission_classes list, but it's useful because it makes the intention
    more explicit.
    """

    def has_permission(self, request, view):
        return True

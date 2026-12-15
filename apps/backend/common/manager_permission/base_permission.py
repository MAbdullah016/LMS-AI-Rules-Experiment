class ApplicationBasePermission:
    """
    Application-level base class for permission handling.
    """

    def has_permission(self, request, view):
        """
        Checks whether the request is permitted.
        """
        return True

    def has_object_permission(self, request, view, obj):
        """
        Checks whether access to a particular object is permitted.
        """
        return True
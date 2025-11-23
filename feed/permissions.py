from rest_framework import permissions


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and getattr(request.user, "is_admin", lambda: False)())


class IsOwnerRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and getattr(request.user, "is_owner", lambda: False)())


class IsAuthorOrAdmin(permissions.BasePermission):
    """Allow delete if user is the author or an admin/owner."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        # Authors can manage their own objects
        author = getattr(obj, "author", None)
        if author is not None and author == user:
            return True
        # Admins/Owners can manage
        return bool(getattr(user, "is_admin", lambda: False)())

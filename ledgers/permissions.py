# permissions.py
from rest_framework.permissions import BasePermission, SAFE_METHODS

class HasGroupPermission(BasePermission):
    """
    Map DRF actions to Django model permissions (view, add, change, delete).
    """

    def has_permission(self, request, view):
        # Allow safe methods (GET, HEAD, OPTIONS) if user has 'view_post'
        if request.method in SAFE_METHODS:
            return request.user.has_perm("main.view_post")

        if request.method == "POST":
            return request.user.has_perm("main.add_post")

        if request.method in ["PUT", "PATCH"]:
            return request.user.has_perm("main.change_post")

        if request.method == "DELETE":
            return request.user.has_perm("main.delete_post")

        return False

from rest_framework.permissions import BasePermission, SAFE_METHODS

class HasLedgerPermission(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return request.user.has_perm("ledgers.view_ledger")

        if request.method == "POST":
            return request.user.has_perm("ledgers.add_ledger")

        if request.method in ["PUT", "PATCH"]:
            return request.user.has_perm("ledgers.change_ledger")

        if request.method == "DELETE":
            return request.user.has_perm("ledgers.delete_ledger")

        return False

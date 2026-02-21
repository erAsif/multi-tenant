from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """
    Allows access only to superadmin users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superadmin)


class IsTenantAdmin(BasePermission):
    """
    Allows access only to tenant users/admins (not superadmin).
    """
    def has_permission(self, request, view):
        if request.user.tenant.plan.name:
            return bool(
                request.user
                and request.user.is_authenticated
                and request.user.is_staff
                and not request.user.is_superadmin
            )
        
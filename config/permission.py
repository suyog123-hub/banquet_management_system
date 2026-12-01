from rest_framework.permissions import BasePermission


class AdminGetOrPostAll(BasePermission):
    def has_permission(self, request, view):
        if request.method in ('GET', 'DELETE'):
            return request.user and request.user.is_authenticated and (
                request.user.is_staff or request.user.is_superuser
            )
        if request.method == 'POST':
            return True
        return False


class SuperAdminAllStaffGetPostUserPost(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ('GET', 'POST'):
            return True
        return False


class AdminStaffAllUserGet(BasePermission):
    def has_permission(self, request, view):
        if request.method in ('POST', 'PUT', 'DELETE', 'PATCH'):
            return (
                request.user
                and request.user.is_authenticated
                and (request.user.is_superuser or request.user.is_staff)
            )
        if request.method == 'GET':
            return True
        return False


class RoleBasedUserPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = getattr(request.user, 'role', None)
        if role == 'superadmin':
            return True
        if role == 'staff':
            return request.method in ('GET', 'POST', 'PUT', 'PATCH')
        if role == 'user':
            return request.method in ('GET', 'PUT', 'PATCH', 'DELETE')
        return False

    def has_object_permission(self, request, view, obj):
        role = getattr(request.user, 'role', None)
        if role == 'superadmin':
            return True
        if role == 'staff':
            return getattr(obj, 'organization', None) == request.user.organization
        if role == 'user':
            return obj == request.user
        return False

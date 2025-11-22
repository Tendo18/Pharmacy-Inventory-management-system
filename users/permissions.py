from rest_framework import permissions

class isAdminUser(permissions.BasePermission):
    """
    Allows access only to admin users.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'
    
class isStorekeeperUser(permissions.BasePermission):
    """
    Allows access only to storekeeper users.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['storekeeper', 'admin']
    
class isPharmacistUser(permissions.BasePermission):
    """
    Allows access only to pharmacist users.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['pharmacist', 'admin']
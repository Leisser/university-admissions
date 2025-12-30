"""
Custom permission classes for the University Management System.
"""
from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model
# from .models import has_permission  # Commented out - function may not exist yet
def has_permission(account, permission_code):
    """Temporary placeholder for has_permission function"""
    # TODO: Implement proper permission checking
    return account.user.is_superuser if account and hasattr(account, 'user') else False

User = get_user_model()


class HasPermission(BasePermission):
    """
    Custom permission class that checks if the user has a specific permission.
    """
    permission_code = None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Get the active account for the current user
        account = getattr(request.user, 'active_account', None)
        if not account:
            return False

        return has_permission(account, self.permission_code)


class CanManageUsers(HasPermission):
    permission_code = 'users.manage'


class CanViewUsers(HasPermission):
    permission_code = 'users.view'


class CanManageAdmissions(HasPermission):
    permission_code = 'admissions.manage'


class CanApproveAdmissions(HasPermission):
    permission_code = 'admissions.approve'


class CanViewAdmissions(HasPermission):
    permission_code = 'admissions.view'


class CanManagePrograms(HasPermission):
    permission_code = 'programs.manage'


class CanViewPrograms(HasPermission):
    permission_code = 'programs.view'


class CanManageRoles(HasPermission):
    permission_code = 'roles.manage'


class CanViewRoles(HasPermission):
    permission_code = 'roles.view'


class CanManageUniversity(HasPermission):
    permission_code = 'university.manage'


class IsUniversityAdmin(BasePermission):
    """
    Permission class for university administrators.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        account = getattr(request.user, 'active_account', None)
        if not account:
            return False

        # Check if user has university admin role
        return account.account_roles.filter(
            role__name__in=['University Admin', 'Super Admin'],
            is_active=True
        ).exists()


class IsStudent(BasePermission):
    """
    Permission class for students.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        account = getattr(request.user, 'active_account', None)
        if not account:
            return False

        return account.account_type == 'student'


class IsStaff(BasePermission):
    """
    Permission class for staff members.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        account = getattr(request.user, 'active_account', None)
        if not account:
            return False

        return account.account_type == 'staff'


class IsSuperUser(BasePermission):
    """
    Permission class for superusers.
    """
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_superuser
        )


class IsApplicant(BasePermission):
    """
    Permission class for applicants.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        account = getattr(request.user, 'active_account', None)
        if not account:
            return False

        return account.account_type == 'applicant'


class IsOwnerOrReadOnly(BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True

        # Write permissions are only allowed to the owner of the object.
        return obj.user == request.user

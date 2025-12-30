"""
Custom Permission Classes for Academic API
Implements role-based and object-level permissions
"""
from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    Permission for admin users only
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsStudent(permissions.BasePermission):
    """
    Permission for student users
    """
    def has_permission(self, request, view):
        return request.user and hasattr(request.user, 'student_profile')


class IsFaculty(permissions.BasePermission):
    """
    Permission for faculty users
    """
    def has_permission(self, request, view):
        return request.user and hasattr(request.user, 'faculty_profile')


class IsDepartmentAdmin(permissions.BasePermission):
    """
    Permission for department administrators
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Check if user is a department chair or has department admin role
        return (
            hasattr(request.user, 'faculty_profile') and
            request.user.faculty_profile.departments_as_chair.exists()
        )


class IsSchoolAdmin(permissions.BasePermission):
    """
    Permission for school/college administrators
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Check if user is a dean or has school admin role
        return (
            hasattr(request.user, 'faculty_profile') and
            request.user.faculty_profile.schools_as_dean.exists()
        )


class ReadOnly(permissions.BasePermission):
    """
    Read-only permission (GET, HEAD, OPTIONS)
    """
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS


class AcademicReadPermission(permissions.BasePermission):
    """
    Allow read access to all authenticated users
    Write access only to admin/faculty
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Read access for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write access only for staff or faculty
        return request.user.is_staff or hasattr(request.user, 'faculty_profile')


class CoursePermission(permissions.BasePermission):
    """
    Custom permission for Course model
    - Read: All authenticated users
    - Create/Update/Delete: Faculty and Admin only
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if request.method in permissions.SAFE_METHODS:
            return True
        
        return request.user.is_staff or hasattr(request.user, 'faculty_profile')
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Admin can do anything
        if request.user.is_staff:
            return True
        
        # Faculty can only modify courses in their department
        if hasattr(request.user, 'faculty_profile'):
            faculty = request.user.faculty_profile
            return obj.department in faculty.appointments.values_list('department', flat=True)
        
        return False


class GradePermission(permissions.BasePermission):
    """
    Custom permission for Grade-related models
    - Read: Students (own grades), Faculty (their courses), Admin (all)
    - Create/Update: Faculty (their courses), Admin (all)
    - Delete: Admin only
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Admin can do anything
        if request.user.is_staff:
            return True
        
        # Faculty can read and write
        if hasattr(request.user, 'faculty_profile'):
            return True
        
        # Students can only read
        if hasattr(request.user, 'student_profile'):
            return request.method in permissions.SAFE_METHODS
        
        return False
    
    def has_object_permission(self, request, view, obj):
        # Admin can do anything
        if request.user.is_staff:
            return True
        
        # Faculty can modify grades for their courses
        if hasattr(request.user, 'faculty_profile'):
            faculty = request.user.faculty_profile
            # Check if faculty teaches the course section
            if hasattr(obj, 'section'):
                return obj.section.faculty_assignments.filter(faculty=faculty).exists()
            return False
        
        # Students can only view their own grades
        if hasattr(request.user, 'student_profile'):
            if request.method in permissions.SAFE_METHODS:
                return obj.student == request.user.student_profile

        return False


class RegistrationPermission(permissions.BasePermission):
    """
    Custom permission for Registration-related models
    - Students can manage their own registration
    - Faculty/Admin can view all
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return True

    def has_object_permission(self, request, view, obj):
        # Admin can do anything
        if request.user.is_staff:
            return True

        # Students can only manage their own registration
        if hasattr(request.user, 'student_profile'):
            if hasattr(obj, 'student'):
                return obj.student == request.user.student_profile

        # Faculty can view
        if hasattr(request.user, 'faculty_profile'):
            return request.method in permissions.SAFE_METHODS

        return False


class EnrollmentPermission(permissions.BasePermission):
    """
    Custom permission for Enrollment-related models
    - Students can enroll themselves
    - Faculty can view enrollments for their courses
    - Admin can do anything
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return True

    def has_object_permission(self, request, view, obj):
        # Admin can do anything
        if request.user.is_staff:
            return True

        # Students can manage their own enrollments
        if hasattr(request.user, 'student_profile'):
            if hasattr(obj, 'student'):
                return obj.student == request.user.student_profile

        # Faculty can view enrollments for their courses
        if hasattr(request.user, 'faculty_profile'):
            if request.method in permissions.SAFE_METHODS:
                if hasattr(obj, 'section'):
                    faculty = request.user.faculty_profile
                    return obj.section.faculty_assignments.filter(faculty=faculty).exists()

        return False


class DepartmentPermission(permissions.BasePermission):
    """
    Custom permission for Department model
    - Read: All authenticated users
    - Write: Department chair or admin
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user.is_staff

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        # Admin can do anything
        if request.user.is_staff:
            return True

        # Department chair can modify their department
        if hasattr(request.user, 'faculty_profile'):
            return obj.chair == request.user.faculty_profile

        return False


class TranscriptPermission(permissions.BasePermission):
    """
    Custom permission for transcript and academic records
    - Students can view their own
    - Faculty can view students in their courses
    - Admin can view all
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.method in permissions.SAFE_METHODS  # Read-only

    def has_object_permission(self, request, view, obj):
        # Admin can view all
        if request.user.is_staff:
            return True

        # Students can view their own
        if hasattr(request.user, 'student_profile'):
            if hasattr(obj, 'student'):
                return obj.student == request.user.student_profile

        # Faculty can view students in their courses
        if hasattr(request.user, 'faculty_profile'):
            # This would require checking if student is enrolled in faculty's course
            # Implementation depends on specific model structure
            return False

        return False


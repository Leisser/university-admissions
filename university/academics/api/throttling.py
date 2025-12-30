"""
API Throttling/Rate Limiting Configuration
"""
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class AnonBurstRateThrottle(AnonRateThrottle):
    """
    Throttle for anonymous users - burst rate
    Allows 10 requests per minute
    """
    scope = 'anon_burst'
    rate = '10/min'


class AnonSustainedRateThrottle(AnonRateThrottle):
    """
    Throttle for anonymous users - sustained rate
    Allows 100 requests per hour
    """
    scope = 'anon_sustained'
    rate = '100/hour'


class UserBurstRateThrottle(UserRateThrottle):
    """
    Throttle for authenticated users - burst rate
    Allows 60 requests per minute
    """
    scope = 'user_burst'
    rate = '60/min'


class UserSustainedRateThrottle(UserRateThrottle):
    """
    Throttle for authenticated users - sustained rate
    Allows 1000 requests per hour
    """
    scope = 'user_sustained'
    rate = '1000/hour'


class StudentRateThrottle(UserRateThrottle):
    """
    Throttle for student users
    Allows 500 requests per hour
    """
    scope = 'student'
    rate = '500/hour'
    
    def allow_request(self, request, view):
        # Only apply to students
        if hasattr(request.user, 'student_profile'):
            return super().allow_request(request, view)
        return True  # Don't throttle non-students


class FacultyRateThrottle(UserRateThrottle):
    """
    Throttle for faculty users
    Allows 2000 requests per hour
    """
    scope = 'faculty'
    rate = '2000/hour'
    
    def allow_request(self, request, view):
        # Only apply to faculty
        if hasattr(request.user, 'faculty_profile'):
            return super().allow_request(request, view)
        return True  # Don't throttle non-faculty


class AdminRateThrottle(UserRateThrottle):
    """
    Throttle for admin users
    Allows 5000 requests per hour
    """
    scope = 'admin'
    rate = '5000/hour'
    
    def allow_request(self, request, view):
        # Only apply to admins
        if request.user and request.user.is_staff:
            return super().allow_request(request, view)
        return True  # Don't throttle non-admins


class WriteOperationThrottle(UserRateThrottle):
    """
    Throttle for write operations (POST, PUT, PATCH, DELETE)
    Allows 100 write operations per hour
    """
    scope = 'write_ops'
    rate = '100/hour'
    
    def allow_request(self, request, view):
        # Only apply to write operations
        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            return super().allow_request(request, view)
        return True  # Don't throttle read operations


class BulkOperationThrottle(UserRateThrottle):
    """
    Throttle for bulk operations
    Allows 10 bulk operations per hour
    """
    scope = 'bulk_ops'
    rate = '10/hour'


# Throttle class combinations for different viewsets
DEFAULT_THROTTLE_CLASSES = [
    UserBurstRateThrottle,
    UserSustainedRateThrottle,
]

ANONYMOUS_THROTTLE_CLASSES = [
    AnonBurstRateThrottle,
    AnonSustainedRateThrottle,
]

STUDENT_THROTTLE_CLASSES = [
    StudentRateThrottle,
    UserBurstRateThrottle,
]

FACULTY_THROTTLE_CLASSES = [
    FacultyRateThrottle,
    UserBurstRateThrottle,
]

ADMIN_THROTTLE_CLASSES = [
    AdminRateThrottle,
]

WRITE_THROTTLE_CLASSES = [
    WriteOperationThrottle,
    UserBurstRateThrottle,
    UserSustainedRateThrottle,
]


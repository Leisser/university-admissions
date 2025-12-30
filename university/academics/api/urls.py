"""
Main API URL Configuration with Versioning
Provides both versioned (v1) and unversioned (backward compatible) endpoints
"""
from django.urls import path, include

# URL patterns with versioning
urlpatterns = [
    # API v1 (Enhanced with permissions, validation, custom actions)
    path('v1/', include('academics.api.urls_v1')),

    # Default to v1 for backward compatibility
    # This allows existing clients to continue using /api/academics/courses/
    # while new clients can use /api/academics/v1/courses/
    path('', include('academics.api.urls_v1')),
]


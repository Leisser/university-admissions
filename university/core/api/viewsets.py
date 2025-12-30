"""
API ViewSets for Core models
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q

from core.models import Staff
from core.api.serializers import StaffSerializer
from rest_framework.permissions import IsAuthenticated

# Try to import permissions if they exist
try:
    from core.permissions import IsStaff, IsSuperUser
except ImportError:
    IsStaff = IsAuthenticated
    IsSuperUser = IsAuthenticated


class StaffViewSet(viewsets.ModelViewSet):
    """Staff viewset for non-academic staff"""
    queryset = Staff.objects.select_related('user', 'supervisor').all()
    serializer_class = StaffSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'staff_type', 'employment_type', 'status', 'department']
    search_fields = ['first_name', 'last_name', 'email', 'staff_id', 'position', 'department']
    ordering_fields = ['last_name', 'first_name', 'hire_date', 'created_at']
    ordering = ['last_name', 'first_name']

    def get_queryset(self):
        """Filter staff based on user role"""
        queryset = super().get_queryset()
        
        # If user has staff profile, they can see all staff
        # Otherwise, check permissions
        if hasattr(self.request.user, 'staff_profile') or self.request.user.is_staff:
            return queryset
        elif self.request.user.is_superuser:
            return queryset
        else:
            # Regular users can only see active staff
            return queryset.filter(is_active=True)


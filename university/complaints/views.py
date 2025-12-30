from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Complaint
from .serializers import ComplaintSerializer

class ComplaintViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing and editing complaints.
    """
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'updated_at']

    def _match_department(self, account_department, department_names, department_codes):
        """
        Helper method to check if an account's department matches any of the given department names or codes.
        Returns True if there's a match, False otherwise.
        """
        if not account_department:
            return False
        
        account_dept_lower = account_department.lower()
        
        # Match by department name
        for dept_name in department_names:
            if dept_name and (
                dept_name.lower() in account_dept_lower or 
                account_dept_lower in dept_name.lower()
            ):
                return True
        
        # Match by department code
        for dept_code in department_codes:
            if dept_code and (
                dept_code.lower() in account_dept_lower or 
                account_dept_lower in dept_code.lower()
            ):
                return True
        
        return False

    def get_queryset(self):
        """
        Return complaints based on user role:
        - Staff/Admin: All complaints
        - Faculty: Complaints about them, staff, or students in departments within their schools.
                    Follows hierarchy: Faculty → School → Department
                    (faculty sees complaints about ALL departments in their schools, not just their specific departments)
        - Others: Complaints they filed
        """
        user = self.request.user
        
        # Staff/admin see all complaints
        if user.is_staff or user.is_superuser:
            return Complaint.objects.all()
        
        # Try to get faculty profile (returns None if doesn't exist)
        faculty = getattr(user, 'faculty_profile', None)
        
        if faculty:
            try:
                # Base query: complaints about this faculty member
                queryset = Complaint.objects.filter(target_faculty=faculty)
                
                # Get departments this faculty member belongs to
                from academics.models.organization import FacultyAppointment, Department
                appointments = FacultyAppointment.objects.filter(
                    faculty=faculty,
                    is_active=True
                ).select_related('department', 'department__school')
                
                if appointments.exists():
                    # Get unique schools from faculty's departments
                    school_ids = set()
                    for app in appointments:
                        if app.department and app.department.school:
                            school_ids.add(app.department.school.id)
                    
                    if school_ids:
                        # Get ALL departments in these schools (following Faculty → School → Department hierarchy)
                        departments = Department.objects.filter(
                            school_id__in=school_ids,
                            is_active=True
                        ).select_related('school')
                        
                        # Get all department names and codes from these departments
                        department_names = [dept.name for dept in departments if dept.name]
                        department_codes = [dept.code for dept in departments if dept.code]
                        
                        # Build query for complaints about staff/users in departments within their schools
                        from core.models import Account
                        
                        # Get staff and student accounts in departments within these schools
                        staff_user_ids = set()
                        student_user_ids = set()
                        
                        if department_names or department_codes:
                            # Get all active staff and student accounts
                            accounts = Account.objects.filter(
                                account_type__in=['staff', 'student'],
                                status='active'
                            ).exclude(department='').select_related('user')
                            
                            # Match accounts to departments in the faculty's schools
                            for account in accounts:
                                if self._match_department(account.department, department_names, department_codes):
                                    if account.account_type == 'staff':
                                        staff_user_ids.add(account.user_id)
                                    elif account.account_type == 'student':
                                        student_user_ids.add(account.user_id)
                        
                        # Build Q objects for filtering
                        additional_q = Q()
                        
                        # Complaints about staff users in departments within their schools
                        if staff_user_ids:
                            additional_q |= Q(target_user_id__in=list(staff_user_ids))
                        
                        # Complaints about students in departments within their schools
                        if student_user_ids:
                            additional_q |= Q(target_user_id__in=list(student_user_ids))
                        
                        # Complaints targeting schools this faculty belongs to
                        additional_q |= Q(target_school_id__in=list(school_ids))
                        
                        # Combine queries
                        if additional_q:
                            queryset = queryset | Complaint.objects.filter(additional_q)
                
                return queryset.distinct()
                
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error filtering complaints for faculty: {e}", exc_info=True)
                # If faculty profile lookup fails, fall back to user's complaints
                return Complaint.objects.filter(complainer=user)
        
        # Default: return complaints filed by the user
        return Complaint.objects.filter(complainer=user)

    def perform_create(self, serializer):
        serializer.save(complainer=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def resolve(self, request, pk=None):
        """
        Custom action to mark a complaint as resolved.
        """
        complaint = self.get_object()
        complaint.status = 'resolved'
        complaint.save()
        return Response({'status': 'complaint resolved'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def dismiss(self, request, pk=None):
        """
        Custom action to dismiss a complaint.
        """
        complaint = self.get_object()
        complaint.status = 'dismissed'
        complaint.save()
        return Response({'status': 'complaint dismissed'})

"""
Enhanced API ViewSets with Permissions, Query Optimization, and Custom Actions
This file contains improved viewsets that address the issues identified in the analysis.
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum, Avg

from academics.models import *
from academics.api.serializers_enhanced import *
from academics.api.serializers import FacultyRankSerializer
from academics.api.permissions import *
from academics.api.mixins import *


# =====================================================================
# BASE VIEWSET
# =====================================================================

class BaseAcademicViewSet(viewsets.ModelViewSet):
    """
    Base viewset with common configuration
    """
    permission_classes = [AcademicReadPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """
        Return different serializers for different actions
        """
        # Check if viewset has list_serializer_class for list action
        if self.action == 'list' and hasattr(self, 'list_serializer_class'):
            return self.list_serializer_class
        return self.serializer_class


# =====================================================================
# PHASE 1: ORGANIZATION VIEWSETS
# =====================================================================

class FacultyOrganizationalViewSet(BaseAcademicViewSet):
    """Enhanced Faculty Organizational viewset"""
    queryset = FacultyOrganizational.objects.select_related('university', 'dean').prefetch_related('schools')
    serializer_class = FacultyOrganizationalSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'university', 'dean']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'established_date', 'created_at']


class SchoolViewSet(SchoolQueryMixin, BaseAcademicViewSet):
    """Enhanced School viewset"""
    queryset = School.objects.select_related('university', 'faculty', 'dean').all()
    serializer_class = SchoolSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'university', 'faculty', 'dean']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'established_date', 'created_at']


class DepartmentViewSet(DepartmentQueryMixin, BaseAcademicViewSet):
    """Enhanced Department viewset"""
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [DepartmentPermission]
    filterset_fields = ['is_active', 'school', 'chair']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'created_at']
    
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        """Get all courses in this department"""
        department = self.get_object()
        courses = department.courses.filter(is_active=True)
        serializer = CourseListSerializer(courses, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def faculty(self, request, pk=None):
        """Get all faculty in this department"""
        department = self.get_object()
        appointments = department.appointments.filter(is_active=True).select_related('faculty', 'faculty__user')
        serializer = FacultyAppointmentSerializer(appointments, many=True)
        return Response(serializer.data)


class FacultyRankViewSet(BaseAcademicViewSet):
    """Enhanced FacultyRank viewset"""
    queryset = FacultyRank.objects.all()
    serializer_class = FacultyRankSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'rank_type', 'university']
    search_fields = ['name']
    ordering_fields = ['level', 'name']


class FacultyViewSet(BaseAcademicViewSet):
    """Enhanced Faculty viewset"""
    queryset = Faculty.objects.select_related('user', 'current_rank').prefetch_related('appointments__department__school')
    serializer_class = FacultySerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'current_rank', 'is_tenured', 'status']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'faculty_id', 'first_name', 'last_name', 'email']
    ordering_fields = ['user__last_name', 'last_name', 'hire_date', 'created_at']
    
    def get_queryset(self):
        """Include appointments in queryset"""
        queryset = super().get_queryset()
        if self.action == 'list':
            queryset = queryset.prefetch_related(
                'appointments__department',
                'appointments__department__school'
            )
        return queryset
    
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        """Get courses taught by this faculty member"""
        faculty = self.get_object()
        term_id = request.query_params.get('term')
        
        assignments = faculty.section_assignments.select_related(
            'course_section__course_offering__course__department',
            'course_section__course_offering__academic_term'
        )
        
        if term_id:
            assignments = assignments.filter(course_section__course_offering__academic_term_id=term_id)
        
        serializer = FacultyAssignmentSerializer(assignments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """Get all appointments for this faculty member"""
        faculty = self.get_object()
        appointments = faculty.appointments.filter(is_active=True).select_related('department', 'department__school')
        serializer = FacultyAppointmentSerializer(appointments, many=True)
        return Response(serializer.data)


class FacultyAppointmentViewSet(BaseAcademicViewSet):
    """Enhanced FacultyAppointment viewset"""
    queryset = FacultyAppointment.objects.select_related('faculty', 'department', 'department__school')
    serializer_class = FacultyAppointmentSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['faculty', 'department', 'appointment_type', 'is_active']
    search_fields = ['faculty__user__first_name', 'faculty__user__last_name', 'department__name']
    ordering_fields = ['start_date', 'created_at']


class ResearchGroupViewSet(BaseAcademicViewSet):
    """Enhanced ResearchGroup viewset"""
    queryset = ResearchGroup.objects.select_related('department', 'director')
    serializer_class = ResearchGroupSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'department', 'director']
    search_fields = ['name', 'description', 'research_areas']
    ordering_fields = ['name', 'created_at']


# =====================================================================
# PHASE 1: COURSE VIEWSETS
# =====================================================================

class CourseViewSet(CourseQueryMixin, CourseActionMixin, BaseAcademicViewSet):
    """Enhanced Course viewset with custom actions"""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    list_serializer_class = CourseListSerializer
    permission_classes = [CoursePermission]
    filterset_fields = [
        'is_active',
        'department',
        'department__school',
        'level',
        'credits',
        'is_variable_credit',
    ]
    search_fields = ['code', 'title', 'description']
    ordering_fields = ['code', 'title', 'level', 'credits', 'created_at']
    
    def get_queryset(self):
        """Filter courses based on user role"""
        queryset = super().get_queryset()
        
        # Students and general users see only active courses
        if not self.request.user.is_staff and not hasattr(self.request.user, 'faculty_profile'):
            queryset = queryset.filter(is_active=True)
        
        return queryset


class CoursePrerequisiteViewSet(BaseAcademicViewSet):
    """Enhanced CoursePrerequisite viewset"""
    queryset = CoursePrerequisite.objects.select_related(
        'course__department',
        'prerequisite_course__department'
    )
    serializer_class = CoursePrerequisiteSerializer
    permission_classes = [CoursePermission]
    filterset_fields = ['course', 'prerequisite_course', 'is_active', 'is_concurrent_allowed']
    search_fields = ['course__code', 'prerequisite_course__code']
    ordering_fields = ['created_at']


class CourseLearningOutcomeViewSet(BaseAcademicViewSet):
    """Enhanced CourseLearningOutcome viewset"""
    queryset = CourseLearningOutcome.objects.select_related('course__department')
    serializer_class = CourseLearningOutcomeSerializer
    permission_classes = [CoursePermission]
    filterset_fields = ['course', 'outcome_type']
    search_fields = ['description']
    ordering_fields = ['course', 'order', 'created_at']


# =====================================================================
# PHASE 2: CURRICULUM VIEWSETS
# =====================================================================

class ProgramVersionViewSet(BaseAcademicViewSet):
    """Enhanced ProgramVersion viewset"""
    queryset = ProgramVersion.objects.select_related('program', 'approved_by', 'created_by')
    serializer_class = ProgramVersionSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['program', 'is_active', 'version_number']
    search_fields = ['program__name', 'version_number', 'description']
    ordering_fields = ['version_number', 'effective_date', 'created_at']


class ConcentrationViewSet(BaseAcademicViewSet):
    """Enhanced Concentration viewset"""
    queryset = Concentration.objects.all()
    serializer_class = ConcentrationSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'created_at']


# =====================================================================
# PHASE 2: REQUIREMENTS VIEWSETS
# =====================================================================

class DegreeRequirementViewSet(BaseAcademicViewSet):
    """Enhanced DegreeRequirement viewset"""
    queryset = DegreeRequirement.objects.select_related('program_version__program', 'category')
    serializer_class = DegreeRequirementSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['program_version', 'category', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['order', 'created_at']


class TransferCreditViewSet(BaseAcademicViewSet):
    """Enhanced TransferCredit viewset"""
    queryset = TransferCredit.objects.select_related(
        'student__user',
        'transfer_institution',
        'equivalent_course__department'
    )
    serializer_class = TransferCreditSerializer
    permission_classes = [TranscriptPermission]
    filterset_fields = ['student', 'transfer_institution', 'evaluation_status']
    search_fields = ['course_code', 'course_title']
    ordering_fields = ['evaluated_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own transfer credits
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


class DegreeAuditViewSet(BaseAcademicViewSet):
    """Enhanced DegreeAudit viewset"""
    queryset = DegreeAudit.objects.select_related(
        'student__user',
        'program_version__program'
    )
    serializer_class = DegreeAuditSerializer
    permission_classes = [TranscriptPermission]
    filterset_fields = ['student', 'program_version', 'audit_status']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['audit_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own audits
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset

    @action(detail=False, methods=['post'])
    def run_audit(self, request):
        """Run a degree audit for the current student"""
        if not hasattr(request.user, 'student_profile'):
            return Response(
                {'error': 'Only students can run degree audits'},
                status=status.HTTP_403_FORBIDDEN
            )

        student = request.user.student_profile
        program_version_id = request.data.get('program_version')

        if not program_version_id:
            return Response(
                {'error': 'program_version is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create audit (actual audit logic would be more complex)
        audit = DegreeAudit.objects.create(
            student=student,
            program_version_id=program_version_id,
            audit_type='student_requested'
        )

        serializer = self.get_serializer(audit)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# =====================================================================
# PHASE 3: ACADEMIC CALENDAR VIEWSETS
# =====================================================================

class AcademicYearViewSet(BaseAcademicViewSet):
    """Enhanced AcademicYear viewset"""
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['start_date', 'name', 'created_at']

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get the current academic year"""
        from django.utils import timezone
        today = timezone.now().date()

        year = AcademicYear.objects.filter(
            start_date__lte=today,
            end_date__gte=today
        ).first()

        if not year:
            return Response(
                {'error': 'No current academic year found'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = self.get_serializer(year)
        return Response(serializer.data)


class AcademicTermViewSet(BaseAcademicViewSet):
    """Enhanced AcademicTerm viewset"""
    queryset = AcademicTerm.objects.select_related('academic_year')
    serializer_class = AcademicTermSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['academic_year', 'term_type', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['start_date', 'name', 'created_at']

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get the current academic term"""
        from django.utils import timezone
        today = timezone.now().date()

        term = AcademicTerm.objects.filter(
            start_date__lte=today,
            end_date__gte=today
        ).first()

        if not term:
            return Response(
                {'error': 'No current academic term found'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = self.get_serializer(term)
        return Response(serializer.data)


# =====================================================================
# PHASE 4: FACILITIES & SCHEDULING VIEWSETS
# =====================================================================

class BuildingViewSet(BaseAcademicViewSet):
    """Enhanced Building viewset"""
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code', 'address']
    ordering_fields = ['name', 'code', 'created_at']


class RoomViewSet(BaseAcademicViewSet):
    """Enhanced Room viewset"""
    queryset = Room.objects.select_related('building')
    serializer_class = RoomSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['building', 'room_type', 'is_active']
    search_fields = ['room_number', 'building__name', 'building__code']
    ordering_fields = ['building__code', 'room_number', 'capacity', 'created_at']


class CourseSectionViewSet(CourseSectionQueryMixin, EnrollmentActionMixin, BaseAcademicViewSet):
    """Enhanced CourseSection viewset with enrollment actions"""
    queryset = CourseSection.objects.all()
    serializer_class = CourseSectionSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = [
        'course_offering',
        'status',
        'delivery_mode',
    ]
    search_fields = [
        'section_number',
        'course_offering__course__code',
        'course_offering__course__title',
    ]
    ordering_fields = ['section_number', 'created_at']

    def get_queryset(self):
        """Filter sections based on user role and query params"""
        queryset = super().get_queryset()

        # Filter by current term if requested
        if self.request.query_params.get('current_term'):
            from django.utils import timezone
            today = timezone.now().date()
            queryset = queryset.filter(
                course_offering__academic_term__start_date__lte=today,
                course_offering__academic_term__end_date__gte=today
            )

        return queryset


class MeetingPatternViewSet(BaseAcademicViewSet):
    """Enhanced MeetingPattern viewset"""
    queryset = MeetingPattern.objects.select_related('course_section__course_offering__course', 'room__building')
    serializer_class = MeetingPatternSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['course_section', 'room', 'days_of_week']
    search_fields = ['course_section__section_number', 'room__room_number']
    ordering_fields = ['start_time', 'created_at']


class FacultyAssignmentViewSet(BaseAcademicViewSet):
    """Enhanced FacultyAssignment viewset"""
    queryset = FacultyAssignment.objects.select_related(
        'faculty__user',
        'course_section__course_offering__course__department',
        'course_section__course_offering__academic_term'
    )
    serializer_class = FacultyAssignmentSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['faculty', 'course_section', 'role']
    search_fields = ['faculty__user__first_name', 'faculty__user__last_name']
    ordering_fields = ['created_at']


# =====================================================================
# PHASE 4: ENROLLMENT VIEWSETS
# =====================================================================

class SectionEnrollmentViewSet(EnrollmentQueryMixin, BaseAcademicViewSet):
    """Enhanced SectionEnrollment viewset"""
    queryset = SectionEnrollment.objects.all()
    serializer_class = SectionEnrollmentSerializer
    permission_classes = [EnrollmentPermission]
    filterset_fields = ['student', 'course_section', 'status', 'grading_option']
    search_fields = [
        'student__user__first_name',
        'student__user__last_name',
        'course_section__course_offering__course__code',
    ]
    ordering_fields = ['enrollment_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own enrollments
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        # Faculty can see enrollments for their courses
        elif hasattr(self.request.user, 'faculty_profile'):
            faculty = self.request.user.faculty_profile
            queryset = queryset.filter(
                section__faculty_assignments__faculty=faculty
            )

        return queryset


class WaitlistViewSet(BaseAcademicViewSet):
    """Enhanced Waitlist viewset"""
    queryset = Waitlist.objects.select_related(
        'student__user',
        'course_section__course_offering__course__department'
    )
    serializer_class = WaitlistSerializer
    permission_classes = [EnrollmentPermission]
    filterset_fields = ['student', 'course_section', 'status']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['position', 'added_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own waitlist entries
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


# =====================================================================
# PHASE 5: REGISTRATION VIEWSETS
# =====================================================================

class RegistrationCartViewSet(RegistrationCartQueryMixin, RegistrationActionMixin, BaseAcademicViewSet):
    """Enhanced RegistrationCart viewset with checkout action"""
    queryset = RegistrationCart.objects.all()
    serializer_class = RegistrationCartSerializer
    permission_classes = [RegistrationPermission]
    filterset_fields = ['student', 'academic_term']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['created_at']

    def get_queryset(self):
        """Students can only see their own cart"""
        queryset = super().get_queryset()

        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset

    @action(detail=False, methods=['get'])
    def my_cart(self, request):
        """Get current user's cart for current term"""
        if not hasattr(request.user, 'student_profile'):
            return Response(
                {'error': 'Only students have registration carts'},
                status=status.HTTP_403_FORBIDDEN
            )

        student = request.user.student_profile
        term_id = request.query_params.get('term')

        if not term_id:
            # Get current term
            from django.utils import timezone
            today = timezone.now().date()
            term = AcademicTerm.objects.filter(
                start_date__lte=today,
                end_date__gte=today
            ).first()

            if not term:
                return Response(
                    {'error': 'No current term found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            term_id = term.id

        cart, created = RegistrationCart.objects.get_or_create(
            student=student,
            term_id=term_id
        )

        serializer = self.get_serializer(cart)
        return Response(serializer.data)


class CartItemViewSet(BaseAcademicViewSet):
    """Enhanced CartItem viewset"""
    queryset = CartItem.objects.select_related(
        'cart__student__user',
        'course_section__course_offering__course__department'
    )
    serializer_class = CartItemSerializer
    permission_classes = [RegistrationPermission]
    filterset_fields = ['cart', 'course_section']
    search_fields = ['course_section__course_offering__course__code', 'course_section__course_offering__course__title']
    ordering_fields = ['added_date', 'created_at']


class RegistrationHoldViewSet(BaseAcademicViewSet):
    """Enhanced RegistrationHold viewset"""
    queryset = RegistrationHold.objects.select_related('student__user')
    serializer_class = RegistrationHoldSerializer
    permission_classes = [RegistrationPermission]
    filterset_fields = ['student', 'hold_type', 'is_active']
    search_fields = ['student__user__first_name', 'student__user__last_name', 'reason']
    ordering_fields = ['placed_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own holds
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


class RegistrationAppointmentViewSet(BaseAcademicViewSet):
    """Enhanced RegistrationAppointment viewset"""
    queryset = RegistrationAppointment.objects.select_related('student__user', 'academic_term')
    serializer_class = RegistrationAppointmentSerializer
    permission_classes = [RegistrationPermission]
    filterset_fields = ['student', 'academic_term', 'priority_group']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['start_time', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own appointments
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


# =====================================================================
# PHASE 5: STUDENT PROGRESS VIEWSETS
# =====================================================================

class StudentScheduleViewSet(StudentProgressActionMixin, BaseAcademicViewSet):
    """Enhanced StudentSchedule viewset"""
    queryset = StudentSchedule.objects.select_related('student__user', 'academic_term')
    serializer_class = StudentScheduleSerializer
    permission_classes = [TranscriptPermission]
    filterset_fields = ['student', 'academic_term']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['academic_term__start_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own schedules
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


class DegreeProgressViewSet(StudentProgressActionMixin, BaseAcademicViewSet):
    """Enhanced DegreeProgress viewset"""
    queryset = DegreeProgress.objects.select_related(
        'student__user',
        'program_version__program'
    )
    serializer_class = DegreeProgressSerializer
    permission_classes = [TranscriptPermission]
    filterset_fields = ['student', 'program_version']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['last_updated', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own progress
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


# =====================================================================
# PHASE 6: GRADING VIEWSETS
# =====================================================================

class GradeScaleViewSet(BaseAcademicViewSet):
    """Enhanced GradeScale viewset"""
    queryset = GradeScale.objects.all()
    serializer_class = GradeScaleSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['is_active', 'scale_type']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']


class GradeSchemeViewSet(BaseAcademicViewSet):
    """Enhanced GradeScheme viewset"""
    queryset = GradeScheme.objects.select_related('grade_scale')
    serializer_class = GradeSchemeSerializer
    permission_classes = [AcademicReadPermission]
    filterset_fields = ['grade_scale', 'is_passing']
    search_fields = ['grade', 'description']
    ordering_fields = ['grade_points', 'min_percentage', 'created_at']


class GradeSubmissionViewSet(GradeSubmissionQueryMixin, GradeActionMixin, BaseAcademicViewSet):
    """Enhanced GradeSubmission viewset with grade actions"""
    queryset = GradeSubmission.objects.all()
    serializer_class = GradeSubmissionSerializer
    permission_classes = [GradePermission]
    filterset_fields = ['section_enrollment', 'status']
    search_fields = [
        'student__user__first_name',
        'student__user__last_name',
        'section_enrollment__course_section__course_offering__course__code',
    ]
    ordering_fields = ['submitted_at', 'approved_at', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own grades
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(
                student=self.request.user.student_profile,
                status='approved'  # Students only see approved grades
            )

        # Faculty can see grades for their courses
        elif hasattr(self.request.user, 'faculty_profile'):
            faculty = self.request.user.faculty_profile
            queryset = queryset.filter(
                section__faculty_assignments__faculty=faculty
            )

        return queryset


class GradeChangeViewSet(BaseAcademicViewSet):
    """Enhanced GradeChange viewset"""
    queryset = GradeChange.objects.select_related(
        'grade_submission__student__user',
        'grade_submission__section__course',
        'old_grade',
        'new_grade',
        'requested_by',
        'approved_by'
    )
    serializer_class = GradeChangeSerializer
    permission_classes = [GradePermission]
    filterset_fields = ['grade_submission', 'status']
    search_fields = ['reason']
    ordering_fields = ['change_date', 'approved_date', 'created_at']


class AcademicStandingViewSet(BaseAcademicViewSet):
    """Enhanced AcademicStanding viewset"""
    queryset = AcademicStanding.objects.select_related('student__user', 'academic_term')
    serializer_class = AcademicStandingSerializer
    permission_classes = [TranscriptPermission]
    filterset_fields = ['student', 'academic_term', 'standing']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    ordering_fields = ['academic_term__start_date', 'created_at']

    def get_queryset(self):
        """Filter based on user role"""
        queryset = super().get_queryset()

        # Students can only see their own standing
        if hasattr(self.request.user, 'student_profile'):
            queryset = queryset.filter(student=self.request.user.student_profile)

        return queryset


# =====================================================================
# PHASE 7: MIGRATION & INTEGRATION VIEWSETS
# =====================================================================

class DataMigrationViewSet(BaseAcademicViewSet):
    """Enhanced DataMigration viewset"""
    queryset = DataMigration.objects.all()
    serializer_class = DataMigrationSerializer
    permission_classes = [IsAdminUser]
    filterset_fields = ['status', 'migration_type']
    search_fields = ['name', 'description']
    ordering_fields = ['started_at', 'completed_at', 'created_at']


class ExternalSystemViewSet(BaseAcademicViewSet):
    """Enhanced ExternalSystem viewset"""
    queryset = ExternalSystem.objects.all()
    serializer_class = ExternalSystemSerializer
    permission_classes = [IsAdminUser]
    filterset_fields = ['is_active', 'system_type']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'last_sync', 'created_at']


class SyncOperationViewSet(BaseAcademicViewSet):
    """Enhanced SyncOperation viewset"""
    queryset = SyncOperation.objects.select_related('external_system')
    serializer_class = SyncOperationSerializer
    permission_classes = [IsAdminUser]
    filterset_fields = ['external_system', 'status', 'sync_mode']
    search_fields = ['external_system__name']
    ordering_fields = ['started_at', 'completed_at', 'created_at']


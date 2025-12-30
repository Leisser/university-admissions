"""
ViewSet Mixins for Query Optimization and Custom Actions
"""
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Prefetch, Count, Sum, Avg, Q
from django.utils import timezone


# =====================================================================
# QUERY OPTIMIZATION MIXINS
# =====================================================================

class OptimizedQueryMixin:
    """
    Base mixin for query optimization
    Automatically applies select_related and prefetch_related
    """
    select_related_fields = []
    prefetch_related_fields = []
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Apply select_related for foreign keys
        if self.select_related_fields:
            queryset = queryset.select_related(*self.select_related_fields)
        
        # Apply prefetch_related for many-to-many and reverse foreign keys
        if self.prefetch_related_fields:
            queryset = queryset.prefetch_related(*self.prefetch_related_fields)
        
        return queryset


class SchoolQueryMixin(OptimizedQueryMixin):
    """Query optimization for School model"""
    select_related_fields = ['dean', 'university']
    prefetch_related_fields = ['departments']


class DepartmentQueryMixin(OptimizedQueryMixin):
    """Query optimization for Department model"""
    select_related_fields = ['school', 'chair']
    prefetch_related_fields = ['courses', 'appointments']


class CourseQueryMixin(OptimizedQueryMixin):
    """Query optimization for Course model"""
    select_related_fields = ['department', 'department__school']
    prefetch_related_fields = [
        'prerequisites',
        'corequisites',
        'restricted_to_majors',
        'learning_outcomes',
    ]


class CourseSectionQueryMixin(OptimizedQueryMixin):
    """Query optimization for CourseSection model"""
    select_related_fields = [
        'course',
        'course__department',
        'term',
        'offering',
    ]
    prefetch_related_fields = [
        'enrollments',
        'faculty_assignments',
        'meeting_patterns',
    ]


class GradeSubmissionQueryMixin(OptimizedQueryMixin):
    """Query optimization for GradeSubmission model"""
    select_related_fields = [
        'student',
        'student__user',
        'section',
        'section__course',
        'section__course__department',
        'grade_scheme',
        'submitted_by',
        'approved_by',
    ]


class RegistrationCartQueryMixin(OptimizedQueryMixin):
    """Query optimization for RegistrationCart model"""
    select_related_fields = ['student', 'student__user', 'academic_term']
    prefetch_related_fields = [
        Prefetch('items', queryset=None),  # Will be customized in viewset
    ]


class EnrollmentQueryMixin(OptimizedQueryMixin):
    """Query optimization for Enrollment models"""
    select_related_fields = [
        'student',
        'student__user',
        'course_section',
        'course_section__course_offering__course',
        'course_section__course_offering__course__department',
    ]


# =====================================================================
# CUSTOM ACTION MIXINS
# =====================================================================

class CourseActionMixin:
    """
    Custom actions for Course-related viewsets
    """
    
    @action(detail=True, methods=['get'])
    def prerequisites(self, request, pk=None):
        """Get all prerequisites for a course"""
        course = self.get_object()
        prerequisites = course.prerequisites.all()
        serializer = self.get_serializer(prerequisites, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def sections(self, request, pk=None):
        """Get all sections for a course"""
        course = self.get_object()
        term_id = request.query_params.get('term')
        
        sections = course.sections.all()
        if term_id:
            sections = sections.filter(term_id=term_id)
        
        # Use CourseSectionSerializer if available
        from academics.api.serializers_enhanced import CourseSectionSerializer
        serializer = CourseSectionSerializer(sections, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Check seat availability for course sections"""
        course = self.get_object()
        term_id = request.query_params.get('term')
        
        sections = course.sections.all()
        if term_id:
            sections = sections.filter(term_id=term_id)
        
        availability_data = []
        for section in sections:
            enrolled = section.enrollments.filter(status='enrolled').count()
            available = max(0, section.max_enrollment - enrolled)
            availability_data.append({
                'section_id': section.id,
                'section_number': section.section_number,
                'max_enrollment': section.max_enrollment,
                'enrolled': enrolled,
                'available': available,
                'is_full': enrolled >= section.max_enrollment,
            })
        
        return Response(availability_data)


class EnrollmentActionMixin:
    """
    Custom actions for Enrollment-related viewsets
    """
    
    @action(detail=True, methods=['post'])
    def enroll(self, request, pk=None):
        """Enroll a student in a section"""
        section = self.get_object()
        student = request.user.student_profile
        
        # Check if already enrolled
        from academics.models import SectionEnrollment
        if SectionEnrollment.objects.filter(student=student, section=section).exists():
            return Response(
                {'error': 'Already enrolled in this section'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check capacity
        enrolled_count = section.enrollments.filter(status='enrolled').count()
        if enrolled_count >= section.max_enrollment:
            return Response(
                {'error': 'Section is full'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create enrollment
        enrollment = SectionEnrollment.objects.create(
            student=student,
            section=section,
            status='enrolled',
            enrollment_date=timezone.now()
        )
        
        from academics.api.serializers_enhanced import SectionEnrollmentSerializer
        serializer = SectionEnrollmentSerializer(enrollment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def drop(self, request, pk=None):
        """Drop a student from a section"""
        section = self.get_object()
        student = request.user.student_profile

        from academics.models import SectionEnrollment
        try:
            enrollment = SectionEnrollment.objects.get(
                student=student,
                section=section,
                status='enrolled'
            )
        except SectionEnrollment.DoesNotExist:
            return Response(
                {'error': 'Not enrolled in this section'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update enrollment status
        enrollment.status = 'dropped'
        enrollment.drop_date = timezone.now()
        enrollment.save()

        return Response({'message': 'Successfully dropped from section'})


class GradeActionMixin:
    """
    Custom actions for Grade-related viewsets
    """

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit a grade for approval"""
        grade = self.get_object()

        if grade.status != 'draft':
            return Response(
                {'error': 'Only draft grades can be submitted'},
                status=status.HTTP_400_BAD_REQUEST
            )

        grade.status = 'submitted'
        grade.submitted_at = timezone.now()
        grade.submitted_by = request.user.faculty_profile
        grade.save()

        from academics.api.serializers_enhanced import GradeSubmissionSerializer
        serializer = GradeSubmissionSerializer(grade)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a submitted grade"""
        grade = self.get_object()

        if grade.status != 'submitted':
            return Response(
                {'error': 'Only submitted grades can be approved'},
                status=status.HTTP_400_BAD_REQUEST
            )

        grade.status = 'approved'
        grade.approved_at = timezone.now()
        grade.approved_by = request.user
        grade.save()

        from academics.api.serializers_enhanced import GradeSubmissionSerializer
        serializer = GradeSubmissionSerializer(grade)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a submitted grade"""
        grade = self.get_object()

        if grade.status != 'submitted':
            return Response(
                {'error': 'Only submitted grades can be rejected'},
                status=status.HTTP_400_BAD_REQUEST
            )

        grade.status = 'draft'
        grade.notes = request.data.get('rejection_reason', '')
        grade.save()

        from academics.api.serializers_enhanced import GradeSubmissionSerializer
        serializer = GradeSubmissionSerializer(grade)
        return Response(serializer.data)


class RegistrationActionMixin:
    """
    Custom actions for Registration-related viewsets
    """

    @action(detail=True, methods=['post'])
    def checkout(self, request, pk=None):
        """Complete registration from cart"""
        cart = self.get_object()

        if cart.student != request.user.student_profile:
            return Response(
                {'error': 'Cannot checkout another student\'s cart'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Validate all items can be enrolled
        from academics.models import SectionEnrollment
        errors = []

        for item in cart.items.all():
            section = item.section

            # Check if already enrolled
            if SectionEnrollment.objects.filter(
                student=cart.student,
                section=section
            ).exists():
                errors.append(f'Already enrolled in {section.course.code}')
                continue

            # Check capacity
            enrolled_count = section.enrollments.filter(status='enrolled').count()
            if enrolled_count >= section.max_enrollment:
                errors.append(f'Section {section.section_number} is full')

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        # Create enrollments
        enrollments = []
        for item in cart.items.all():
            enrollment = SectionEnrollment.objects.create(
                student=cart.student,
                section=item.section,
                status='enrolled',
                enrollment_date=timezone.now()
            )
            enrollments.append(enrollment)

        # Clear cart
        cart.items.all().delete()

        from academics.api.serializers_enhanced import SectionEnrollmentSerializer
        serializer = SectionEnrollmentSerializer(enrollments, many=True)
        return Response({
            'message': 'Registration completed successfully',
            'enrollments': serializer.data
        }, status=status.HTTP_201_CREATED)


class StudentProgressActionMixin:
    """
    Custom actions for Student Progress viewsets
    """

    @action(detail=False, methods=['get'])
    def my_progress(self, request):
        """Get current user's degree progress"""
        student = request.user.student_profile

        from academics.models import DegreeProgress
        progress = DegreeProgress.objects.filter(student=student).first()

        if not progress:
            return Response(
                {'error': 'No degree progress found'},
                status=status.HTTP_404_NOT_FOUND
            )

        from academics.api.serializers_enhanced import DegreeProgressSerializer
        serializer = DegreeProgressSerializer(progress)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my_transcript(self, request):
        """Get current user's transcript"""
        student = request.user.student_profile

        from academics.models import GradeSubmission
        grades = GradeSubmission.objects.filter(
            student=student,
            status='approved'
        ).select_related(
            'section__course__department',
            'section__term',
            'grade_scheme'
        ).order_by('section__term__start_date')

        from academics.api.serializers_enhanced import GradeSubmissionSerializer
        serializer = GradeSubmissionSerializer(grades, many=True)
        return Response(serializer.data)


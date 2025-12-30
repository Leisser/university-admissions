"""
GraphQL Queries for Academic Models
"""
import graphene
from graphene import relay
from django.db.models import Q

from academics.models import (
    School, Department, Faculty, Course, CourseSection,
    AcademicYear, AcademicTerm, RegistrationCart, SectionEnrollment,
    GradeSubmission, DegreeProgress, DegreeAudit, AcademicStanding,
    Waitlist, RegistrationHold, RegistrationAppointment, TransferCredit,
    IncompleteGrade, DegreeRequirement, AcademicEvent, FacultyAssignment,
)
from admissions.models import ApplicationNotification, EnrollmentNotification
from .graphql_types import (
    SchoolType, DepartmentType, FacultyType, CourseType, CourseSectionType,
    AcademicYearType, AcademicTermType, RegistrationCartType, SectionEnrollmentType,
    GradeSubmissionType, DegreeProgressType, DegreeAuditType,
    CoursePrerequisiteType, CourseLearningOutcomeType, ProgramVersionType,
    ConcentrationType, DegreeRequirementType, TransferCreditType,
    BuildingType, RoomType, MeetingPatternType, FacultyAssignmentType,
    WaitlistType, CartItemType, RegistrationHoldType, RegistrationAppointmentType,
    StudentScheduleType, GradeScaleType, GradeSchemeType, GradeChangeType,
    IncompleteGradeType, AcademicStandingType, DataMigrationType, ExternalSystemType, SyncOperationType,
    AcademicEventType, ApplicationNotificationType, EnrollmentNotificationType,
)


class Query(graphene.ObjectType):
    # =============================================================================
    # PHASE 1: ORGANIZATION QUERIES
    # =============================================================================

    # List queries
    all_schools = graphene.List(SchoolType)
    all_departments = graphene.List(DepartmentType)
    all_faculty = graphene.List(FacultyType)
    all_courses = graphene.List(CourseType)
    
    # Single Object Queries
    school = relay.Node.Field(SchoolType)
    department = relay.Node.Field(DepartmentType)
    faculty_member = relay.Node.Field(FacultyType)
    course = relay.Node.Field(CourseType)
    
    # Custom Queries
    search_courses = graphene.List(
        CourseType,
        query=graphene.String(required=True),
        department_code=graphene.String(),
        level=graphene.Int(),
        min_credits=graphene.Int(),
        max_credits=graphene.Int(),
    )
    
    courses_by_department = graphene.List(
        CourseType,
        department_id=graphene.UUID(required=True),
        is_active=graphene.Boolean(),
    )
    
    # =============================================================================
    # PHASE 2: CURRICULUM QUERIES
    # =============================================================================

    all_program_versions = graphene.List(ProgramVersionType)
    all_concentrations = graphene.List(ConcentrationType)
    all_degree_requirements = graphene.List(DegreeRequirementType)
    all_transfer_credits = graphene.List(TransferCreditType)
    all_degree_audits = graphene.List(DegreeAuditType)

    # =============================================================================
    # PHASE 3: CALENDAR QUERIES
    # =============================================================================

    all_academic_years = graphene.List(AcademicYearType)
    all_academic_terms = graphene.List(AcademicTermType)
    
    current_academic_year = graphene.Field(AcademicYearType)
    current_academic_term = graphene.Field(AcademicTermType)
    
    # =============================================================================
    # PHASE 4: SCHEDULING QUERIES
    # =============================================================================

    all_buildings = graphene.List(BuildingType)
    all_rooms = graphene.List(RoomType)
    all_course_sections = graphene.List(CourseSectionType)
    all_meeting_patterns = graphene.List(MeetingPatternType)
    
    course_section = relay.Node.Field(CourseSectionType)
    
    sections_by_course = graphene.List(
        CourseSectionType,
        course_id=graphene.UUID(required=True),
        term_id=graphene.UUID(),
        has_available_seats=graphene.Boolean(),
    )
    
    sections_by_term = graphene.List(
        CourseSectionType,
        term_id=graphene.UUID(),
        department_id=graphene.UUID(),
    )
    
    # =============================================================================
    # PHASE 5: REGISTRATION QUERIES
    # =============================================================================

    all_registration_carts = graphene.List(RegistrationCartType)
    all_section_enrollments = graphene.List(SectionEnrollmentType)
    all_waitlists = graphene.List(WaitlistType)
    
    my_registration_cart = graphene.Field(
        RegistrationCartType,
        term_id=graphene.UUID(),
    )
    
    my_enrollments = graphene.List(
        SectionEnrollmentType,
        term_id=graphene.UUID(),
        status=graphene.String(),
    )
    
    my_schedule = graphene.Field(
        StudentScheduleType,
        term_id=graphene.UUID(),
    )
    
    # =============================================================================
    # PHASE 6: GRADING QUERIES
    # =============================================================================

    all_grade_scales = graphene.List(GradeScaleType)
    all_grade_schemes = graphene.List(GradeSchemeType)
    all_grade_submissions = graphene.List(GradeSubmissionType)
    all_academic_standings = graphene.List(AcademicStandingType)
    
    my_grades = graphene.List(
        GradeSubmissionType,
        term_id=graphene.UUID(),
    )
    
    my_transcript = graphene.List(GradeSubmissionType)
    
    my_degree_progress = graphene.Field(
        DegreeProgressType,
        program_version_id=graphene.UUID(),
    )

    # =============================================================================
    # PHASE 7: STUDENT-SPECIFIC QUERIES (PRIORITY 1 & 2)
    # =============================================================================

    # Priority 1: Critical student queries
    my_academic_standing = graphene.Field(
        AcademicStandingType,
        term_id=graphene.UUID(),
    )

    my_registration_holds = graphene.List(RegistrationHoldType)

    my_waitlists = graphene.List(
        WaitlistType,
        term_id=graphene.UUID(),
        status=graphene.String(),
    )

    my_registration_appointment = graphene.Field(
        RegistrationAppointmentType,
        term_id=graphene.UUID(),
    )

    # Priority 2: Important student queries
    my_transfer_credits = graphene.List(TransferCreditType)

    my_degree_requirements = graphene.List(
        DegreeRequirementType,
        program_version_id=graphene.UUID(),
    )

    my_incomplete_grades = graphene.List(
        IncompleteGradeType,
        status=graphene.String(),
    )

    # =============================================================================
    # RESOLVER METHODS
    # =============================================================================

    # Phase 1 resolvers
    def resolve_all_schools(self, info):
        return School.objects.filter(is_active=True)

    def resolve_all_departments(self, info):
        return Department.objects.filter(is_active=True).select_related('school')

    def resolve_all_faculty(self, info):
        return Faculty.objects.filter(is_active=True).select_related('user')

    def resolve_all_courses(self, info):
        return Course.objects.filter(is_active=True).select_related('department')

    def resolve_all_academic_terms(self, info):
        """Get all academic terms"""
        return AcademicTerm.objects.filter(is_active=True).select_related('academic_year').order_by('-start_date')

    def resolve_search_courses(self, info, query, department_code=None, level=None, min_credits=None, max_credits=None):
        """Search courses by query string and filters"""
        qs = Course.objects.filter(is_active=True)

        # Text search
        qs = qs.filter(
            Q(code__icontains=query) |
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

        # Filters
        if department_code:
            qs = qs.filter(department__code=department_code)
        if level:
            qs = qs.filter(level=level)
        if min_credits:
            qs = qs.filter(credits__gte=min_credits)
        if max_credits:
            qs = qs.filter(credits__lte=max_credits)

        return qs.select_related('department', 'department__school')

    def resolve_courses_by_department(self, info, department_id, is_active=True):
        """Get all courses for a department"""
        qs = Course.objects.filter(department_id=department_id)
        if is_active is not None:
            qs = qs.filter(is_active=is_active)
        return qs.select_related('department')

    def resolve_current_academic_year(self, info):
        """Get the current academic year"""
        from django.utils import timezone
        today = timezone.now().date()
        return AcademicYear.objects.filter(
            start_date__lte=today,
            end_date__gte=today
        ).first()

    def resolve_current_academic_term(self, info):
        """Get the current academic term"""
        from django.utils import timezone
        today = timezone.now().date()
        return AcademicTerm.objects.filter(
            start_date__lte=today,
            end_date__gte=today
        ).select_related('academic_year').first()

    def resolve_sections_by_course(self, info, course_id, term_id=None, has_available_seats=None):
        """Get all sections for a course"""
        qs = CourseSection.objects.filter(course_id=course_id)

        if term_id:
            qs = qs.filter(term_id=term_id)

        if has_available_seats:
            # Filter sections with available seats
            from django.db.models import Count, F
            qs = qs.annotate(
                enrolled_count=Count('enrollments', filter=Q(enrollments__status='enrolled'))
            ).filter(enrolled_count__lt=F('max_enrollment'))

        return qs.select_related('course_offering__course', 'course_offering__academic_term', 'course_offering')

    def resolve_sections_by_term(self, info, term_id=None, department_id=None):
        """Get all sections for a term"""
        qs = CourseSection.objects.all()

        if term_id:
            qs = qs.filter(course_offering__academic_term_id=term_id)

        if department_id:
            qs = qs.filter(course_offering__course__department_id=department_id)

        return qs.select_related('course_offering', 'course_offering__course',
                                'course_offering__course__department',
                                'course_offering__academic_term')

    def resolve_my_registration_cart(self, info, term_id=None):
        """Get current user's registration cart"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return None

        student = user.student_profile

        if not term_id:
            # Get current term
            from django.utils import timezone
            today = timezone.now().date()
            term = AcademicTerm.objects.filter(
                start_date__lte=today,
                end_date__gte=today
            ).first()
            if not term:
                return None
            term_id = term.id

        cart, created = RegistrationCart.objects.get_or_create(
            student=student,
            academic_term_id=term_id
        )
        return cart

    def resolve_my_enrollments(self, info, term_id=None, status=None):
        """Get current user's enrollments"""
        user = info.context.user
        if not user.is_authenticated:
            return []

        # SectionEnrollment.student is a FK to User, not Student
        qs = SectionEnrollment.objects.filter(student=user)

        if term_id:
            qs = qs.filter(course_section__course_offering__academic_term_id=term_id)
        if status:
            qs = qs.filter(status=status)

        return qs.select_related(
            'course_section',
            'course_section__course_offering',
            'course_section__course_offering__course',
            'course_section__course_offering__academic_term'
        )

    def resolve_my_schedule(self, info, term_id=None):
        """Get current user's schedule"""
        user = info.context.user
        if not user.is_authenticated:
            return None

        if not term_id:
            # Get current term
            from django.utils import timezone
            today = timezone.now().date()
            term = AcademicTerm.objects.filter(
                start_date__lte=today,
                end_date__gte=today
            ).first()
            if not term:
                # If no current term, get the most recent term
                term = AcademicTerm.objects.filter(
                    is_active=True
                ).order_by('-start_date').first()
            if not term:
                return None
            term_id = term.id

        from academics.models import StudentSchedule
        # StudentSchedule.student is FK to User
        return StudentSchedule.objects.filter(
            student=user,
            academic_term_id=term_id
        ).select_related('academic_term').prefetch_related(
            'enrollments__course_section__course_offering__course',
            'enrollments__course_section__meeting_patterns'
        ).first()

    def resolve_my_grades(self, info, term_id=None):
        """Get current user's grades"""
        user = info.context.user
        if not user.is_authenticated:
            return []

        # GradeSubmission.section_enrollment.student is FK to User
        qs = GradeSubmission.objects.filter(
            section_enrollment__student=user,
            status='posted'  # Show posted grades
        )

        if term_id:
            qs = qs.filter(section_enrollment__course_section__course_offering__academic_term_id=term_id)

        return qs.select_related(
            'section_enrollment',
            'section_enrollment__course_section',
            'section_enrollment__course_section__course_offering',
            'section_enrollment__course_section__course_offering__course',
            'section_enrollment__course_section__course_offering__academic_term'
        )

    def resolve_my_transcript(self, info):
        """Get current user's complete transcript"""
        user = info.context.user
        if not user.is_authenticated:
            return []

        return GradeSubmission.objects.filter(
            section_enrollment__student=user,
            status='posted'
        ).select_related(
            'section_enrollment',
            'section_enrollment__course_section',
            'section_enrollment__course_section__course_offering',
            'section_enrollment__course_section__course_offering__course',
            'section_enrollment__course_section__course_offering__academic_term'
        ).order_by(
            'section_enrollment__course_section__course_offering__academic_term__start_date',
            'section_enrollment__course_section__course_offering__course__code'
        )

    def resolve_my_degree_progress(self, info, program_version_id=None):
        """Get current user's degree progress"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return None

        student = user.student_profile
        qs = DegreeProgress.objects.filter(student=student)

        if program_version_id:
            qs = qs.filter(program_version_id=program_version_id)

        return qs.select_related('program_version', 'program_version__program').first()

    # =============================================================================
    # PRIORITY 1 & 2 RESOLVERS
    # =============================================================================

    def resolve_my_academic_standing(self, info, term_id=None):
        """Get current user's academic standing"""
        user = info.context.user
        if not user.is_authenticated:
            return None

        qs = AcademicStanding.objects.filter(student=user, is_active=True)

        if term_id:
            qs = qs.filter(academic_term_id=term_id)
        else:
            # Get most recent standing
            qs = qs.order_by('-academic_term__start_date')

        return qs.select_related('academic_term', 'academic_term__academic_year').first()

    def resolve_my_registration_holds(self, info):
        """Get current user's active registration holds"""
        user = info.context.user
        if not user.is_authenticated:
            return []

        from django.utils import timezone
        today = timezone.now().date()

        return RegistrationHold.objects.filter(
            student=user,
            is_active=True,
            effective_date__lte=today
        ).filter(
            Q(expiration_date__isnull=True) | Q(expiration_date__gte=today)
        ).select_related('created_by', 'resolved_by').order_by('-severity', 'effective_date')

    def resolve_my_waitlists(self, info, term_id=None, status=None):
        """Get current user's waitlist entries"""
        user = info.context.user
        if not user.is_authenticated:
            return []

        qs = Waitlist.objects.filter(student=user)

        if term_id:
            qs = qs.filter(course_section__term_id=term_id)

        if status:
            qs = qs.filter(status=status)
        else:
            # Default to active waitlists
            qs = qs.filter(status='active', is_active=True)

        return qs.select_related(
            'course_section',
            'course_section__course',
            'course_section__term'
        ).order_by('course_section__term__start_date', 'position')

    def resolve_my_registration_appointment(self, info, term_id=None):
        """Get current user's registration appointment"""
        user = info.context.user
        if not user.is_authenticated:
            return None

        if not term_id:
            # Get current or next term
            from django.utils import timezone
            today = timezone.now().date()
            term = AcademicTerm.objects.filter(
                start_date__gte=today
            ).order_by('start_date').first()

            if not term:
                return None
            term_id = term.id

        return RegistrationAppointment.objects.filter(
            student=user,
            academic_term_id=term_id,
            is_active=True
        ).select_related('academic_term', 'academic_term__academic_year').first()

    def resolve_my_transfer_credits(self, info):
        """Get current user's transfer credits"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return []

        student = user.student_profile
        return TransferCredit.objects.filter(
            student=student
        ).select_related(
            'transfer_institution',
            'equivalent_course',
            'equivalent_course__department',
            'evaluated_by'
        ).order_by('-evaluation_date')

    def resolve_my_degree_requirements(self, info, program_version_id=None):
        """Get degree requirements for current user's program"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return []

        student = user.student_profile

        # Get student's program version
        if not program_version_id:
            # Try to get from degree progress
            progress = DegreeProgress.objects.filter(student=student).first()
            if not progress or not progress.program_version:
                return []
            program_version_id = progress.program_version.id

        return DegreeRequirement.objects.filter(
            program_version_id=program_version_id,
            is_active=True
        ).select_related('program_version', 'program_version__program').order_by(
            'requirement_type', 'category', 'sequence_number'
        )

    def resolve_my_incomplete_grades(self, info, status=None):
        """Get current user's incomplete grades"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return []

        student = user.student_profile
        qs = IncompleteGrade.objects.filter(
            grade_submission__student=student
        )

        if status:
            qs = qs.filter(status=status)
        else:
            # Default to active incompletes
            qs = qs.filter(status__in=['active', 'extended'])

        return qs.select_related(
            'grade_submission',
            'grade_submission__section',
            'grade_submission__section__course',
            'approved_by'
        ).order_by('original_deadline')

    # =============================================================================
    # FACULTY-SPECIFIC QUERIES (Faculty Portal)
    # =============================================================================

    my_teaching_assignments = graphene.List(
        FacultyAssignmentType,
        term_id=graphene.UUID(),
    )
    my_sections = graphene.List(
        CourseSectionType,
        term_id=graphene.UUID(),
    )
    section_roster = graphene.List(
        SectionEnrollmentType,
        section_id=graphene.UUID(required=True),
    )
    my_grade_submissions = graphene.List(
        GradeSubmissionType,
        section_id=graphene.UUID(),
        term_id=graphene.UUID(),
    )

    def resolve_my_teaching_assignments(self, info, term_id=None):
        """Get current faculty member's teaching assignments"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'faculty_profile'):
            return []

        faculty = user.faculty_profile
        qs = FacultyAssignment.objects.filter(faculty=faculty)

        if term_id:
            qs = qs.filter(course_section__course_offering__academic_term_id=term_id)

        return qs.select_related(
            'course_section',
            'course_section__course_offering',
            'course_section__course_offering__course',
            'course_section__course_offering__course__department',
            'course_section__course_offering__academic_term',
            'course_section__course_offering__academic_term__academic_year'
        ).prefetch_related(
            'course_section__meeting_patterns',
            'course_section__meeting_patterns__room',
            'course_section__enrollments'
        ).order_by('-course_section__course_offering__academic_term__start_date', 'course_section__course_offering__course__code')

    def resolve_my_sections(self, info, term_id=None):
        """Get course sections taught by current faculty member"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'faculty_profile'):
            return []

        faculty = user.faculty_profile
        qs = CourseSection.objects.filter(faculty_assignments__faculty=faculty)

        if term_id:
            qs = qs.filter(course_offering__academic_term_id=term_id)

        return qs.select_related(
            'course_offering',
            'course_offering__course',
            'course_offering__course__department',
            'course_offering__academic_term',
            'course_offering__academic_term__academic_year'
        ).prefetch_related(
            'meeting_patterns',
            'meeting_patterns__room',
            'enrollments',
            'enrollments__student',
            'enrollments__student__user'
        ).distinct().order_by('-course_offering__academic_term__start_date', 'course_offering__course__code')

    def resolve_section_roster(self, info, section_id):
        """Get students enrolled in a specific section"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'faculty_profile'):
            return []

        faculty = user.faculty_profile

        # Verify faculty teaches this section
        if not FacultyAssignment.objects.filter(
            faculty=faculty,
            section_id=section_id
        ).exists():
            return []

        return SectionEnrollment.objects.filter(
            section_id=section_id,
            status='ENROLLED'
        ).select_related(
            'student',
            'student__user',
            'section',
            'section__course'
        ).order_by('student__user__last_name', 'student__user__first_name')

    def resolve_my_grade_submissions(self, info, section_id=None, term_id=None):
        """Get grade submissions for sections taught by current faculty"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'faculty_profile'):
            return []

        faculty = user.faculty_profile
        qs = GradeSubmission.objects.filter(submitted_by=faculty)

        if section_id:
            qs = qs.filter(section_id=section_id)

        if term_id:
            qs = qs.filter(section__term_id=term_id)

        return qs.select_related(
            'student',
            'student__user',
            'section',
            'section__course',
            'grade_scheme',
            'grade_scheme__grade_scale'
        ).order_by('-submitted_at')

    # =============================================================================
    # PHASE 8: NOTIFICATIONS AND EVENTS
    # =============================================================================

    my_application_notifications = graphene.List(ApplicationNotificationType)
    my_enrollment_notifications = graphene.List(EnrollmentNotificationType)
    academic_events = graphene.List(
        AcademicEventType,
        term_id=graphene.UUID(),
        event_type=graphene.String(),
        start_date=graphene.Date(),
        end_date=graphene.Date(),
    )

    def resolve_my_application_notifications(self, info):
        """Get current user's application notifications"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'email'):
            return []

        return ApplicationNotification.objects.filter(
            recipient_email=user.email
        ).select_related('application').order_by('-created_at')[:50]

    def resolve_my_enrollment_notifications(self, info):
        """Get current user's enrollment notifications"""
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return []

        return EnrollmentNotification.objects.filter(
            enrollment__student=user.student_profile
        ).select_related('enrollment').order_by('-created_at')[:50]

    def resolve_academic_events(self, info, term_id=None, event_type=None, start_date=None, end_date=None):
        """Get academic events with optional filters"""
        qs = AcademicEvent.objects.filter(is_active=True, is_cancelled=False)

        if term_id:
            qs = qs.filter(academic_term_id=term_id)

        if event_type:
            qs = qs.filter(event_type=event_type)

        if start_date:
            qs = qs.filter(start_date__gte=start_date)

        if end_date:
            qs = qs.filter(start_date__lte=end_date)

        return qs.select_related('academic_term', 'organizer').order_by('start_date', 'start_time')


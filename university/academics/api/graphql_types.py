"""
GraphQL Types for Academic Models - Simplified version without filters
"""
import graphene
from graphene_django import DjangoObjectType
from graphene import relay
from django.contrib.auth import get_user_model
from django.db import models

from academics.models import (
    School, Department, Faculty, Course, CourseSection,
    AcademicYear, AcademicTerm, RegistrationCart, SectionEnrollment,
    GradeSubmission, DegreeProgress, DegreeAudit, ProgramVersion,
    Concentration, DegreeRequirement, TransferCredit, Building, Room,
    MeetingPattern, FacultyAssignment, Waitlist, CartItem,
    RegistrationHold, RegistrationAppointment, StudentSchedule,
    GradeScale, GradeScheme, GradeChange, IncompleteGrade, AcademicStanding,
    DataMigration, ExternalSystem, SyncOperation, CoursePrerequisite,
    CourseLearningOutcome, FacultyAppointment, ResearchGroup, RegistrationPeriod,
    AcademicEvent,
)
from admissions.models import ApplicationNotification, EnrollmentNotification, Program, Student

User = get_user_model()


class UserType(DjangoObjectType):
    """GraphQL type for User model"""
    first_name = graphene.String()
    last_name = graphene.String()
    middle_name = graphene.String()
    phone_number = graphene.String()
    # CamelCase aliases for frontend compatibility
    firstName = graphene.String()
    lastName = graphene.String()
    middleName = graphene.String()
    phoneNumber = graphene.String()

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'middle_name', 'phone_number']

    def resolve_first_name(self, info):
        """Return first_name with proper casing"""
        return self.first_name

    def resolve_last_name(self, info):
        """Return last_name with proper casing"""
        return self.last_name

    def resolve_middle_name(self, info):
        """Return middle_name"""
        return self.middle_name

    def resolve_phone_number(self, info):
        """Return phone_number"""
        return self.phone_number

    # CamelCase resolvers
    def resolve_firstName(self, info):
        """Return firstName (camelCase alias)"""
        return self.first_name

    def resolve_lastName(self, info):
        """Return lastName (camelCase alias)"""
        return self.last_name

    def resolve_middleName(self, info):
        """Return middleName (camelCase alias)"""
        return self.middle_name

    def resolve_phoneNumber(self, info):
        """Return phoneNumber (camelCase alias)"""
        return self.phone_number


class StudentType(DjangoObjectType):
    """GraphQL type for Student model"""
    student_id = graphene.String()
    user = graphene.Field(UserType)

    class Meta:
        model = Student
        fields = ['id', 'student_id', 'admission_number', 'current_year', 'current_semester', 'status']

    def resolve_student_id(self, info):
        """Return student_id"""
        return self.student_id

    def resolve_user(self, info):
        """Return associated user"""
        return self.user


class SchoolType(DjangoObjectType):
    class Meta:
        model = School
        fields = "__all__"


class DepartmentType(DjangoObjectType):
    class Meta:
        model = Department
        fields = "__all__"


class FacultyType(DjangoObjectType):
    user = graphene.Field(UserType)

    class Meta:
        model = Faculty
        fields = "__all__"

    def resolve_user(self, info):
        """Return the associated user"""
        return self.user


class FacultyAppointmentType(DjangoObjectType):
    class Meta:
        model = FacultyAppointment
        fields = "__all__"


class ResearchGroupType(DjangoObjectType):
    class Meta:
        model = ResearchGroup
        fields = "__all__"


class CourseType(DjangoObjectType):
    class Meta:
        model = Course
        fields = "__all__"


class CoursePrerequisiteType(DjangoObjectType):
    class Meta:
        model = CoursePrerequisite
        fields = "__all__"


class CourseLearningOutcomeType(DjangoObjectType):
    class Meta:
        model = CourseLearningOutcome
        fields = "__all__"


class ProgramType(DjangoObjectType):
    """GraphQL type for Program model from admissions"""
    degree = graphene.String()

    class Meta:
        model = Program
        fields = ['id', 'name', 'code', 'degree_type', 'study_mode', 'duration_years', 'description']

    def resolve_degree(self, info):
        """Map degree_type to degree for frontend compatibility"""
        return self.degree_type


class ProgramVersionType(DjangoObjectType):
    program = graphene.Field(ProgramType)
    progress = graphene.List(lambda: DegreeProgressType)

    class Meta:
        model = ProgramVersion
        fields = "__all__"

    def resolve_program(self, info):
        """Return the associated program"""
        return self.program

    def resolve_progress(self, info):
        """Return all degree progress records for this program version"""
        return self.student_progress.all()


class ConcentrationType(DjangoObjectType):
    class Meta:
        model = Concentration
        fields = "__all__"


class DegreeRequirementType(DjangoObjectType):
    class Meta:
        model = DegreeRequirement
        fields = "__all__"


class TransferCreditType(DjangoObjectType):
    class Meta:
        model = TransferCredit
        fields = "__all__"


class DegreeAuditType(DjangoObjectType):
    class Meta:
        model = DegreeAudit
        fields = "__all__"


class AcademicYearType(DjangoObjectType):
    start_year = graphene.Int()
    end_year = graphene.Int()

    class Meta:
        model = AcademicYear
        fields = "__all__"

    def resolve_start_year(self, info):
        """Extract year from start_date"""
        return self.start_date.year if self.start_date else None

    def resolve_end_year(self, info):
        """Extract year from end_date"""
        return self.end_date.year if self.end_date else None


class AcademicTermType(DjangoObjectType):
    class Meta:
        model = AcademicTerm
        fields = "__all__"


class RegistrationPeriodType(DjangoObjectType):
    class Meta:
        model = RegistrationPeriod
        fields = "__all__"


class BuildingType(DjangoObjectType):
    class Meta:
        model = Building
        fields = "__all__"


class RoomType(DjangoObjectType):
    class Meta:
        model = Room
        fields = "__all__"


class RoomAssignmentType(graphene.ObjectType):
    """Virtual type for room assignment compatibility"""
    id = graphene.UUID()
    room = graphene.Field(RoomType)


class EnrollmentCapacityType(graphene.ObjectType):
    """Virtual type for enrollment capacity"""
    max_enrollment = graphene.Int()
    current_enrollment = graphene.Int()
    available_seats = graphene.Int()
    waitlist_count = graphene.Int()


class CourseSectionType(DjangoObjectType):
    course = graphene.Field('academics.api.graphql_types.CourseType')
    term = graphene.Field('academics.api.graphql_types.AcademicTermType')
    section_number = graphene.String()
    instructor = graphene.Field('academics.api.graphql_types.FacultyType')
    enrollment_capacity = graphene.Field(EnrollmentCapacityType)
    enrollment_count = graphene.Int()
    waitlist_count = graphene.Int()

    class Meta:
        model = CourseSection
        fields = "__all__"

    def resolve_course(self, info):
        """Get course from course_offering"""
        return self.course_offering.course if self.course_offering else None

    def resolve_term(self, info):
        """Get term from course_offering"""
        return self.course_offering.academic_term if self.course_offering else None

    def resolve_section_number(self, info):
        """Return section_number field"""
        return self.section_number

    def resolve_instructor(self, info):
        """Get primary instructor from faculty assignments"""
        primary_assignment = self.faculty_assignments.filter(role='primary').first()
        return primary_assignment.faculty if primary_assignment else None

    def resolve_enrollment_count(self, info):
        """Return enrolled_count as enrollmentCount for frontend compatibility"""
        return self.enrolled_count if hasattr(self, 'enrolled_count') else 0

    def resolve_waitlist_count(self, info):
        """Return waitlist count"""
        return self.waitlist_count if hasattr(self, 'waitlist_count') else 0

    def resolve_enrollment_capacity(self, info):
        """Create enrollment capacity object from section fields"""
        class Capacity:
            def __init__(self, max_enrollment, current_enrollment, available_seats, waitlist_count):
                self.max_enrollment = max_enrollment
                self.current_enrollment = current_enrollment
                self.available_seats = available_seats
                self.waitlist_count = waitlist_count

        return Capacity(
            max_enrollment=self.capacity,
            current_enrollment=self.enrolled_count,
            available_seats=self.seats_available,
            waitlist_count=self.waitlist_count
        )


class MeetingPatternType(DjangoObjectType):
    day_of_week = graphene.String()
    room_assignment = graphene.Field('academics.api.graphql_types.RoomAssignmentType')

    class Meta:
        model = MeetingPattern
        fields = "__all__"

    def resolve_day_of_week(self, info):
        """Map days_of_week to dayOfWeek for frontend compatibility"""
        return self.days_of_week

    def resolve_room_assignment(self, info):
        """Create a virtual room assignment object"""
        if self.room:
            # Return a simple object with room field
            class RoomAssignment:
                def __init__(self, room):
                    self.room = room
            return RoomAssignment(self.room)
        return None


class FacultyAssignmentType(DjangoObjectType):
    section = graphene.Field('academics.api.graphql_types.CourseSectionType')
    is_primary = graphene.Boolean()

    class Meta:
        model = FacultyAssignment
        fields = "__all__"

    def resolve_section(self, info):
        """Map course_section to section for frontend compatibility"""
        return self.course_section

    def resolve_is_primary(self, info):
        """Check if this is a primary instructor assignment"""
        return self.role == 'primary'


class SectionEnrollmentType(DjangoObjectType):
    section = graphene.Field('academics.api.graphql_types.CourseSectionType')
    student = graphene.Field(StudentType)
    grade = graphene.String()
    grade_points = graphene.Float()
    earned_credits = graphene.Float()
    enrollment_date = graphene.DateTime()

    class Meta:
        model = SectionEnrollment
        fields = "__all__"

    def resolve_section(self, info):
        """Map course_section to section for frontend compatibility"""
        return self.course_section

    def resolve_student(self, info):
        """Return the student"""
        return self.student

    def resolve_enrollment_date(self, info):
        """Return enrollment_date"""
        return self.enrollment_date

    def resolve_grade(self, info):
        """Get grade from latest grade submission"""
        grade_submission = self.grade_submissions.filter(status='posted').order_by('-submitted_date').first()
        return grade_submission.grade if grade_submission else None

    def resolve_grade_points(self, info):
        """Get grade points from latest grade submission"""
        grade_submission = self.grade_submissions.filter(status='posted').order_by('-submitted_date').first()
        return float(grade_submission.grade_points) if grade_submission and grade_submission.grade_points else None

    def resolve_earned_credits(self, info):
        """Get earned credits from latest grade submission"""
        grade_submission = self.grade_submissions.filter(status='posted').order_by('-submitted_date').first()
        # For earned credits, use the enrollment's credits if no specific earned_credits in grade submission
        if grade_submission:
            return float(self.credits) if self.credits else None
        return None


class WaitlistType(DjangoObjectType):
    class Meta:
        model = Waitlist
        fields = "__all__"


class RegistrationCartType(DjangoObjectType):
    term = graphene.Field('academics.api.graphql_types.AcademicTermType')
    status = graphene.String()

    class Meta:
        model = RegistrationCart
        fields = "__all__"

    def resolve_term(self, info):
        """Map academic_term to term for frontend compatibility"""
        return self.academic_term

    def resolve_status(self, info):
        """Return active status as string"""
        return 'active' if self.is_active else 'inactive'


class CartItemType(DjangoObjectType):
    section = graphene.Field('academics.api.graphql_types.CourseSectionType')
    added_at = graphene.DateTime()

    class Meta:
        model = CartItem
        fields = "__all__"

    def resolve_section(self, info):
        """Map course_section to section for frontend compatibility"""
        return self.course_section

    def resolve_added_at(self, info):
        """Map added_date to addedAt for frontend compatibility"""
        return self.added_date


class RegistrationHoldType(DjangoObjectType):
    placed_by = graphene.Field('academics.api.graphql_types.UserType')
    placed_date = graphene.DateTime()
    resolution_steps = graphene.String()
    contact_info = graphene.String()

    class Meta:
        model = RegistrationHold
        fields = "__all__"

    def resolve_placed_by(self, info):
        """Map created_by to placedBy for frontend compatibility"""
        return self.created_by

    def resolve_placed_date(self, info):
        """Map created_at to placedDate for frontend compatibility"""
        return self.created_at

    def resolve_resolution_steps(self, info):
        """Provide resolution steps based on hold type"""
        # This could be enhanced to return actual steps from a database
        return f"Contact {self.contact_office or 'the registrar'} to resolve this hold."

    def resolve_contact_info(self, info):
        """Combine contact information into a single string"""
        parts = []
        if self.contact_office:
            parts.append(self.contact_office)
        if self.contact_phone:
            parts.append(f"Phone: {self.contact_phone}")
        if self.contact_email:
            parts.append(f"Email: {self.contact_email}")
        return " | ".join(parts) if parts else "Contact the registrar's office"


class RegistrationAppointmentType(DjangoObjectType):
    class Meta:
        model = RegistrationAppointment
        fields = "__all__"


class StudentScheduleType(DjangoObjectType):
    enrollments = graphene.List('academics.api.graphql_types.SectionEnrollmentType')
    term = graphene.Field('academics.api.graphql_types.AcademicTermType')

    class Meta:
        model = StudentSchedule
        fields = "__all__"

    def resolve_enrollments(self, info):
        """Get enrollments for this schedule's term"""
        return self.student.section_enrollments.filter(
            course_section__course_offering__academic_term=self.academic_term
        )

    def resolve_term(self, info):
        """Map academic_term to term for frontend compatibility"""
        return self.academic_term


class DegreeProgressType(DjangoObjectType):
    total_credits_in_progress = graphene.Float()
    total_credits_remaining = graphene.Float()
    percent_complete = graphene.Float()
    requirements_met = graphene.Int()
    requirements_in_progress = graphene.Int()
    requirements_remaining = graphene.Int()
    projected_graduation_date = graphene.Date()
    is_on_track = graphene.Boolean()
    last_updated = graphene.DateTime()

    class Meta:
        model = DegreeProgress
        fields = "__all__"

    def resolve_total_credits_in_progress(self, info):
        """Calculate credits in progress"""
        # Get enrollments that are in progress (not yet graded)
        in_progress = self.student.section_enrollments.filter(
            status='enrolled',
            grade_submissions__isnull=True
        ).aggregate(total=models.Sum('credits'))
        return float(in_progress['total']) if in_progress['total'] else 0.0

    def resolve_total_credits_remaining(self, info):
        """Map credits_remaining to totalCreditsRemaining"""
        return float(self.credits_remaining) if self.credits_remaining else 0.0

    def resolve_percent_complete(self, info):
        """Map percent_complete to percentComplete"""
        return float(self.percent_complete) if self.percent_complete else 0.0

    def resolve_requirements_met(self, info):
        """Count requirements met"""
        return self.requirements_completed if hasattr(self, 'requirements_completed') else 0

    def resolve_requirements_in_progress(self, info):
        """Count requirements in progress"""
        return self.requirements_in_progress_count if hasattr(self, 'requirements_in_progress_count') else 0

    def resolve_requirements_remaining(self, info):
        """Count requirements remaining"""
        return self.requirements_remaining_count if hasattr(self, 'requirements_remaining_count') else 0

    def resolve_projected_graduation_date(self, info):
        """Map projected_completion_date to projectedGraduationDate"""
        return self.projected_completion_date if hasattr(self, 'projected_completion_date') else None

    def resolve_is_on_track(self, info):
        """Return is_on_track status"""
        return self.is_on_track

    def resolve_last_updated(self, info):
        """Map last_calculated to lastUpdated"""
        return self.last_calculated


class GradeScaleType(DjangoObjectType):
    class Meta:
        model = GradeScale
        fields = "__all__"


class GradeSchemeType(DjangoObjectType):
    class Meta:
        model = GradeScheme
        fields = "__all__"


class GradeSubmissionType(DjangoObjectType):
    enrollment = graphene.Field('academics.api.graphql_types.SectionEnrollmentType')
    submitted_at = graphene.DateTime()
    submitted_by = graphene.Field(UserType)
    earned_credits = graphene.Float()

    class Meta:
        model = GradeSubmission
        fields = "__all__"

    def resolve_enrollment(self, info):
        """Map section_enrollment to enrollment for frontend compatibility"""
        return self.section_enrollment

    def resolve_submitted_at(self, info):
        """Map submitted_date to submittedAt for frontend compatibility"""
        return self.submitted_date

    def resolve_submitted_by(self, info):
        """Return the user who submitted the grade"""
        return self.submitted_by

    def resolve_earned_credits(self, info):
        """Get earned credits from the enrollment"""
        if self.section_enrollment:
            return float(self.section_enrollment.credits) if self.section_enrollment.credits else None
        return None


class GradeChangeType(DjangoObjectType):
    class Meta:
        model = GradeChange
        fields = "__all__"


class IncompleteGradeType(DjangoObjectType):
    class Meta:
        model = IncompleteGrade
        fields = "__all__"


class AcademicStandingType(DjangoObjectType):
    credits_attempted = graphene.Decimal()
    credits_earned = graphene.Decimal()
    expiration_date = graphene.Date()

    class Meta:
        model = AcademicStanding
        fields = "__all__"

    def resolve_credits_attempted(self, info):
        """Map term_credits_attempted to creditsAttempted for frontend compatibility"""
        return self.term_credits_attempted

    def resolve_credits_earned(self, info):
        """Map term_credits_earned to creditsEarned for frontend compatibility"""
        return self.term_credits_earned

    def resolve_expiration_date(self, info):
        """Provide expiration date (not in model, return None)"""
        return None


class DataMigrationType(DjangoObjectType):
    class Meta:
        model = DataMigration
        fields = "__all__"


class ExternalSystemType(DjangoObjectType):
    class Meta:
        model = ExternalSystem
        fields = "__all__"


class SyncOperationType(DjangoObjectType):
    class Meta:
        model = SyncOperation
        fields = "__all__"


class AcademicEventType(DjangoObjectType):
    is_all_day = graphene.Boolean()
    is_recurring = graphene.Boolean()
    recurrence_pattern = graphene.String()
    target_audience = graphene.String()
    registration_required = graphene.Boolean()
    registration_deadline = graphene.Date()
    max_participants = graphene.Int()
    current_participants = graphene.Int()

    class Meta:
        model = AcademicEvent
        fields = "__all__"

    def resolve_is_all_day(self, info):
        """Check if event is all day (no start/end time)"""
        return self.start_time is None and self.end_time is None

    def resolve_is_recurring(self, info):
        """Events are not recurring in current model"""
        return False

    def resolve_recurrence_pattern(self, info):
        """No recurrence pattern in current model"""
        return None

    def resolve_target_audience(self, info):
        """Determine target audience based on visibility flags"""
        audiences = []
        if self.show_to_students:
            audiences.append('students')
        if self.show_to_faculty:
            audiences.append('faculty')
        if self.show_to_staff:
            audiences.append('staff')
        if self.show_to_public:
            audiences.append('public')
        return ', '.join(audiences) if audiences else 'all'

    def resolve_registration_required(self, info):
        """Map requires_registration to registrationRequired"""
        return self.requires_registration

    def resolve_registration_deadline(self, info):
        """Use start_date as registration deadline if registration required"""
        return self.start_date if self.requires_registration else None

    def resolve_max_participants(self, info):
        """Map max_attendees to maxParticipants"""
        return self.max_attendees

    def resolve_current_participants(self, info):
        """Current participants - not tracked in current model"""
        return 0


class ApplicationNotificationType(DjangoObjectType):
    class Meta:
        model = ApplicationNotification
        fields = "__all__"


class EnrollmentNotificationType(DjangoObjectType):
    class Meta:
        model = EnrollmentNotification
        fields = "__all__"

"""
Comprehensive API ViewSets for All Academic Models
"""
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated

from academics.models import *
from .serializers import *


class BaseAcademicViewSet(viewsets.ModelViewSet):
    """Base viewset with common configuration"""
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    ordering = ['-created_at']


# =====================================================================
# PHASE 1: ACADEMIC STRUCTURE FOUNDATION
# =====================================================================

# Organization
class SchoolViewSet(BaseAcademicViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    search_fields = ['name', 'code']


class DepartmentViewSet(BaseAcademicViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    search_fields = ['name', 'code']


class FacultyRankViewSet(BaseAcademicViewSet):
    queryset = FacultyRank.objects.all()
    serializer_class = FacultyRankSerializer
    search_fields = ['name']


class FacultyViewSet(BaseAcademicViewSet):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    search_fields = ['user__first_name', 'user__last_name', 'user__email']


class FacultyAppointmentViewSet(BaseAcademicViewSet):
    queryset = FacultyAppointment.objects.all()
    serializer_class = FacultyAppointmentSerializer


class DepartmentLeadershipViewSet(BaseAcademicViewSet):
    queryset = DepartmentLeadership.objects.all()
    serializer_class = DepartmentLeadershipSerializer


class ResearchGroupViewSet(BaseAcademicViewSet):
    queryset = ResearchGroup.objects.all()
    serializer_class = ResearchGroupSerializer
    search_fields = ['name']


# Courses
class CourseViewSet(BaseAcademicViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    search_fields = ['code', 'title']


class PrerequisiteRuleViewSet(BaseAcademicViewSet):
    queryset = PrerequisiteRule.objects.all()
    serializer_class = PrerequisiteRuleSerializer


class CoursePrerequisiteGroupViewSet(BaseAcademicViewSet):
    queryset = CoursePrerequisiteGroup.objects.all()
    serializer_class = CoursePrerequisiteGroupSerializer


class CoursePrerequisiteItemViewSet(BaseAcademicViewSet):
    queryset = CoursePrerequisiteItem.objects.all()
    serializer_class = CoursePrerequisiteItemSerializer


class CoursePrerequisiteViewSet(BaseAcademicViewSet):
    queryset = CoursePrerequisite.objects.all()
    serializer_class = CoursePrerequisiteSerializer


class CorequisiteViewSet(BaseAcademicViewSet):
    queryset = Corequisite.objects.all()
    serializer_class = CorequisiteSerializer


class CourseEquivalencyViewSet(BaseAcademicViewSet):
    queryset = CourseEquivalency.objects.all()
    serializer_class = CourseEquivalencySerializer


class CourseCrossListingViewSet(BaseAcademicViewSet):
    queryset = CourseCrossListing.objects.all()
    serializer_class = CourseCrossListingSerializer


# Course Enhancements
class CourseLearningOutcomeViewSet(BaseAcademicViewSet):
    queryset = CourseLearningOutcome.objects.all()
    serializer_class = CourseLearningOutcomeSerializer


class CourseMaterialViewSet(BaseAcademicViewSet):
    queryset = CourseMaterial.objects.all()
    serializer_class = CourseMaterialSerializer


class PlacementTestViewSet(BaseAcademicViewSet):
    queryset = PlacementTest.objects.all()
    serializer_class = PlacementTestSerializer


class PrerequisiteWaiverViewSet(BaseAcademicViewSet):
    queryset = PrerequisiteWaiver.objects.all()
    serializer_class = PrerequisiteWaiverSerializer


class PrerequisiteCheckViewSet(BaseAcademicViewSet):
    queryset = PrerequisiteCheck.objects.all()
    serializer_class = PrerequisiteCheckSerializer


class OfficeHoursViewSet(BaseAcademicViewSet):
    queryset = OfficeHours.objects.all()
    serializer_class = OfficeHoursSerializer


# =====================================================================
# PHASE 2: CURRICULUM MANAGEMENT
# =====================================================================

# Curriculum
class ProgramVersionViewSet(BaseAcademicViewSet):
    queryset = ProgramVersion.objects.all()
    serializer_class = ProgramVersionSerializer


class ConcentrationViewSet(BaseAcademicViewSet):
    queryset = Concentration.objects.all()
    serializer_class = ConcentrationSerializer
    search_fields = ['name']


class ProgramConcentrationViewSet(BaseAcademicViewSet):
    queryset = ProgramConcentration.objects.all()
    serializer_class = ProgramConcentrationSerializer


class AcademicPlanViewSet(BaseAcademicViewSet):
    queryset = AcademicPlan.objects.all()
    serializer_class = AcademicPlanSerializer


class PlanCourseViewSet(BaseAcademicViewSet):
    queryset = PlanCourse.objects.all()
    serializer_class = PlanCourseSerializer


# Requirements
class RequirementCategoryViewSet(BaseAcademicViewSet):
    queryset = RequirementCategory.objects.all()
    serializer_class = RequirementCategorySerializer


class DegreeRequirementViewSet(BaseAcademicViewSet):
    queryset = DegreeRequirement.objects.all()
    serializer_class = DegreeRequirementSerializer


class CourseRequirementViewSet(BaseAcademicViewSet):
    queryset = CourseRequirement.objects.all()
    serializer_class = CourseRequirementSerializer


class CreditRequirementViewSet(BaseAcademicViewSet):
    queryset = CreditRequirement.objects.all()
    serializer_class = CreditRequirementSerializer


class GPARequirementViewSet(BaseAcademicViewSet):
    queryset = GPARequirement.objects.all()
    serializer_class = GPARequirementSerializer


class SpecialRequirementViewSet(BaseAcademicViewSet):
    queryset = SpecialRequirement.objects.all()
    serializer_class = SpecialRequirementSerializer


# Transfer & Audit
class TransferInstitutionViewSet(BaseAcademicViewSet):
    queryset = TransferInstitution.objects.all()
    serializer_class = TransferInstitutionSerializer
    search_fields = ['name']


class CourseArticulationViewSet(BaseAcademicViewSet):
    queryset = CourseArticulation.objects.all()
    serializer_class = CourseArticulationSerializer


class TransferCreditViewSet(BaseAcademicViewSet):
    queryset = TransferCredit.objects.all()
    serializer_class = TransferCreditSerializer


class DegreeAuditViewSet(BaseAcademicViewSet):
    queryset = DegreeAudit.objects.all()
    serializer_class = DegreeAuditSerializer


class AuditRequirementStatusViewSet(BaseAcademicViewSet):
    queryset = AuditRequirementStatus.objects.all()
    serializer_class = AuditRequirementStatusSerializer


class WhatIfAnalysisViewSet(BaseAcademicViewSet):
    queryset = WhatIfAnalysis.objects.all()
    serializer_class = WhatIfAnalysisSerializer


# =====================================================================
# PHASE 3: ACADEMIC CALENDAR & TERMS
# =====================================================================

class AcademicYearViewSet(BaseAcademicViewSet):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer


class AcademicTermViewSet(BaseAcademicViewSet):
    queryset = AcademicTerm.objects.all()
    serializer_class = AcademicTermSerializer


class AcademicCalendarViewSet(BaseAcademicViewSet):
    queryset = AcademicCalendar.objects.all()
    serializer_class = AcademicCalendarSerializer


class HolidayViewSet(BaseAcademicViewSet):
    queryset = Holiday.objects.all()
    serializer_class = HolidaySerializer


class ImportantDateViewSet(BaseAcademicViewSet):
    queryset = ImportantDate.objects.all()
    serializer_class = ImportantDateSerializer


class RegistrationPeriodViewSet(BaseAcademicViewSet):
    queryset = RegistrationPeriod.objects.all()
    serializer_class = RegistrationPeriodSerializer


class AddDropPeriodViewSet(BaseAcademicViewSet):
    queryset = AddDropPeriod.objects.all()
    serializer_class = AddDropPeriodSerializer


class WithdrawalPeriodViewSet(BaseAcademicViewSet):
    queryset = WithdrawalPeriod.objects.all()
    serializer_class = WithdrawalPeriodSerializer


class ExamPeriodViewSet(BaseAcademicViewSet):
    queryset = ExamPeriod.objects.all()
    serializer_class = ExamPeriodSerializer


class GradingPeriodViewSet(BaseAcademicViewSet):
    queryset = GradingPeriod.objects.all()
    serializer_class = GradingPeriodSerializer


class EnrollmentWindowViewSet(BaseAcademicViewSet):
    queryset = EnrollmentWindow.objects.all()
    serializer_class = EnrollmentWindowSerializer


class AcademicEventViewSet(BaseAcademicViewSet):
    queryset = AcademicEvent.objects.all()
    serializer_class = AcademicEventSerializer


# =====================================================================
# PHASE 4: COURSE OFFERING & SCHEDULING
# =====================================================================

# Facilities
class BuildingViewSet(BaseAcademicViewSet):
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer
    search_fields = ['name', 'code']


class RoomViewSet(BaseAcademicViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    search_fields = ['room_number']


class TimeBlockViewSet(BaseAcademicViewSet):
    queryset = TimeBlock.objects.all()
    serializer_class = TimeBlockSerializer


# Course Offerings
class CourseOfferingViewSet(BaseAcademicViewSet):
    queryset = CourseOffering.objects.all()
    serializer_class = CourseOfferingSerializer


class CourseSectionViewSet(BaseAcademicViewSet):
    queryset = CourseSection.objects.all()
    serializer_class = CourseSectionSerializer


# Scheduling
class MeetingPatternViewSet(BaseAcademicViewSet):
    queryset = MeetingPattern.objects.all()
    serializer_class = MeetingPatternSerializer


class FacultyAssignmentViewSet(BaseAcademicViewSet):
    queryset = FacultyAssignment.objects.all()
    serializer_class = FacultyAssignmentSerializer


class RoomAssignmentViewSet(BaseAcademicViewSet):
    queryset = RoomAssignment.objects.all()
    serializer_class = RoomAssignmentSerializer


class SpecialScheduleViewSet(BaseAcademicViewSet):
    queryset = SpecialSchedule.objects.all()
    serializer_class = SpecialScheduleSerializer


# Enrollment
class SectionEnrollmentViewSet(BaseAcademicViewSet):
    queryset = SectionEnrollment.objects.all()
    serializer_class = SectionEnrollmentSerializer


class WaitlistViewSet(BaseAcademicViewSet):
    queryset = Waitlist.objects.all()
    serializer_class = WaitlistSerializer


class EnrollmentCapacityViewSet(BaseAcademicViewSet):
    queryset = EnrollmentCapacity.objects.all()
    serializer_class = EnrollmentCapacitySerializer


class ScheduleConflictViewSet(BaseAcademicViewSet):
    queryset = ScheduleConflict.objects.all()
    serializer_class = ScheduleConflictSerializer


# =====================================================================
# PHASE 5: STUDENT COURSE REGISTRATION
# =====================================================================

# Registration
class RegistrationCartViewSet(BaseAcademicViewSet):
    queryset = RegistrationCart.objects.all()
    serializer_class = RegistrationCartSerializer


class CartItemViewSet(BaseAcademicViewSet):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer


class RegistrationHoldViewSet(BaseAcademicViewSet):
    queryset = RegistrationHold.objects.all()
    serializer_class = RegistrationHoldSerializer


class CoursePermissionViewSet(BaseAcademicViewSet):
    queryset = CoursePermission.objects.all()
    serializer_class = CoursePermissionSerializer


class RegistrationAppointmentViewSet(BaseAcademicViewSet):
    queryset = RegistrationAppointment.objects.all()
    serializer_class = RegistrationAppointmentSerializer


# Registration Tracking
class RegistrationStatusViewSet(BaseAcademicViewSet):
    queryset = RegistrationStatus.objects.all()
    serializer_class = RegistrationStatusSerializer


class RegistrationHistoryViewSet(BaseAcademicViewSet):
    queryset = RegistrationHistory.objects.all()
    serializer_class = RegistrationHistorySerializer


class RegistrationAttemptViewSet(BaseAcademicViewSet):
    queryset = RegistrationAttempt.objects.all()
    serializer_class = RegistrationAttemptSerializer


# Student Progress
class StudentScheduleViewSet(BaseAcademicViewSet):
    queryset = StudentSchedule.objects.all()
    serializer_class = StudentScheduleSerializer


class ScheduleValidationViewSet(BaseAcademicViewSet):
    queryset = ScheduleValidation.objects.all()
    serializer_class = ScheduleValidationSerializer


class DegreeProgressViewSet(BaseAcademicViewSet):
    queryset = DegreeProgress.objects.all()
    serializer_class = DegreeProgressSerializer


class EnrollmentVerificationViewSet(BaseAcademicViewSet):
    queryset = EnrollmentVerification.objects.all()
    serializer_class = EnrollmentVerificationSerializer


# =====================================================================
# PHASE 6: GRADING & ASSESSMENT
# =====================================================================

# Grading
class GradeScaleViewSet(BaseAcademicViewSet):
    queryset = GradeScale.objects.all()
    serializer_class = GradeScaleSerializer


class GradeSchemeViewSet(BaseAcademicViewSet):
    queryset = GradeScheme.objects.all()
    serializer_class = GradeSchemeSerializer


class GradeSubmissionViewSet(BaseAcademicViewSet):
    queryset = GradeSubmission.objects.all()
    serializer_class = GradeSubmissionSerializer


class GradeChangeViewSet(BaseAcademicViewSet):
    queryset = GradeChange.objects.all()
    serializer_class = GradeChangeSerializer


class IncompleteGradeViewSet(BaseAcademicViewSet):
    queryset = IncompleteGrade.objects.all()
    serializer_class = IncompleteGradeSerializer


# Assessment
class AcademicStandingViewSet(BaseAcademicViewSet):
    queryset = AcademicStanding.objects.all()
    serializer_class = AcademicStandingSerializer


class AssessmentViewSet(BaseAcademicViewSet):
    queryset = Assessment.objects.all()
    serializer_class = AssessmentSerializer


class AssessmentSubmissionViewSet(BaseAcademicViewSet):
    queryset = AssessmentSubmission.objects.all()
    serializer_class = AssessmentSubmissionSerializer


# =====================================================================
# PHASE 7: DATA MIGRATION & INTEGRATION
# =====================================================================

# Migration
class DataMigrationViewSet(BaseAcademicViewSet):
    queryset = DataMigration.objects.all()
    serializer_class = DataMigrationSerializer


class MigrationLogViewSet(BaseAcademicViewSet):
    queryset = MigrationLog.objects.all()
    serializer_class = MigrationLogSerializer


class DataValidationViewSet(BaseAcademicViewSet):
    queryset = DataValidation.objects.all()
    serializer_class = DataValidationSerializer


class IntegrationMappingViewSet(BaseAcademicViewSet):
    queryset = IntegrationMapping.objects.all()
    serializer_class = IntegrationMappingSerializer


class DataImportViewSet(BaseAcademicViewSet):
    queryset = DataImport.objects.all()
    serializer_class = DataImportSerializer


# Integration
class ExternalSystemViewSet(BaseAcademicViewSet):
    queryset = ExternalSystem.objects.all()
    serializer_class = ExternalSystemSerializer


class SyncOperationViewSet(BaseAcademicViewSet):
    queryset = SyncOperation.objects.all()
    serializer_class = SyncOperationSerializer


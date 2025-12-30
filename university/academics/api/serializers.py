"""
Comprehensive API Serializers for All Academic Models
"""
from rest_framework import serializers
from academics.models import *


# =====================================================================
# PHASE 1: ACADEMIC STRUCTURE FOUNDATION
# =====================================================================

# Organization
class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = '__all__'


class DepartmentSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = Department
        fields = '__all__'


class FacultyRankSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyRank
        fields = '__all__'


class FacultySerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Faculty
        fields = '__all__'


class FacultyAppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyAppointment
        fields = '__all__'


class DepartmentLeadershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepartmentLeadership
        fields = '__all__'


class ResearchGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchGroup
        fields = '__all__'


# Courses
class CourseSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    
    class Meta:
        model = Course
        fields = '__all__'


class PrerequisiteRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrerequisiteRule
        fields = '__all__'


class CoursePrerequisiteGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoursePrerequisiteGroup
        fields = '__all__'


class CoursePrerequisiteItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoursePrerequisiteItem
        fields = '__all__'


class CoursePrerequisiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoursePrerequisite
        fields = '__all__'


class CorequisiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Corequisite
        fields = '__all__'


class CourseEquivalencySerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseEquivalency
        fields = '__all__'


class CourseCrossListingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseCrossListing
        fields = '__all__'


# Course Enhancements
class CourseLearningOutcomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseLearningOutcome
        fields = '__all__'


class CourseMaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseMaterial
        fields = '__all__'


class PlacementTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlacementTest
        fields = '__all__'


class PrerequisiteWaiverSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrerequisiteWaiver
        fields = '__all__'


class PrerequisiteCheckSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrerequisiteCheck
        fields = '__all__'


class OfficeHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficeHours
        fields = '__all__'


# =====================================================================
# PHASE 2: CURRICULUM MANAGEMENT
# =====================================================================

# Curriculum
class ProgramVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramVersion
        fields = '__all__'


class ConcentrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Concentration
        fields = '__all__'


class ProgramConcentrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramConcentration
        fields = '__all__'


class AcademicPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicPlan
        fields = '__all__'


class PlanCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanCourse
        fields = '__all__'


# Requirements
class RequirementCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RequirementCategory
        fields = '__all__'


class DegreeRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = DegreeRequirement
        fields = '__all__'


class CourseRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseRequirement
        fields = '__all__'


class CreditRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditRequirement
        fields = '__all__'


class GPARequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = GPARequirement
        fields = '__all__'


class SpecialRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecialRequirement
        fields = '__all__'


# Transfer & Audit
class TransferInstitutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransferInstitution
        fields = '__all__'


class CourseArticulationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseArticulation
        fields = '__all__'


class TransferCreditSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransferCredit
        fields = '__all__'


class DegreeAuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = DegreeAudit
        fields = '__all__'


class AuditRequirementStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditRequirementStatus
        fields = '__all__'


class WhatIfAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = WhatIfAnalysis
        fields = '__all__'


# =====================================================================
# PHASE 3: ACADEMIC CALENDAR & TERMS
# =====================================================================

class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = '__all__'


class AcademicTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicTerm
        fields = '__all__'


class AcademicCalendarSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicCalendar
        fields = '__all__'


class HolidaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Holiday
        fields = '__all__'


class ImportantDateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportantDate
        fields = '__all__'


class RegistrationPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationPeriod
        fields = '__all__'


class AddDropPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddDropPeriod
        fields = '__all__'


class WithdrawalPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = WithdrawalPeriod
        fields = '__all__'


class ExamPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamPeriod
        fields = '__all__'


class GradingPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradingPeriod
        fields = '__all__'


class EnrollmentWindowSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnrollmentWindow
        fields = '__all__'


class AcademicEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicEvent
        fields = '__all__'


# =====================================================================
# PHASE 4: COURSE OFFERING & SCHEDULING
# =====================================================================

# Facilities
class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = '__all__'


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'


class TimeBlockSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeBlock
        fields = '__all__'


# Course Offerings
class CourseOfferingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseOffering
        fields = '__all__'


class CourseSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseSection
        fields = '__all__'


# Scheduling
class MeetingPatternSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeetingPattern
        fields = '__all__'


class FacultyAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyAssignment
        fields = '__all__'


class RoomAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomAssignment
        fields = '__all__'


class SpecialScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecialSchedule
        fields = '__all__'


# Enrollment
class SectionEnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SectionEnrollment
        fields = '__all__'


class WaitlistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Waitlist
        fields = '__all__'


class EnrollmentCapacitySerializer(serializers.ModelSerializer):
    class Meta:
        model = EnrollmentCapacity
        fields = '__all__'


class ScheduleConflictSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleConflict
        fields = '__all__'


# =====================================================================
# PHASE 5: STUDENT COURSE REGISTRATION
# =====================================================================

# Registration
class RegistrationCartSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationCart
        fields = '__all__'


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'


class RegistrationHoldSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationHold
        fields = '__all__'


class CoursePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoursePermission
        fields = '__all__'


class RegistrationAppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationAppointment
        fields = '__all__'


# Registration Tracking
class RegistrationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationStatus
        fields = '__all__'


class RegistrationHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationHistory
        fields = '__all__'


class RegistrationAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationAttempt
        fields = '__all__'


# Student Progress
class StudentScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentSchedule
        fields = '__all__'


class ScheduleValidationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleValidation
        fields = '__all__'


class DegreeProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = DegreeProgress
        fields = '__all__'


class EnrollmentVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnrollmentVerification
        fields = '__all__'


# =====================================================================
# PHASE 6: GRADING & ASSESSMENT
# =====================================================================

# Grading
class GradeScaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeScale
        fields = '__all__'


class GradeSchemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeScheme
        fields = '__all__'


class GradeSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeSubmission
        fields = '__all__'


class GradeChangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeChange
        fields = '__all__'


class IncompleteGradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncompleteGrade
        fields = '__all__'


# Assessment
class AcademicStandingSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicStanding
        fields = '__all__'


class AssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assessment
        fields = '__all__'


class AssessmentSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentSubmission
        fields = '__all__'


# =====================================================================
# PHASE 7: DATA MIGRATION & INTEGRATION
# =====================================================================

# Migration
class DataMigrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataMigration
        fields = '__all__'


class MigrationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = MigrationLog
        fields = '__all__'


class DataValidationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataValidation
        fields = '__all__'


class IntegrationMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = IntegrationMapping
        fields = '__all__'


class DataImportSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataImport
        fields = '__all__'


# Integration
class ExternalSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalSystem
        fields = '__all__'


class SyncOperationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncOperation
        fields = '__all__'


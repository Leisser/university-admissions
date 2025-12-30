from .organization import (
    FacultyOrganizational,
    School,
    Department,
    Faculty,
    FacultyAppointment,
    DepartmentLeadership,
    FacultyRank,
    ResearchGroup,
)

from .courses import (
    Course,
    CoursePrerequisite,
    PrerequisiteRule,
    CoursePrerequisiteGroup,
    CoursePrerequisiteItem,
    Corequisite,
    CourseEquivalency,
    CourseCrossListing,
)

from .course_enhancements import (
    CourseLearningOutcome,
    CourseMaterial,
    PlacementTest,
    PrerequisiteWaiver,
    PrerequisiteCheck,
    OfficeHours,
)

from .curriculum import (
    ProgramVersion,
    Concentration,
    ProgramConcentration,
    AcademicPlan,
    PlanCourse,
)

from .requirements import (
    RequirementCategory,
    DegreeRequirement,
    CourseRequirement,
    CreditRequirement,
    GPARequirement,
    SpecialRequirement,
)

from .transfer_audit import (
    TransferInstitution,
    CourseArticulation,
    TransferCredit,
    DegreeAudit,
    AuditRequirementStatus,
    WhatIfAnalysis,
)

from .calendar import (
    AcademicYear,
    AcademicTerm,
    AcademicCalendar,
    Holiday,
    ImportantDate,
    RegistrationPeriod,
)

from .periods import (
    AddDropPeriod,
    WithdrawalPeriod,
    ExamPeriod,
    GradingPeriod,
    EnrollmentWindow,
    AcademicEvent,
)

from .facilities import (
    Building,
    Room,
    TimeBlock,
)

from .offerings import (
    CourseOffering,
    CourseSection,
)

from .scheduling import (
    MeetingPattern,
    FacultyAssignment,
    RoomAssignment,
    SpecialSchedule,
)

from .enrollment import (
    SectionEnrollment,
    Waitlist,
    EnrollmentCapacity,
    ScheduleConflict,
)

from .registration import (
    RegistrationCart,
    CartItem,
    RegistrationHold,
    CoursePermission,
    RegistrationAppointment,
)

from .registration_tracking import (
    RegistrationStatus,
    RegistrationHistory,
    RegistrationAttempt,
)

from .student_progress import (
    StudentSchedule,
    ScheduleValidation,
    DegreeProgress,
    EnrollmentVerification,
)

from .grading import (
    GradeScale,
    GradeScheme,
    GradeSubmission,
    GradeChange,
    IncompleteGrade,
)

from .assessment import (
    AcademicStanding,
    Assessment,
    AssessmentSubmission,
)

from .migration import (
    DataMigration,
    MigrationLog,
    DataValidation,
    IntegrationMapping,
    DataImport,
)

from .integration import (
    ExternalSystem,
    SyncOperation,
)

__all__ = [
    # Organization
    'FacultyOrganizational',
    'School',
    'Department',
    'Faculty',
    'FacultyAppointment',
    'DepartmentLeadership',
    'FacultyRank',
    'ResearchGroup',

    # Courses
    'Course',
    'CoursePrerequisite',
    'PrerequisiteRule',
    'CoursePrerequisiteGroup',
    'CoursePrerequisiteItem',
    'Corequisite',
    'CourseEquivalency',
    'CourseCrossListing',

    # Course Enhancements
    'CourseLearningOutcome',
    'CourseMaterial',
    'PlacementTest',
    'PrerequisiteWaiver',
    'PrerequisiteCheck',
    'OfficeHours',

    # Curriculum (Phase 2)
    'ProgramVersion',
    'Concentration',
    'ProgramConcentration',
    'AcademicPlan',
    'PlanCourse',

    # Requirements (Phase 2)
    'RequirementCategory',
    'DegreeRequirement',
    'CourseRequirement',
    'CreditRequirement',
    'GPARequirement',
    'SpecialRequirement',

    # Transfer & Audit (Phase 2)
    'TransferInstitution',
    'CourseArticulation',
    'TransferCredit',
    'DegreeAudit',
    'AuditRequirementStatus',
    'WhatIfAnalysis',

    # Academic Calendar (Phase 3)
    'AcademicYear',
    'AcademicTerm',
    'AcademicCalendar',
    'Holiday',
    'ImportantDate',
    'RegistrationPeriod',

    # Academic Periods (Phase 3)
    'AddDropPeriod',
    'WithdrawalPeriod',
    'ExamPeriod',
    'GradingPeriod',
    'EnrollmentWindow',
    'AcademicEvent',

    # Facilities (Phase 4)
    'Building',
    'Room',
    'TimeBlock',

    # Course Offerings (Phase 4)
    'CourseOffering',
    'CourseSection',

    # Scheduling (Phase 4)
    'MeetingPattern',
    'FacultyAssignment',
    'RoomAssignment',
    'SpecialSchedule',

    # Enrollment (Phase 4)
    'SectionEnrollment',
    'Waitlist',
    'EnrollmentCapacity',
    'ScheduleConflict',

    # Registration (Phase 5)
    'RegistrationCart',
    'CartItem',
    'RegistrationHold',
    'CoursePermission',
    'RegistrationAppointment',

    # Registration Tracking (Phase 5)
    'RegistrationStatus',
    'RegistrationHistory',
    'RegistrationAttempt',

    # Student Progress (Phase 5)
    'StudentSchedule',
    'ScheduleValidation',
    'DegreeProgress',
    'EnrollmentVerification',

    # Grading (Phase 6)
    'GradeScale',
    'GradeScheme',
    'GradeSubmission',
    'GradeChange',
    'IncompleteGrade',

    # Assessment (Phase 6)
    'AcademicStanding',
    'Assessment',
    'AssessmentSubmission',

    # Migration (Phase 7)
    'DataMigration',
    'MigrationLog',
    'DataValidation',
    'IntegrationMapping',
    'DataImport',

    # Integration (Phase 7)
    'ExternalSystem',
    'SyncOperation',
]


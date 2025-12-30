"""
API v1 URL Configuration with Enhanced ViewSets
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from academics.api.viewsets_enhanced import *
from academics.api.views_dashboard import academic_dashboard_stats

# Create router
router = DefaultRouter()

# =====================================================================
# PHASE 1: ORGANIZATION
# =====================================================================
router.register(r'faculties-organizational', FacultyOrganizationalViewSet, basename='faculty-organizational')
router.register(r'schools', SchoolViewSet, basename='school')
router.register(r'departments', DepartmentViewSet, basename='department')
router.register(r'faculty-ranks', FacultyRankViewSet, basename='faculty-rank')
router.register(r'faculty', FacultyViewSet, basename='faculty')
router.register(r'faculty-appointments', FacultyAppointmentViewSet, basename='faculty-appointment')
router.register(r'research-groups', ResearchGroupViewSet, basename='research-group')

# =====================================================================
# PHASE 1: COURSES
# =====================================================================
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'course-prerequisites', CoursePrerequisiteViewSet, basename='course-prerequisite')
router.register(r'course-learning-outcomes', CourseLearningOutcomeViewSet, basename='course-learning-outcome')

# =====================================================================
# PHASE 2: CURRICULUM
# =====================================================================
router.register(r'program-versions', ProgramVersionViewSet, basename='program-version')
router.register(r'concentrations', ConcentrationViewSet, basename='concentration')

# =====================================================================
# PHASE 2: REQUIREMENTS
# =====================================================================
router.register(r'degree-requirements', DegreeRequirementViewSet, basename='degree-requirement')
router.register(r'transfer-credits', TransferCreditViewSet, basename='transfer-credit')
router.register(r'degree-audits', DegreeAuditViewSet, basename='degree-audit')

# =====================================================================
# PHASE 3: ACADEMIC CALENDAR
# =====================================================================
router.register(r'academic-years', AcademicYearViewSet, basename='academic-year')
router.register(r'academic-terms', AcademicTermViewSet, basename='academic-term')

# =====================================================================
# PHASE 4: FACILITIES & SCHEDULING
# =====================================================================
router.register(r'buildings', BuildingViewSet, basename='building')
router.register(r'rooms', RoomViewSet, basename='room')
router.register(r'course-sections', CourseSectionViewSet, basename='course-section')
router.register(r'meeting-patterns', MeetingPatternViewSet, basename='meeting-pattern')
router.register(r'faculty-assignments', FacultyAssignmentViewSet, basename='faculty-assignment')

# =====================================================================
# PHASE 4: ENROLLMENT
# =====================================================================
router.register(r'section-enrollments', SectionEnrollmentViewSet, basename='section-enrollment')
router.register(r'waitlists', WaitlistViewSet, basename='waitlist')

# =====================================================================
# PHASE 5: REGISTRATION
# =====================================================================
router.register(r'registration-carts', RegistrationCartViewSet, basename='registration-cart')
router.register(r'cart-items', CartItemViewSet, basename='cart-item')
router.register(r'registration-holds', RegistrationHoldViewSet, basename='registration-hold')
router.register(r'registration-appointments', RegistrationAppointmentViewSet, basename='registration-appointment')

# =====================================================================
# PHASE 5: STUDENT PROGRESS
# =====================================================================
router.register(r'student-schedules', StudentScheduleViewSet, basename='student-schedule')
router.register(r'degree-progress', DegreeProgressViewSet, basename='degree-progress')

# =====================================================================
# PHASE 6: GRADING
# =====================================================================
router.register(r'grade-scales', GradeScaleViewSet, basename='grade-scale')
router.register(r'grade-schemes', GradeSchemeViewSet, basename='grade-scheme')
router.register(r'grade-submissions', GradeSubmissionViewSet, basename='grade-submission')
router.register(r'grade-changes', GradeChangeViewSet, basename='grade-change')
router.register(r'academic-standing', AcademicStandingViewSet, basename='academic-standing')

# =====================================================================
# PHASE 7: MIGRATION & INTEGRATION
# =====================================================================
router.register(r'data-migrations', DataMigrationViewSet, basename='data-migration')
router.register(r'external-systems', ExternalSystemViewSet, basename='external-system')
router.register(r'sync-operations', SyncOperationViewSet, basename='sync-operation')

# URL patterns - Dashboard stats must come before router to avoid conflicts
urlpatterns = [
    path('dashboard/stats/', academic_dashboard_stats, name='academic-dashboard-stats'),
    path('dashboard/stats', academic_dashboard_stats, name='academic-dashboard-stats-no-slash'),  # Without trailing slash
    path('', include(router.urls)),
]


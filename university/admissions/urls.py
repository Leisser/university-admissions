"""
URL configuration for admissions app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, views_missing, views_dashboard

# Main router for existing ViewSets
router = DefaultRouter()
router.register(r'programs', views.ProgramViewSet)
router.register(r'intakes', views.IntakeViewSet)
router.register(r'guardians', views.GuardianViewSet)
router.register(r'academic-records', views.AcademicRecordViewSet)
router.register(r'applications', views.ApplicationViewSet)
router.register(r'documents', views.ApplicationDocumentViewSet)
router.register(r'reviews', views.ApplicationReviewViewSet)
router.register(r'scholarships', views.ScholarshipViewSet)

# Fee structure relationship ViewSets
router.register(r'program-intakes', views.ProgramIntakeViewSet)
router.register(r'minimum-reporting-requirements', views.MinimumReportingRequirementViewSet)
router.register(r'student-reporting-requirements', views.StudentReportingRequirementViewSet)
router.register(r'program-intake-fee-structures', views.ProgramIntakeFeeStructureViewSet)
router.register(r'minimum-reporting-requirement-fee-structures', views.MinimumReportingRequirementFeeStructureViewSet)
router.register(r'student-reporting-requirement-fee-structures', views.StudentReportingRequirementFeeStructureViewSet)

# Additional router for missing ViewSets
additional_router = DefaultRouter()
additional_router.register(r'season-names', views_missing.UniversitySeasonNameViewSet)
additional_router.register(r'students', views_missing.StudentViewSet)
additional_router.register(r'intake-reporting', views_missing.IntakeReportingViewSet)
additional_router.register(r'program-intakes', views_missing.ProgramIntakeViewSet)
additional_router.register(r'program-requirements', views_missing.ProgramRequirementViewSet)
additional_router.register(r'enrollment-requirements', views_missing.EnrollmentRequirementViewSet)
additional_router.register(r'minimum-reporting-requirements', views_missing.MinimumReportingRequirementViewSet)
additional_router.register(r'student-reporting-requirements', views_missing.StudentReportingRequirementViewSet)
additional_router.register(r'intake-admissions', views_missing.IntakeAdmissionViewSet)
additional_router.register(r'email-templates', views_missing.ApplicationEmailTemplateViewSet)
additional_router.register(r'notifications', views_missing.ApplicationNotificationViewSet)
additional_router.register(r'deadlines', views_missing.ApplicationDeadlineViewSet)
additional_router.register(r'extensions', views_missing.ApplicationExtensionViewSet)
additional_router.register(r'analytics', views_missing.ApplicationAnalyticsViewSet)
additional_router.register(r'dashboards', views_missing.ApplicationDashboardViewSet)
additional_router.register(r'batches', views_missing.ApplicationBatchViewSet)
additional_router.register(r'automations', views_missing.ApplicationAutomationViewSet)
additional_router.register(r'integrations', views_missing.ApplicationIntegrationViewSet)
additional_router.register(r'webhooks', views_missing.ApplicationWebhookViewSet)

# Dashboard router
dashboard_router = DefaultRouter()
dashboard_router.register(r'dashboard', views_dashboard.DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(additional_router.urls)),
    path('', include(dashboard_router.urls)),
    path('dashboard/statistics-simple/', views_dashboard.dashboard_statistics_simple, name='dashboard-statistics-simple'),
]

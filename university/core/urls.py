"""
URL configuration for core app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, frontend_views, views_missing, sessionless_views, student_views

# Public router for unauthenticated endpoints
public_router = DefaultRouter()
public_router.register(r'public/universities', views.PublicUniversitiesViewSet)

# Main router for existing ViewSets
router = DefaultRouter()
router.register(r'universities', views.UniversityViewSet)
router.register(r'users', views.UserViewSet)
router.register(r'accounts', views.AccountViewSet)
if hasattr(views, 'RoleViewSet') and views.RoleViewSet is not None:
    router.register(r'roles', views.RoleViewSet)
if hasattr(views, 'PermissionViewSet') and views.PermissionViewSet is not None:
    router.register(r'permissions', views.PermissionViewSet)
if hasattr(views, 'AccountPermissionViewSet') and views.AccountPermissionViewSet is not None:
    router.register(r'account-permissions', views.AccountPermissionViewSet)

# Import staff viewset
try:
    from core.api.viewsets import StaffViewSet
    router.register(r'staff', StaffViewSet, basename='staff')
except ImportError:
    pass

# Additional router for missing ViewSets
additional_router = DefaultRouter()
if hasattr(views_missing, 'RolePermissionViewSet') and views_missing.RolePermissionViewSet is not None:
    additional_router.register(r'role-permissions', views_missing.RolePermissionViewSet)
if hasattr(views_missing, 'AccountRoleViewSet') and views_missing.AccountRoleViewSet is not None:
    additional_router.register(r'account-roles', views_missing.AccountRoleViewSet)
if hasattr(views_missing, 'UserSessionViewSet') and views_missing.UserSessionViewSet is not None:
    additional_router.register(r'user-sessions', views_missing.UserSessionViewSet)
if hasattr(views_missing, 'AuthenticationTokenViewSet') and views_missing.AuthenticationTokenViewSet is not None:
    additional_router.register(r'auth-tokens', views_missing.AuthenticationTokenViewSet)
if hasattr(views_missing, 'LoginAttemptViewSet') and views_missing.LoginAttemptViewSet is not None:
    additional_router.register(r'login-attempts', views_missing.LoginAttemptViewSet)
if hasattr(views_missing, 'AccountMergeRequestViewSet') and views_missing.AccountMergeRequestViewSet is not None:
    additional_router.register(r'account-merge-requests', views_missing.AccountMergeRequestViewSet)

urlpatterns = [
    # Public API endpoints (no authentication required)
    path('', include(public_router.urls)),
    # API endpoints
    path('', include(router.urls)),
    path('', include(additional_router.urls)),
    path('auth/csrf/', views.CSRFView.as_view(), name='csrf'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('auth/current-user/', views.CurrentUserView.as_view(), name='current_user'),
    path('auth/user-accounts/', views.UserAccountsView.as_view(), name='user_accounts'),
    path('auth/switch-account/', views.SwitchAccountView.as_view(), name='switch_account'),
    path('auth/assign-permission/', views.AssignPermissionView.as_view(), name='assign_permission'),
    path('auth/account-permissions/<uuid:account_id>/', views.AccountPermissionsListView.as_view(), name='account_permissions_list'),
    path('auth/search-accounts/', views.SearchAccountsView.as_view(), name='search_accounts'),
    path('auth/profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('auth/assign-account-to-user/', views.AssignAccountToUserView.as_view(), name='assign_account_to_user'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
    
    # Password management endpoints
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('set-admin-password/', views.SetAdminPasswordView.as_view(), name='set_admin_password'),
    
    # Frontend API endpoints
    path('frontend/csrf/', frontend_views.CSRFView.as_view(), name='frontend_csrf'),
    path('frontend/user-info/', frontend_views.user_info_view, name='frontend_user_info'),
    path('frontend/switch-account/', frontend_views.switch_account_view, name='frontend_switch_account'),
    
    # Session-less API endpoints (work without active sessions)
    path('sessionless/login/', sessionless_views.sessionless_login, name='sessionless_login'),
    path('sessionless/current-user/', sessionless_views.sessionless_current_user, name='sessionless_current_user'),
    path('sessionless/user-accounts/', sessionless_views.sessionless_user_accounts, name='sessionless_user_accounts'),
    path('sessionless/switch-account/', sessionless_views.sessionless_switch_account, name='sessionless_switch_account'),
    path('sessionless/refresh-token/', sessionless_views.refresh_token, name='refresh_token'),
    path('sessionless/logout/', sessionless_views.logout_token, name='logout_token'),
    
    # Student-specific API endpoints (must come before frontend routes)
    path('student/current-courses/', student_views.StudentCurrentCoursesView.as_view(), name='student_current_courses'),
    path('student/upcoming-events/', student_views.StudentUpcomingEventsView.as_view(), name='student_upcoming_events'),
    path('student/recent-grades/', student_views.StudentRecentGradesView.as_view(), name='student_recent_grades'),
    path('student/dashboard-stats/', student_views.StudentDashboardStatsView.as_view(), name='student_dashboard_stats'),
    path('student/applications/', student_views.StudentApplicationsView.as_view(), name='student_applications'),
    path('student/application-stats/', student_views.StudentApplicationStatsView.as_view(), name='student_application_stats'),
    
    # Independent Vue.js projects (must come after API routes)
    path('dashboard/', frontend_views.dashboard_view, name='dashboard_frontend'),
    path('dashboard/<path:path>', frontend_views.dashboard_view, name='dashboard_catch_all'),
    path('student-portal/', frontend_views.student_portal_view, name='student_portal_frontend'),
    path('faculty/', frontend_views.faculty_portal_view, name='faculty_portal_frontend'),
    path('faculty/<path:path>', frontend_views.faculty_portal_view, name='faculty_portal_catch_all'),
]

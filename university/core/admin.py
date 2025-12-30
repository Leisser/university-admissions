"""
Admin interface for core models - Pure Default Django Admin
"""
from django.contrib import admin
from .models import University, Account, Staff

# Try to import other models if they exist
try:
    from .models import Role, Permission, AccountRole, UserSession, AuthenticationToken, LoginAttempt, AccountMergeRequest
    admin.site.register(Role)
    admin.site.register(Permission)
    admin.site.register(AccountRole)
    admin.site.register(UserSession)
    admin.site.register(AuthenticationToken)
    admin.site.register(LoginAttempt)
    admin.site.register(AccountMergeRequest)
except ImportError:
    pass  # These models may be in a different location or not yet created

# Basic model registrations - no custom configurations
admin.site.register(University)
admin.site.register(Account)
admin.site.register(Staff)
"""
Admin interfaces for Phase 5: Student Course Registration System
"""
from django.contrib import admin
from .models import (
    RegistrationCart,
    CartItem,
    RegistrationHold,
    CoursePermission,
    RegistrationAppointment,
    RegistrationStatus,
    RegistrationHistory,
    RegistrationAttempt,
    StudentSchedule,
    ScheduleValidation,
    DegreeProgress,
    EnrollmentVerification,
)


# =====================================================================
# REGISTRATION CART
# =====================================================================

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ['course_section', 'credits', 'grading_option', 'status', 'priority', 'add_to_waitlist']
    readonly_fields = ['status']
    show_change_link = True


@admin.register(RegistrationCart)
class RegistrationCartAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'item_count', 'total_credits', 'is_active', 'created_at']
    list_filter = ['is_active', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['item_count', 'total_credits', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    inlines = [CartItemInline]
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term']
        }),
        ('Summary', {
            'fields': ['item_count', 'total_credits']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'course_section', 'credits', 'grading_option', 'status', 
                   'priority', 'has_errors', 'is_active']
    list_filter = ['status', 'grading_option', 'has_errors', 'is_active', 'add_to_waitlist']
    search_fields = ['cart__student__email', 'course_section__course_offering__course__code']
    date_hierarchy = 'added_date'
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['cart', 'course_section']
        }),
        ('Registration Details', {
            'fields': ['credits', 'grading_option', 'priority']
        }),
        ('Validation', {
            'fields': ['status', 'has_errors', 'error_messages']
        }),
        ('Waitlist', {
            'fields': ['add_to_waitlist']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
        ('Metadata', {
            'fields': ['added_date', 'updated_at']
        }),
    ]


# =====================================================================
# REGISTRATION HOLDS & PERMISSIONS
# =====================================================================

@admin.register(RegistrationHold)
class RegistrationHoldAdmin(admin.ModelAdmin):
    list_display = ['student', 'hold_type', 'severity', 'title', 'effective_date', 
                   'is_resolved', 'is_active']
    list_filter = ['hold_type', 'severity', 'is_resolved', 'is_active']
    search_fields = ['student__email', 'student__first_name', 'student__last_name', 'title']
    date_hierarchy = 'effective_date'
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'hold_type', 'severity', 'title', 'description']
        }),
        ('Dates', {
            'fields': ['effective_date', 'expiration_date']
        }),
        ('Resolution', {
            'fields': ['is_resolved', 'resolved_date', 'resolved_by', 'resolution_notes']
        }),
        ('Contact Information', {
            'fields': ['contact_office', 'contact_phone', 'contact_email']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by']
        }),
    ]
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(CoursePermission)
class CoursePermissionAdmin(admin.ModelAdmin):
    list_display = ['permission_number', 'student', 'course_section', 'permission_type', 
                   'granted_by', 'is_used', 'is_active', 'is_revoked']
    list_filter = ['permission_type', 'is_used', 'is_active', 'is_revoked']
    search_fields = ['permission_number', 'student__email', 'student__first_name', 
                    'student__last_name', 'course_section__course_offering__course__code']
    date_hierarchy = 'granted_date'
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'course_section', 'permission_type', 'permission_number']
        }),
        ('Details', {
            'fields': ['reason', 'granted_by', 'granted_date']
        }),
        ('Validity', {
            'fields': ['valid_from', 'valid_until']
        }),
        ('Usage', {
            'fields': ['is_used', 'used_date']
        }),
        ('Revocation', {
            'fields': ['is_revoked', 'revoked_date', 'revoked_by', 'revocation_reason']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(RegistrationAppointment)
class RegistrationAppointmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'appointment_start', 'appointment_end', 
                   'priority_group', 'priority_level', 'is_open', 'is_active']
    list_filter = ['academic_term', 'priority_group', 'is_active', 'notification_sent']
    search_fields = ['student__email', 'student__first_name', 'student__last_name', 'priority_group']
    date_hierarchy = 'appointment_start'
    readonly_fields = ['is_open']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term']
        }),
        ('Appointment Time', {
            'fields': ['appointment_start', 'appointment_end', 'is_open']
        }),
        ('Priority', {
            'fields': ['priority_group', 'priority_level', 'assigned_reason']
        }),
        ('Notification', {
            'fields': ['notification_sent', 'notification_sent_date']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by']
        }),
    ]
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


# =====================================================================
# REGISTRATION STATUS & HISTORY
# =====================================================================

@admin.register(RegistrationStatus)
class RegistrationStatusAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'status', 'total_credits_registered',
                   'total_courses_registered', 'is_full_time', 'has_holds']
    list_filter = ['status', 'is_full_time', 'is_part_time', 'has_holds', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'status']
        }),
        ('Enrollment', {
            'fields': ['total_credits_registered', 'total_courses_registered']
        }),
        ('Dates', {
            'fields': ['first_registration_date', 'last_registration_date']
        }),
        ('Flags', {
            'fields': ['is_full_time', 'is_part_time', 'has_holds']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(RegistrationHistory)
class RegistrationHistoryAdmin(admin.ModelAdmin):
    list_display = ['student', 'action_type', 'course_section', 'was_successful',
                   'action_date', 'performed_by']
    list_filter = ['action_type', 'was_successful', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name',
                    'course_section__course_offering__course__code']
    date_hierarchy = 'action_date'
    readonly_fields = ['action_date']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'action_type', 'course_section']
        }),
        ('Details', {
            'fields': ['description', 'credits']
        }),
        ('Result', {
            'fields': ['was_successful', 'error_message']
        }),
        ('Tracking', {
            'fields': ['performed_by', 'ip_address', 'user_agent']
        }),
        ('Metadata', {
            'fields': ['action_date']
        }),
    ]


@admin.register(RegistrationAttempt)
class RegistrationAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'attempt_number', 'status',
                   'courses_attempted', 'courses_successful', 'start_time']
    list_filter = ['status', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    date_hierarchy = 'start_time'
    readonly_fields = ['created_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'attempt_number', 'status']
        }),
        ('Courses', {
            'fields': ['courses_attempted', 'courses_successful', 'courses_failed']
        }),
        ('Credits', {
            'fields': ['credits_attempted', 'credits_registered']
        }),
        ('Errors', {
            'fields': ['error_summary']
        }),
        ('Timing', {
            'fields': ['start_time', 'end_time', 'duration_seconds']
        }),
        ('Metadata', {
            'fields': ['created_at']
        }),
    ]


# =====================================================================
# STUDENT SCHEDULE & VALIDATION
# =====================================================================

@admin.register(StudentSchedule)
class StudentScheduleAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'total_credits', 'total_courses',
                   'is_finalized', 'is_validated', 'has_conflicts']
    list_filter = ['is_finalized', 'is_validated', 'has_conflicts', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term']
        }),
        ('Schedule Details', {
            'fields': ['total_credits', 'total_courses']
        }),
        ('Status', {
            'fields': ['is_finalized', 'finalized_date']
        }),
        ('Validation', {
            'fields': ['is_validated', 'last_validated', 'has_conflicts']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(ScheduleValidation)
class ScheduleValidationAdmin(admin.ModelAdmin):
    list_display = ['student', 'validation_type', 'severity', 'course_section',
                   'is_resolved', 'validation_date']
    list_filter = ['validation_type', 'severity', 'is_resolved', 'can_override', 'academic_term']
    search_fields = ['student__email', 'student__first_name', 'student__last_name',
                    'course_section__course_offering__course__code']
    date_hierarchy = 'validation_date'
    readonly_fields = ['validation_date']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'course_section', 'validation_type', 'severity']
        }),
        ('Details', {
            'fields': ['message', 'conflicting_section']
        }),
        ('Override', {
            'fields': ['can_override', 'override_required']
        }),
        ('Resolution', {
            'fields': ['is_resolved', 'resolved_date', 'resolution_method']
        }),
        ('Metadata', {
            'fields': ['validation_date']
        }),
    ]


@admin.register(DegreeProgress)
class DegreeProgressAdmin(admin.ModelAdmin):
    list_display = ['student', 'program_version', 'percent_complete', 'total_credits_earned',
                   'cumulative_gpa', 'is_on_track', 'expected_graduation_term']
    list_filter = ['is_on_track', 'program_version__program']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['last_calculated', 'created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'program_version']
        }),
        ('Credits', {
            'fields': ['total_credits_earned', 'total_credits_required', 'credits_remaining']
        }),
        ('GPA', {
            'fields': ['cumulative_gpa', 'major_gpa']
        }),
        ('Completion', {
            'fields': ['percent_complete']
        }),
        ('Requirements', {
            'fields': ['requirements_met', 'requirements_total', 'requirements_in_progress']
        }),
        ('Graduation', {
            'fields': ['expected_graduation_term', 'is_on_track']
        }),
        ('Metadata', {
            'fields': ['last_calculated', 'created_at', 'updated_at']
        }),
    ]


@admin.register(EnrollmentVerification)
class EnrollmentVerificationAdmin(admin.ModelAdmin):
    list_display = ['verification_number', 'student', 'academic_term', 'verification_type',
                   'credits_enrolled', 'is_full_time', 'issue_date', 'is_active']
    list_filter = ['verification_type', 'is_full_time', 'is_active', 'academic_term']
    search_fields = ['verification_number', 'student__email', 'student__first_name',
                    'student__last_name', 'requested_by']
    date_hierarchy = 'issue_date'
    readonly_fields = ['issue_date', 'created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'verification_type', 'verification_number']
        }),
        ('Enrollment Details', {
            'fields': ['credits_enrolled', 'is_full_time', 'enrollment_status']
        }),
        ('Request Details', {
            'fields': ['requested_by', 'purpose']
        }),
        ('Dates', {
            'fields': ['issue_date', 'valid_until']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


"""
Admin interface for admission models.
"""
from django.contrib import admin
from .models import (
    UniversitySeasonName, Intake, IntakeReporting, Program, ProgramIntake,
    ProgramRequirement, MinimumReportingRequirement, StudentReportingRequirement,
    Student, IntakeAdmission, Guardian, AcademicRecord, Application, ApplicationDocument, 
    ApplicationReview, Scholarship, ApplicationEmailTemplate, ApplicationNotification,
    ApplicationDeadline, ApplicationExtension, ApplicationAnalytics, ApplicationDashboard,
    ApplicationBatch, ApplicationAutomation, ApplicationIntegration, ApplicationWebhook
)


@admin.register(UniversitySeasonName)
class UniversitySeasonNameAdmin(admin.ModelAdmin):
    list_display = ['name', 'season_type', 'is_active', 'created_at']
    list_filter = ['season_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'season_type', 'is_active')
        }),
        ('Details', {
            'fields': ('description',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Intake)
class IntakeAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'university', 'season_name', 'status', 'start_date', 'end_date', 'current_enrollment', 'max_capacity', 'is_active']
    list_filter = ['status', 'is_active', 'university', 'season_name__season_type', 'created_at']
    search_fields = ['uni_id', 'university__name', 'season_name__name', 'description']
    readonly_fields = ['id', 'uni_id', 'current_enrollment', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'university', 'season_name', 'status', 'is_active')
        }),
        ('Timeline', {
            'fields': ('start_date', 'end_date', 'application_start_date', 'application_end_date')
        }),
        ('Registration & Classes', {
            'fields': ('registration_start_date', 'registration_end_date', 'classes_start_date', 'classes_end_date')
        }),
        ('Capacity', {
            'fields': ('max_capacity', 'current_enrollment')
        }),
        ('Additional Information', {
            'fields': ('description', 'notes', 'created_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(IntakeReporting)
class IntakeReportingAdmin(admin.ModelAdmin):
    list_display = ['student', 'intake', 'reporting_status', 'reported_at', 'documents_verified', 'fees_paid']
    list_filter = ['reporting_status', 'documents_verified', 'fees_paid', 'accommodation_assigned', 'reported_at']
    search_fields = ['student__user__email', 'student__user__first_name', 'student__user__last_name', 'intake__season_name__name']
    readonly_fields = ['id', 'reported_at', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Reporting Information', {
            'fields': ('id', 'student', 'intake', 'reporting_status', 'reported_at')
        }),
        ('Reporting Details', {
            'fields': ('reporting_venue', 'reported_by', 'notes')
        }),
        ('Verification Status', {
            'fields': ('documents_verified', 'fees_paid', 'accommodation_assigned')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProgramIntake)
class ProgramIntakeAdmin(admin.ModelAdmin):
    list_display = ['program', 'intake', 'max_capacity', 'current_enrollment', 'is_active', 'is_accepting_applications']
    list_filter = ['is_active', 'is_accepting_applications', 'program__university', 'intake__season_name']
    search_fields = ['program__name', 'intake__season_name__name', 'notes']
    readonly_fields = ['id', 'current_enrollment', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'program', 'intake')
        }),
        ('Capacity & Fees', {
            'fields': ('max_capacity', 'current_enrollment', 'application_fee', 'tuition_fee')
        }),
        ('Status', {
            'fields': ('is_active', 'is_accepting_applications')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProgramRequirement)
class ProgramRequirementAdmin(admin.ModelAdmin):
    list_display = ['program_intake', 'title', 'requirement_type', 'priority_level', 'is_active', 'created_at']
    list_filter = ['requirement_type', 'priority_level', 'is_active', 'program_intake__program__university', 'created_at']
    search_fields = ['title', 'description', 'program_intake__program__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'program_intake', 'title', 'description', 'requirement_type', 'priority_level')
        }),
        ('Academic Requirements', {
            'fields': ('minimum_age', 'maximum_age', 'minimum_gpa', 'minimum_percentage'),
            'classes': ('collapse',)
        }),
        ('Document & Language Requirements', {
            'fields': ('required_documents', 'document_deadline', 'language_requirements'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'is_active')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MinimumReportingRequirement)
class MinimumReportingRequirementAdmin(admin.ModelAdmin):
    list_display = ['program_intake', 'title', 'category', 'deadline_date', 'can_report_without', 'is_active']
    list_filter = ['category', 'can_report_without', 'auto_approve', 'requires_manual_verification', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'program_intake__program__name', 'instructions']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'program_intake', 'title', 'description', 'category')
        }),
        ('Requirements', {
            'fields': ('required_documents', 'required_fees', 'required_actions')
        }),
        ('Deadlines & Timing', {
            'fields': ('deadline_date', 'can_report_without', 'auto_approve')
        }),
        ('Verification', {
            'fields': ('requires_manual_verification', 'verified_by_role')
        }),
        ('Instructions & Notes', {
            'fields': ('instructions', 'notes', 'is_active')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StudentReportingRequirement)
class StudentReportingRequirementAdmin(admin.ModelAdmin):
    list_display = ['student', 'reporting_requirement', 'status', 'completion_date', 'verified_by', 'created_at']
    list_filter = ['status', 'reporting_requirement__category', 'completion_date', 'verification_date', 'created_at']
    search_fields = ['student__user__email', 'student__user__first_name', 'student__user__last_name', 
                    'reporting_requirement__title', 'verification_notes']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'student', 'reporting_requirement', 'status')
        }),
        ('Progress Tracking', {
            'fields': ('completion_date', 'verification_date', 'verified_by')
        }),
        ('Submitted Information', {
            'fields': ('submitted_documents', 'submitted_fees', 'completed_actions'),
            'classes': ('collapse',)
        }),
        ('Verification Details', {
            'fields': ('verification_notes', 'rejection_reason', 'exemption_reason')
        }),
        ('Notes', {
            'fields': ('student_notes', 'staff_notes')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'student_id', 'user', 'university', 'program', 'intake', 'status', 'confirmation_fee_paid', 'created_at']
    list_filter = ['status', 'confirmation_fee_paid', 'scholarship_awarded', 'university', 'program', 'intake', 'created_at']
    search_fields = ['uni_id', 'student_id', 'admission_number', 'user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'uni_id', 'student_id', 'admission_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'user', 'university', 'account')
        }),
        ('Student Information', {
            'fields': ('student_id', 'admission_number', 'status')
        }),
        ('Academic Information', {
            'fields': ('program', 'intake', 'admission_grade', 'current_year', 'current_semester')
        }),
        ('Financial Information', {
            'fields': ('confirmation_fee_amount', 'confirmation_fee_paid', 'confirmation_fee_payment_date', 'confirmation_fee_receipt_number')
        }),
        ('Scholarship Information', {
            'fields': ('scholarship_awarded', 'scholarship_amount', 'scholarship_type')
        }),
        ('Important Dates', {
            'fields': ('admission_date', 'confirmation_date', 'enrollment_date', 'graduation_date')
        }),
        ('Additional Information', {
            'fields': ('special_conditions', 'notes', 'processed_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(IntakeAdmission)
class IntakeAdmissionAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'user', 'program_intake', 'admission_status', 'confirmation_fee_paid', 'student', 'created_at']
    list_filter = ['admission_status', 'confirmation_fee_paid', 'scholarship_awarded', 'program_intake__program__university', 'created_at']
    search_fields = ['uni_id', 'user__email', 'user__first_name', 'user__last_name', 'confirmation_fee_receipt_number']
    readonly_fields = ['id', 'uni_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'program_intake', 'application', 'user', 'student')
        }),
        ('Admission Details', {
            'fields': ('admission_status', 'admission_date', 'confirmation_date', 'enrollment_date')
        }),
        ('Financial Information', {
            'fields': ('confirmation_fee_amount', 'confirmation_fee_paid', 'confirmation_fee_payment_date', 'confirmation_fee_receipt_number')
        }),
        ('Academic Information', {
            'fields': ('admission_grade', 'scholarship_awarded', 'scholarship_amount', 'special_conditions')
        }),
        ('Processing Information', {
            'fields': ('processed_by', 'admission_notes', 'student_notes')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'university', 'degree_type', 'study_mode', 'is_active']
    list_filter = ['degree_type', 'study_mode', 'is_active', 'university']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'university', 'name', 'code', 'is_active')
        }),
        ('Program Details', {
            'fields': ('degree_type', 'study_mode', 'duration_years', 'description', 'requirements')
        }),
        ('Fees', {
            'fields': ('tuition_fee', 'application_fee')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )




@admin.register(Guardian)
class GuardianAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'relationship', 'email', 'phone_number']
    list_filter = ['relationship', 'created_at']
    search_fields = ['full_name', 'user__email', 'email', 'phone_number']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'user', 'full_name', 'relationship')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone_number', 'address')
        }),
        ('Employment', {
            'fields': ('occupation', 'employer', 'annual_income')
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(AcademicRecord)
class AcademicRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'institution_name', 'certificate_type', 'year_of_completion', 'gpa', 'is_verified']
    list_filter = ['certificate_type', 'year_of_completion', 'is_verified', 'created_at']
    search_fields = ['user__email', 'institution_name']
    readonly_fields = ['id', 'verified_at', 'created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'user', 'institution_name', 'certificate_type', 'year_of_completion')
        }),
        ('Academic Performance', {
            'fields': ('gpa', 'total_marks', 'obtained_marks', 'percentage')
        }),
        ('Documents', {
            'fields': ('transcript_file', 'certificate_file')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_at')
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['application_number', 'user', 'university', 'program', 'status', 'submission_date']
    list_filter = ['status', 'university', 'program', 'submission_date', 'created_at']
    search_fields = ['application_number', 'user__email', 'first_name', 'last_name']
    readonly_fields = ['id', 'application_number', 'submission_date', 'review_date', 'decision_date', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Application Information', {
            'fields': ('id', 'application_number', 'user', 'university', 'program', 'intake', 'status')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'middle_name', 'last_name', 'date_of_birth', 'gender', 'nationality', 'national_id', 'passport_number')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'email', 'address', 'city', 'state', 'country', 'postal_code', 'profile_photo')
        }),
        ('Guardian Information', {
            'fields': ('guardian',)
        }),
        ('Program Preferences', {
            'fields': ('preferred_program', 'alternative_program_1', 'alternative_program_2')
        }),
        ('Application Process', {
            'fields': ('submission_date', 'review_date', 'decision_date', 'reviewed_by', 'notes')
        }),
        ('Payment Information', {
            'fields': ('application_fee_paid', 'payment_reference', 'payment_date', 'payment_method')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationDocument)
class ApplicationDocumentAdmin(admin.ModelAdmin):
    list_display = ['application', 'document_type', 'description', 'is_verified', 'uploaded_at']
    list_filter = ['document_type', 'is_verified', 'uploaded_at']
    search_fields = ['application__application_number', 'description']
    readonly_fields = ['id', 'verified_at', 'uploaded_at']
    
    fieldsets = (
        ('Document Information', {
            'fields': ('id', 'application', 'document_type', 'file', 'description')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_at')
        }),
        ('System Information', {
            'fields': ('uploaded_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationReview)
class ApplicationReviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'reviewer', 'review_date', 'overall_score', 'recommendation', 'is_final_review']
    list_filter = ['recommendation', 'is_final_review', 'review_date']
    search_fields = ['application__application_number', 'reviewer__email']
    readonly_fields = ['id', 'review_date']
    
    fieldsets = (
        ('Review Information', {
            'fields': ('id', 'application', 'reviewer', 'review_date')
        }),
        ('Scores', {
            'fields': ('academic_score', 'interview_score', 'overall_score')
        }),
        ('Recommendation', {
            'fields': ('recommendation', 'comments', 'is_final_review')
        }),
    )


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ['application', 'scholarship_type', 'amount', 'percentage', 'is_approved', 'created_at']
    list_filter = ['scholarship_type', 'is_approved', 'created_at']
    search_fields = ['application__application_number', 'description']
    readonly_fields = ['id', 'approved_at', 'created_at']
    
    fieldsets = (
        ('Scholarship Information', {
            'fields': ('id', 'application', 'scholarship_type', 'amount', 'percentage')
        }),
        ('Details', {
            'fields': ('description', 'requirements')
        }),
        ('Approval', {
            'fields': ('is_approved', 'approved_by', 'approved_at')
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


# =============================================================================
# COMMUNICATION & NOTIFICATION ADMIN
# =============================================================================

@admin.register(ApplicationEmailTemplate)
class ApplicationEmailTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'is_active', 'created_at']
    list_filter = ['template_type', 'is_active', 'created_at']
    search_fields = ['name', 'subject_template', 'body_template']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Template Information', {
            'fields': ('id', 'name', 'template_type', 'is_active')
        }),
        ('Email Content', {
            'fields': ('subject_template', 'body_template', 'variables')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationNotification)
class ApplicationNotificationAdmin(admin.ModelAdmin):
    list_display = ['application', 'notification_type', 'delivery_method', 'delivery_status', 'sent_at', 'created_at']
    list_filter = ['notification_type', 'delivery_method', 'delivery_status', 'created_at']
    search_fields = ['application__application_number', 'recipient_email', 'subject']
    readonly_fields = ['id', 'sent_at', 'delivered_at', 'created_at']
    
    fieldsets = (
        ('Notification Information', {
            'fields': ('id', 'application', 'notification_type', 'delivery_method')
        }),
        ('Recipient Information', {
            'fields': ('recipient_email', 'recipient_phone')
        }),
        ('Message Content', {
            'fields': ('subject', 'message')
        }),
        ('Delivery Status', {
            'fields': ('delivery_status', 'sent_at', 'delivered_at', 'failure_reason', 'retry_count', 'max_retries')
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


# =============================================================================
# DEADLINE MANAGEMENT ADMIN
# =============================================================================

@admin.register(ApplicationDeadline)
class ApplicationDeadlineAdmin(admin.ModelAdmin):
    list_display = ['intake', 'deadline_type', 'deadline_date', 'is_active', 'created_at']
    list_filter = ['deadline_type', 'is_active', 'intake__university', 'created_at']
    search_fields = ['intake__season_name__name', 'description', 'instructions']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Deadline Information', {
            'fields': ('id', 'intake', 'deadline_type', 'deadline_date', 'is_active')
        }),
        ('Reminder Settings', {
            'fields': ('reminder_days',)
        }),
        ('Details', {
            'fields': ('description', 'instructions', 'created_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationExtension)
class ApplicationExtensionAdmin(admin.ModelAdmin):
    list_display = ['application', 'deadline', 'status', 'requested_by', 'approved_by', 'created_at']
    list_filter = ['status', 'deadline__deadline_type', 'created_at']
    search_fields = ['application__application_number', 'reason', 'approval_notes']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Extension Information', {
            'fields': ('id', 'application', 'deadline', 'status')
        }),
        ('Deadline Details', {
            'fields': ('original_deadline', 'new_deadline', 'reason', 'supporting_documents')
        }),
        ('Approval Process', {
            'fields': ('requested_by', 'approved_by', 'approval_notes')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# =============================================================================
# ANALYTICS & REPORTING ADMIN
# =============================================================================

@admin.register(ApplicationAnalytics)
class ApplicationAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['intake', 'program', 'date', 'total_applications', 'accepted', 'conversion_rate', 'created_at']
    list_filter = ['intake__university', 'program', 'date', 'created_at']
    search_fields = ['intake__season_name__name', 'program__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Analytics Information', {
            'fields': ('id', 'intake', 'program', 'date')
        }),
        ('Application Counts', {
            'fields': ('total_applications', 'submitted_applications', 'under_review', 'shortlisted', 'accepted', 'rejected', 'waitlisted', 'withdrawn')
        }),
        ('Conversion Metrics', {
            'fields': ('conversion_rate', 'average_processing_time')
        }),
        ('Financial Metrics', {
            'fields': ('total_application_fees', 'total_confirmation_fees')
        }),
        ('Demographics', {
            'fields': ('male_applications', 'female_applications', 'international_applications')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationDashboard)
class ApplicationDashboardAdmin(admin.ModelAdmin):
    list_display = ['user', 'dashboard_type', 'name', 'is_default', 'is_active', 'created_at']
    list_filter = ['dashboard_type', 'is_default', 'is_active', 'created_at']
    search_fields = ['user__email', 'name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Dashboard Information', {
            'fields': ('id', 'user', 'dashboard_type', 'name', 'is_default', 'is_active')
        }),
        ('Configuration', {
            'fields': ('widgets', 'filters')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# =============================================================================
# BATCH PROCESSING ADMIN
# =============================================================================

@admin.register(ApplicationBatch)
class ApplicationBatchAdmin(admin.ModelAdmin):
    list_display = ['name', 'batch_type', 'status', 'created_by', 'processed_by', 'created_at']
    list_filter = ['batch_type', 'status', 'created_at']
    search_fields = ['name', 'description', 'created_by__email']
    readonly_fields = ['id', 'processed_at', 'created_at', 'updated_at']
    filter_horizontal = ['applications']
    
    fieldsets = (
        ('Batch Information', {
            'fields': ('id', 'name', 'description', 'batch_type', 'status')
        }),
        ('Applications', {
            'fields': ('applications',)
        }),
        ('Processing', {
            'fields': ('created_by', 'processed_by', 'processed_at', 'results', 'error_log')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationAutomation)
class ApplicationAutomationAdmin(admin.ModelAdmin):
    list_display = ['name', 'automation_type', 'is_active', 'created_by', 'created_at']
    list_filter = ['automation_type', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'created_by__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Automation Information', {
            'fields': ('id', 'name', 'description', 'automation_type', 'is_active')
        }),
        ('Configuration', {
            'fields': ('trigger_condition', 'action_type', 'action_config')
        }),
        ('System Information', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# =============================================================================
# INTEGRATION ADMIN
# =============================================================================

@admin.register(ApplicationIntegration)
class ApplicationIntegrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'integration_type', 'status', 'is_active', 'last_sync', 'created_at']
    list_filter = ['integration_type', 'status', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'created_by__email']
    readonly_fields = ['id', 'last_sync', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Integration Information', {
            'fields': ('id', 'name', 'integration_type', 'description', 'is_active')
        }),
        ('Configuration', {
            'fields': ('config',)
        }),
        ('Status', {
            'fields': ('status', 'last_sync', 'sync_status', 'error_log')
        }),
        ('System Information', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ApplicationWebhook)
class ApplicationWebhookAdmin(admin.ModelAdmin):
    list_display = ['application', 'integration', 'event_type', 'status', 'sent_at', 'created_at']
    list_filter = ['event_type', 'status', 'integration', 'created_at']
    search_fields = ['application__application_number', 'integration__name']
    readonly_fields = ['id', 'sent_at', 'created_at']
    
    fieldsets = (
        ('Webhook Information', {
            'fields': ('id', 'application', 'integration', 'event_type', 'status')
        }),
        ('Payload', {
            'fields': ('payload',)
        }),
        ('Delivery Status', {
            'fields': ('sent_at', 'response_status', 'response_body', 'retry_count', 'max_retries')
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

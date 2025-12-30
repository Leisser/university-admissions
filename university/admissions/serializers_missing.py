"""
Missing serializers for admissions models.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    UniversitySeasonName, Student, IntakeReporting, ProgramIntake, ProgramRequirement,
    MinimumReportingRequirement, StudentReportingRequirement, IntakeAdmission,
    ApplicationEmailTemplate, ApplicationNotification, ApplicationDeadline,
    ApplicationExtension, ApplicationAnalytics, ApplicationDashboard,
    ApplicationBatch, ApplicationAutomation, ApplicationIntegration, ApplicationWebhook
)
from core.models import University, Account

User = get_user_model()


class UniversitySeasonNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversitySeasonName
        fields = [
            'id', 'name', 'season_type', 'description', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    program_name = serializers.CharField(source='program.name', read_only=True)
    university_name = serializers.CharField(source='university.name', read_only=True)
    intake_name = serializers.CharField(source='intake.season_name.name', read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'uni_id', 'user', 'user_name', 'user_email', 'university', 'university_name',
            'account', 'student_id', 'admission_number', 'program', 'program_name',
            'intake', 'intake_name', 'admission_grade', 'current_year', 'current_semester',
            'confirmation_fee_amount', 'confirmation_fee_paid', 'confirmation_fee_payment_date',
            'confirmation_fee_receipt_number', 'scholarship_awarded', 'scholarship_amount',
            'scholarship_type', 'status', 'admission_date', 'enrollment_date', 'graduation_date',
            'phone_number', 'email', 'address', 'emergency_contact_name', 'emergency_contact_phone',
            'created_at', 'updated_at', 'created_by'
        ]
        read_only_fields = [
            'id', 'uni_id', 'student_id', 'admission_number', 'created_at', 'updated_at'
        ]


class IntakeReportingSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    intake_name = serializers.CharField(source='intake.season_name.name', read_only=True)

    class Meta:
        model = IntakeReporting
        fields = [
            'id', 'student', 'student_name', 'intake', 'intake_name', 'reported_at',
            'reporting_status', 'reporting_venue', 'reported_by', 'notes',
            'documents_verified', 'fees_paid', 'accommodation_assigned',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'reported_at', 'created_at', 'updated_at']


class ProgramIntakeSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source='program.name', read_only=True)
    intake_name = serializers.CharField(source='intake.season_name.name', read_only=True)
    university_name = serializers.CharField(source='intake.university.name', read_only=True)
    enrollment_percentage = serializers.SerializerMethodField()

    class Meta:
        model = ProgramIntake
        fields = [
            'id', 'program', 'program_name', 'intake', 'intake_name', 'university_name',
            'max_capacity', 'current_enrollment', 'enrollment_percentage',
            'application_fee', 'tuition_fee', 'is_active', 'is_accepting_applications',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_enrollment_percentage(self, obj):
        return obj.get_enrollment_percentage()


class ProgramRequirementSerializer(serializers.ModelSerializer):
    program_intake_name = serializers.CharField(source='program_intake.program.name', read_only=True)

    class Meta:
        model = ProgramRequirement
        fields = [
            'id', 'program_intake', 'program_intake_name', 'title', 'description',
            'requirement_type', 'priority_level', 'minimum_age', 'maximum_age',
            'minimum_gpa', 'minimum_percentage', 'required_documents', 'document_deadline',
            'language_requirements', 'notes', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MinimumReportingRequirementSerializer(serializers.ModelSerializer):
    program_intake_name = serializers.CharField(source='program_intake.program.name', read_only=True)

    class Meta:
        model = MinimumReportingRequirement
        fields = [
            'id', 'program_intake', 'program_intake_name', 'title', 'description',
            'category', 'required_documents', 'required_fees', 'required_actions',
            'deadline_date', 'can_report_without', 'auto_approve',
            'requires_manual_verification', 'verified_by_role', 'instructions',
            'notes', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudentReportingRequirementSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    requirement_title = serializers.CharField(source='reporting_requirement.title', read_only=True)
    completion_percentage = serializers.SerializerMethodField()

    class Meta:
        model = StudentReportingRequirement
        fields = [
            'id', 'student', 'student_name', 'reporting_requirement', 'requirement_title',
            'status', 'completion_date', 'verification_date', 'verified_by',
            'submitted_documents', 'submitted_fees', 'completed_actions',
            'verification_notes', 'rejection_reason', 'exemption_reason',
            'student_notes', 'staff_notes', 'completion_percentage',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_completion_percentage(self, obj):
        return obj.get_completion_percentage()


class IntakeAdmissionSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    program_name = serializers.CharField(source='program_intake.program.name', read_only=True)
    intake_name = serializers.CharField(source='program_intake.intake.season_name.name', read_only=True)
    university_name = serializers.CharField(source='program_intake.intake.university.name', read_only=True)

    class Meta:
        model = IntakeAdmission
        fields = [
            'id', 'uni_id', 'program_intake', 'application', 'user', 'user_name',
            'student', 'admission_status', 'admission_date', 'confirmation_date',
            'enrollment_date', 'confirmation_fee_amount', 'confirmation_fee_paid',
            'confirmation_fee_payment_date', 'confirmation_fee_receipt_number',
            'admission_grade', 'scholarship_awarded', 'scholarship_amount',
            'special_conditions', 'processed_by', 'admission_notes', 'student_notes',
            'program_name', 'intake_name', 'university_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


class ApplicationEmailTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationEmailTemplate
        fields = [
            'id', 'name', 'template_type', 'subject_template', 'body_template',
            'variables', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationNotificationSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    student_name = serializers.CharField(source='application.get_full_name', read_only=True)

    class Meta:
        model = ApplicationNotification
        fields = [
            'id', 'application', 'application_number', 'student_name',
            'notification_type', 'recipient_email', 'recipient_phone',
            'subject', 'message', 'delivery_method', 'delivery_status',
            'sent_at', 'delivered_at', 'failure_reason', 'retry_count',
            'max_retries', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ApplicationDeadlineSerializer(serializers.ModelSerializer):
    intake_name = serializers.CharField(source='intake.season_name.name', read_only=True)
    university_name = serializers.CharField(source='intake.university.name', read_only=True)
    days_remaining = serializers.SerializerMethodField()
    is_passed = serializers.SerializerMethodField()

    class Meta:
        model = ApplicationDeadline
        fields = [
            'id', 'intake', 'intake_name', 'university_name', 'deadline_type',
            'deadline_date', 'reminder_days', 'is_active', 'description',
            'instructions', 'created_by', 'days_remaining', 'is_passed',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_days_remaining(self, obj):
        return obj.get_days_remaining()

    def get_is_passed(self, obj):
        return obj.is_passed()


class ApplicationExtensionSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    student_name = serializers.CharField(source='application.get_full_name', read_only=True)
    deadline_type = serializers.CharField(source='deadline.get_deadline_type_display', read_only=True)

    class Meta:
        model = ApplicationExtension
        fields = [
            'id', 'application', 'application_number', 'student_name',
            'deadline', 'deadline_type', 'original_deadline', 'new_deadline',
            'reason', 'supporting_documents', 'status', 'requested_by',
            'approved_by', 'approval_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationAnalyticsSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source='program.name', read_only=True)
    intake_name = serializers.CharField(source='intake.season_name.name', read_only=True)
    university_name = serializers.CharField(source='intake.university.name', read_only=True)

    class Meta:
        model = ApplicationAnalytics
        fields = [
            'id', 'intake', 'intake_name', 'university_name', 'program', 'program_name',
            'date', 'total_applications', 'submitted_applications', 'under_review',
            'shortlisted', 'accepted', 'rejected', 'waitlisted', 'withdrawn',
            'conversion_rate', 'average_processing_time', 'total_application_fees',
            'total_confirmation_fees', 'male_applications', 'female_applications',
            'international_applications', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationDashboardSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = ApplicationDashboard
        fields = [
            'id', 'user', 'user_name', 'dashboard_type', 'name', 'widgets',
            'filters', 'is_default', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationBatchSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    application_count = serializers.SerializerMethodField()

    class Meta:
        model = ApplicationBatch
        fields = [
            'id', 'name', 'description', 'batch_type', 'applications',
            'status', 'created_by', 'created_by_name', 'processed_by',
            'processed_by_name', 'processed_at', 'results', 'error_log',
            'application_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_application_count(self, obj):
        return obj.get_application_count()


class ApplicationAutomationSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = ApplicationAutomation
        fields = [
            'id', 'name', 'description', 'automation_type', 'trigger_condition',
            'action_type', 'action_config', 'is_active', 'created_by',
            'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationIntegrationSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = ApplicationIntegration
        fields = [
            'id', 'name', 'integration_type', 'description', 'config',
            'status', 'is_active', 'last_sync', 'sync_status', 'error_log',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationWebhookSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    integration_name = serializers.CharField(source='integration.name', read_only=True)

    class Meta:
        model = ApplicationWebhook
        fields = [
            'id', 'application', 'application_number', 'integration',
            'integration_name', 'event_type', 'payload', 'status',
            'sent_at', 'response_status', 'response_body', 'retry_count',
            'max_retries', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

"""
Serializers for the admission models.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Program, Intake, Guardian, AcademicRecord, Application, 
    ApplicationDocument, ApplicationReview, Scholarship,
    ApplicationEmailTemplate, ApplicationNotification, ApplicationDeadline,
    ApplicationExtension, ApplicationAnalytics, ApplicationDashboard,
    ApplicationBatch, ApplicationAutomation, ApplicationIntegration,
    ApplicationWebhook, ProgramIntake, MinimumReportingRequirement,
    StudentReportingRequirement, ProgramIntakeFeeStructure,
    MinimumReportingRequirementFeeStructure, StudentReportingRequirementFeeStructure,
    UniversitySeasonName, Student, IntakeReporting, ProgramRequirement, IntakeAdmission,
    EnrollmentRequirement
)
from core.models import University

User = get_user_model()


class UniversitySeasonNameSerializer(serializers.ModelSerializer):
    """Serializer for UniversitySeasonName."""
    class Meta:
        model = UniversitySeasonName
        fields = ['id', 'name', 'season_type', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudentSerializer(serializers.ModelSerializer):
    """Serializer for Student."""
    class Meta:
        model = Student
        fields = ['id', 'uni_id', 'user', 'university', 'account', 'intake', 'student_id', 'created_by', 'created_at', 'updated_at']
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


class StudentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating students with comprehensive fields."""
    class Meta:
        model = Student
        fields = [
            'user', 'university', 'program', 'intake', 'status',
            'current_year', 'current_semester', 'phone_number', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'admission_grade', 'confirmation_fee_amount', 'confirmation_fee_paid',
            'scholarship_awarded', 'scholarship_amount', 'scholarship_type'
        ]
        read_only_fields = ['id', 'uni_id', 'student_id', 'admission_number', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Set created_by to the current user
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class IntakeReportingSerializer(serializers.ModelSerializer):
    """Serializer for IntakeReporting."""
    class Meta:
        model = IntakeReporting
        fields = ['id', 'student', 'intake', 'reported_at', 'reporting_status', 'reporting_venue', 'reported_by', 'notes', 'documents_verified', 'fees_paid', 'accommodation_assigned', 'created_at', 'updated_at']
        read_only_fields = ['id', 'reported_at', 'created_at', 'updated_at']


class ProgramSerializer(serializers.ModelSerializer):
    university = serializers.StringRelatedField(read_only=True)
    university_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Program
        fields = [
            'id', 'university', 'university_id', 'name', 'code', 'degree_type',
            'study_mode', 'duration_years', 'description', 'requirements',
            'tuition_fee', 'application_fee', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class IntakeSerializer(serializers.ModelSerializer):
    is_application_open = serializers.BooleanField(read_only=True)
    university_name = serializers.CharField(source='university.name', read_only=True)
    season_name_display = serializers.CharField(source='season_name.name', read_only=True)

    class Meta:
        model = Intake
        fields = [
            'id', 'uni_id', 'name', 'university', 'season_name', 'start_date', 'end_date',
            'application_start_date', 'application_end_date', 'registration_start_date',
            'registration_end_date', 'classes_start_date', 'classes_end_date',
            'max_capacity', 'current_enrollment', 'status', 'is_active',
            'description', 'notes', 'created_by', 'created_at', 'updated_at',
            'is_application_open', 'university_name', 'season_name_display'
        ]
        read_only_fields = ['id', 'uni_id', 'current_enrollment', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate date ordering and capacity constraints."""
        from django.utils import timezone
        from datetime import datetime
        
        # Validate date ordering: application_start_date < application_end_date < start_date < end_date
        application_start_date = data.get('application_start_date') or getattr(self.instance, 'application_start_date', None)
        application_end_date = data.get('application_end_date') or getattr(self.instance, 'application_end_date', None)
        start_date = data.get('start_date') or getattr(self.instance, 'start_date', None)
        end_date = data.get('end_date') or getattr(self.instance, 'end_date', None)
        
        if application_start_date and application_end_date:
            if application_start_date >= application_end_date:
                raise serializers.ValidationError({
                    'application_end_date': 'Application end date must be after application start date.'
                })
            
            if start_date:
                # Convert datetime to date for comparison if needed
                app_end_date = application_end_date.date() if isinstance(application_end_date, datetime) else application_end_date
                start_date_only = start_date.date() if isinstance(start_date, datetime) else start_date
                if app_end_date > start_date_only:
                    raise serializers.ValidationError({
                        'application_end_date': 'Application end date must be before or equal to intake start date.'
                    })
        
        if start_date and end_date:
            if start_date >= end_date:
                raise serializers.ValidationError({
                    'end_date': 'Intake end date must be after start date.'
                })
        
        # Validate registration dates if provided
        registration_start_date = data.get('registration_start_date') or getattr(self.instance, 'registration_start_date', None)
        registration_end_date = data.get('registration_end_date') or getattr(self.instance, 'registration_end_date', None)
        
        if registration_start_date and registration_end_date:
            if registration_start_date >= registration_end_date:
                raise serializers.ValidationError({
                    'registration_end_date': 'Registration end date must be after registration start date.'
                })
            
            if start_date and registration_start_date < start_date:
                raise serializers.ValidationError({
                    'registration_start_date': 'Registration start date must be on or after intake start date.'
                })
        
        # Validate classes dates if provided
        classes_start_date = data.get('classes_start_date') or getattr(self.instance, 'classes_start_date', None)
        classes_end_date = data.get('classes_end_date') or getattr(self.instance, 'classes_end_date', None)
        
        if classes_start_date and classes_end_date:
            if classes_start_date >= classes_end_date:
                raise serializers.ValidationError({
                    'classes_end_date': 'Classes end date must be after classes start date.'
                })
            
            if start_date and classes_start_date < start_date:
                raise serializers.ValidationError({
                    'classes_start_date': 'Classes start date must be on or after intake start date.'
                })
        
        # Validate capacity constraints
        max_capacity = data.get('max_capacity') or getattr(self.instance, 'max_capacity', None)
        current_enrollment = getattr(self.instance, 'current_enrollment', 0) if self.instance else 0
        
        if max_capacity is not None and max_capacity <= 0:
            raise serializers.ValidationError({
                'max_capacity': 'Maximum capacity must be greater than 0.'
            })
        
        if max_capacity is not None and current_enrollment > max_capacity:
            raise serializers.ValidationError({
                'max_capacity': f'Maximum capacity ({max_capacity}) cannot be less than current enrollment ({current_enrollment}).'
            })
        
        return data


class GuardianSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guardian
        fields = [
            'id', 'full_name', 'relationship', 'email', 'phone_number',
            'address', 'occupation', 'employer', 'annual_income', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AcademicRecordSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    verified_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = AcademicRecord
        fields = [
            'id', 'user', 'institution_name', 'certificate_type', 'year_of_completion',
            'gpa', 'total_marks', 'obtained_marks', 'percentage', 'transcript_file',
            'certificate_file', 'is_verified', 'verified_by', 'verified_at', 'created_at'
        ]
        read_only_fields = ['id', 'verified_by', 'verified_at', 'created_at']


class ApplicationDocumentSerializer(serializers.ModelSerializer):
    verified_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = ApplicationDocument
        fields = [
            'id', 'document_type', 'file', 'description', 'is_verified',
            'verified_by', 'verified_at', 'uploaded_at'
        ]
        read_only_fields = ['id', 'verified_by', 'verified_at', 'uploaded_at']


class ApplicationReviewSerializer(serializers.ModelSerializer):
    reviewer = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = ApplicationReview
        fields = [
            'id', 'reviewer', 'review_date', 'academic_score', 'interview_score',
            'overall_score', 'recommendation', 'comments', 'is_final_review'
        ]
        read_only_fields = ['id', 'reviewer', 'review_date']


class ScholarshipSerializer(serializers.ModelSerializer):
    approved_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Scholarship
        fields = [
            'id', 'scholarship_type', 'amount', 'percentage', 'description',
            'requirements', 'is_approved', 'approved_by', 'approved_at', 'created_at'
        ]
        read_only_fields = ['id', 'approved_by', 'approved_at', 'created_at']


class ApplicationSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    university = serializers.StringRelatedField(read_only=True)
    program = ProgramSerializer(read_only=True)
    intake = IntakeSerializer(read_only=True)
    guardian = GuardianSerializer(read_only=True)
    documents = ApplicationDocumentSerializer(many=True, read_only=True)
    reviews = ApplicationReviewSerializer(many=True, read_only=True)
    scholarships = ScholarshipSerializer(many=True, read_only=True)
    
    # Write-only fields for creating/updating
    university_id = serializers.UUIDField(write_only=True)
    program_id = serializers.UUIDField(write_only=True)
    intake_id = serializers.UUIDField(write_only=True)
    guardian_id = serializers.UUIDField(write_only=True, required=False)
    preferred_program_id = serializers.UUIDField(write_only=True)
    alternative_program_1_id = serializers.UUIDField(write_only=True, required=False)
    alternative_program_2_id = serializers.UUIDField(write_only=True, required=False)
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'user', 'university', 'university_id',
            'program', 'program_id', 'intake', 'intake_id', 'guardian', 'guardian_id',
            'first_name', 'middle_name', 'last_name', 'full_name', 'date_of_birth',
            'gender', 'nationality', 'national_id', 'passport_number', 'phone_number',
            'email', 'address', 'city', 'state', 'country', 'postal_code',
            'profile_photo', 'preferred_program', 'preferred_program_id',
            'alternative_program_1', 'alternative_program_1_id',
            'alternative_program_2', 'alternative_program_2_id', 'status',
            'submission_date', 'review_date', 'decision_date', 'reviewed_by',
            'notes', 'application_fee_paid', 'payment_reference', 'payment_date',
            'payment_method', 'documents', 'reviews', 'scholarships',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'application_number', 'submission_date', 'review_date',
            'decision_date', 'reviewed_by', 'created_at', 'updated_at'
        ]

    def create(self, validated_data):
        # Handle related objects
        university_id = validated_data.pop('university_id')
        program_id = validated_data.pop('program_id')
        intake_id = validated_data.pop('intake_id')
        guardian_id = validated_data.pop('guardian_id', None)
        preferred_program_id = validated_data.pop('preferred_program_id')
        alternative_program_1_id = validated_data.pop('alternative_program_1_id', None)
        alternative_program_2_id = validated_data.pop('alternative_program_2_id', None)
        
        # Set the user from the request
        validated_data['user'] = self.context['request'].user
        
        # Set related objects
        validated_data['university'] = University.objects.get(id=university_id)
        validated_data['program'] = Program.objects.get(id=program_id)
        validated_data['intake'] = Intake.objects.get(id=intake_id)
        validated_data['preferred_program'] = Program.objects.get(id=preferred_program_id)
        
        if guardian_id:
            validated_data['guardian'] = Guardian.objects.get(id=guardian_id)
        if alternative_program_1_id:
            validated_data['alternative_program_1'] = Program.objects.get(id=alternative_program_1_id)
        if alternative_program_2_id:
            validated_data['alternative_program_2'] = Program.objects.get(id=alternative_program_2_id)
        
        return super().create(validated_data)


class ApplicationCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating applications."""
    guardian_data = GuardianSerializer(write_only=True, required=False)
    academic_records_data = AcademicRecordSerializer(many=True, write_only=True, required=False)
    
    # Define ID fields as write-only fields
    university_id = serializers.UUIDField(write_only=True)
    program_id = serializers.UUIDField(write_only=True)
    intake_id = serializers.UUIDField(write_only=True)
    preferred_program_id = serializers.UUIDField(write_only=True)
    alternative_program_1_id = serializers.UUIDField(write_only=True, required=False)
    alternative_program_2_id = serializers.UUIDField(write_only=True, required=False)
    
    class Meta:
        model = Application
        fields = [
            'university_id', 'program_id', 'intake_id', 'preferred_program_id',
            'alternative_program_1_id', 'alternative_program_2_id',
            'first_name', 'middle_name', 'last_name', 'date_of_birth', 'gender',
            'nationality', 'national_id', 'passport_number', 'phone_number',
            'email', 'address', 'city', 'state', 'country', 'postal_code',
            'profile_photo', 'guardian_data', 'academic_records_data'
        ]

    def validate(self, data):
        # Convert ID fields to model instances
        if 'university_id' in data:
            from core.models import University
            university_id = data.pop('university_id')
            data['university'] = University.objects.get(id=university_id)
        
        if 'program_id' in data:
            program_id = data.pop('program_id')
            data['program'] = Program.objects.get(id=program_id)
        
        if 'intake_id' in data:
            intake_id = data.pop('intake_id')
            data['intake'] = Intake.objects.get(id=intake_id)
        
        if 'preferred_program_id' in data:
            preferred_program_id = data.pop('preferred_program_id')
            data['preferred_program'] = Program.objects.get(id=preferred_program_id)
        
        if 'alternative_program_1_id' in data:
            alt1_id = data.pop('alternative_program_1_id')
            data['alternative_program_1'] = Program.objects.get(id=alt1_id)
        
        if 'alternative_program_2_id' in data:
            alt2_id = data.pop('alternative_program_2_id')
            data['alternative_program_2'] = Program.objects.get(id=alt2_id)
        
        # Validate that ProgramIntake exists and is accepting applications
        if 'program' in data and 'intake' in data:
            from .models import ProgramIntake
            
            program_intake = ProgramIntake.objects.filter(
                program=data['program'],
                intake=data['intake'],
                is_active=True
            ).first()
            
            if not program_intake:
                raise serializers.ValidationError({
                    'program': 'This program is not available for the selected intake. Please ensure ProgramIntake is created and active.'
                })
            
            # Check if program intake is accepting applications
            if not program_intake.is_accepting_applications:
                raise serializers.ValidationError({
                    'program': 'This program is not currently accepting applications for this intake.'
                })
            
            # Check if intake application period is open
            if not program_intake.intake.is_application_open():
                raise serializers.ValidationError({
                    'intake': 'The application period for this intake is closed. Please check the application dates.'
                })
        
        return data

    def create(self, validated_data):
        guardian_data = validated_data.pop('guardian_data', None)
        academic_records_data = validated_data.pop('academic_records_data', [])
        
        # Set the user from the context
        validated_data['user'] = self.context['request'].user
        
        # Create guardian if provided
        if guardian_data:
            guardian = Guardian.objects.create(user=self.context['request'].user, **guardian_data)
            validated_data['guardian'] = guardian
        
        # Create application
        application = super().create(validated_data)
        
        # Create academic records
        for record_data in academic_records_data:
            AcademicRecord.objects.create(user=self.context['request'].user, **record_data)
        
        return application


# =============================================================================
# COMMUNICATION & NOTIFICATION SERIALIZERS
# =============================================================================

class ApplicationEmailTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationEmailTemplate
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class ApplicationNotificationSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    student_name = serializers.CharField(source='application.get_full_name', read_only=True)
    
    class Meta:
        model = ApplicationNotification
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


# =============================================================================
# DEADLINE MANAGEMENT SERIALIZERS
# =============================================================================

class ApplicationDeadlineSerializer(serializers.ModelSerializer):
    intake_name = serializers.CharField(source='intake.__str__', read_only=True)
    days_remaining = serializers.SerializerMethodField()
    is_passed = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationDeadline
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_days_remaining(self, obj):
        return obj.get_days_remaining()
    
    def get_is_passed(self, obj):
        return obj.is_passed()


class ApplicationExtensionSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    deadline_type = serializers.CharField(source='deadline.get_deadline_type_display', read_only=True)
    can_be_approved = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationExtension
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_can_be_approved(self, obj):
        return obj.can_be_approved()


# =============================================================================
# ANALYTICS & REPORTING SERIALIZERS
# =============================================================================

class ApplicationAnalyticsSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source='program.name', read_only=True)
    intake_name = serializers.CharField(source='intake.__str__', read_only=True)
    conversion_rate_calculated = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationAnalytics
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_conversion_rate_calculated(self, obj):
        return obj.calculate_conversion_rate()


class ApplicationDashboardSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = ApplicationDashboard
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


# =============================================================================
# BATCH PROCESSING SERIALIZERS
# =============================================================================

class ApplicationBatchSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    application_count = serializers.SerializerMethodField()
    can_be_processed = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationBatch
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_application_count(self, obj):
        return obj.get_application_count()
    
    def get_can_be_processed(self, obj):
        return obj.can_be_processed()


class ApplicationAutomationSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ApplicationAutomation
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


# =============================================================================
# INTEGRATION SERIALIZERS
# =============================================================================

class ApplicationIntegrationSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    can_sync = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationIntegration
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_can_sync(self, obj):
        return obj.can_sync()


class ApplicationWebhookSerializer(serializers.ModelSerializer):
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    integration_name = serializers.CharField(source='integration.name', read_only=True)
    can_retry = serializers.SerializerMethodField()
    
    class Meta:
        model = ApplicationWebhook
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


# =============================================================================
# ENHANCED APPLICATION SERIALIZER
# =============================================================================

class ApplicationDetailSerializer(ApplicationSerializer):
    """Enhanced application serializer with additional computed fields."""
    completion_percentage = serializers.SerializerMethodField()
    required_documents = serializers.SerializerMethodField()
    uploaded_documents = serializers.SerializerMethodField()
    missing_documents = serializers.SerializerMethodField()
    can_be_submitted = serializers.SerializerMethodField()
    processing_time = serializers.SerializerMethodField()
    application_statistics = serializers.SerializerMethodField()
    
    class Meta(ApplicationSerializer.Meta):
        fields = ApplicationSerializer.Meta.fields + [
            'completion_percentage', 'required_documents', 'uploaded_documents',
            'missing_documents', 'can_be_submitted', 'processing_time',
            'application_statistics'
        ]
    
    def get_completion_percentage(self, obj):
        return obj.calculate_completion_percentage()
    
    def get_required_documents(self, obj):
        return obj.get_required_documents()
    
    def get_uploaded_documents(self, obj):
        return obj.get_uploaded_documents()
    
    def get_missing_documents(self, obj):
        return obj.get_missing_documents()
    
    def get_can_be_submitted(self, obj):
        return obj.can_be_submitted()
    
    def get_processing_time(self, obj):
        return obj.get_processing_time()
    
    def get_application_statistics(self, obj):
        return obj.get_application_statistics()


# =============================================================================
# ENHANCED INTAKE SERIALIZER
# =============================================================================

class IntakeDetailSerializer(IntakeSerializer):
    """Enhanced intake serializer with additional computed fields."""
    application_statistics = serializers.SerializerMethodField()
    capacity_utilization = serializers.SerializerMethodField()
    program_statistics = serializers.SerializerMethodField()
    deadline_summary = serializers.SerializerMethodField()
    days_remaining = serializers.SerializerMethodField()
    
    class Meta(IntakeSerializer.Meta):
        fields = IntakeSerializer.Meta.fields + [
            'application_statistics', 'capacity_utilization', 'program_statistics',
            'deadline_summary', 'days_remaining'
        ]
    
    def get_application_statistics(self, obj):
        return obj.get_application_statistics()
    
    def get_capacity_utilization(self, obj):
        return obj.get_capacity_utilization()
    
    def get_program_statistics(self, obj):
        return obj.get_program_statistics()
    
    def get_deadline_summary(self, obj):
        return obj.get_deadline_summary()
    
    def get_days_remaining(self, obj):
        return obj.get_days_remaining()


# =============================================================================
# FEE STRUCTURE RELATIONSHIP SERIALIZERS
# =============================================================================

class ProgramIntakeFeeStructureSerializer(serializers.ModelSerializer):
    program_intake = serializers.StringRelatedField(read_only=True)
    fee_structure = serializers.StringRelatedField(read_only=True)
    program_intake_id = serializers.UUIDField(write_only=True)
    fee_structure_id = serializers.UUIDField(write_only=True)
    effective_amount = serializers.SerializerMethodField()
    effective_due_date = serializers.SerializerMethodField()
    is_due = serializers.SerializerMethodField()

    class Meta:
        model = ProgramIntakeFeeStructure
        fields = [
            'id', 'program_intake', 'program_intake_id', 'fee_structure', 'fee_structure_id',
            'payment_timing', 'is_mandatory', 'is_waivable', 'waiver_conditions',
            'amount_override', 'discount_percentage', 'due_date_override', 'grace_period_days',
            'notes', 'is_active', 'effective_amount', 'effective_due_date', 'is_due',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_effective_amount(self, obj):
        """Get the effective amount after overrides and discounts."""
        return obj.get_effective_amount()

    def get_effective_due_date(self, obj):
        """Get the effective due date after overrides."""
        return obj.get_effective_due_date()

    def get_is_due(self, obj):
        """Check if this fee is due."""
        return obj.is_due()


class MinimumReportingRequirementFeeStructureSerializer(serializers.ModelSerializer):
    reporting_requirement = serializers.StringRelatedField(read_only=True)
    fee_structure = serializers.StringRelatedField(read_only=True)
    reporting_requirement_id = serializers.UUIDField(write_only=True)
    fee_structure_id = serializers.UUIDField(write_only=True)
    effective_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = MinimumReportingRequirementFeeStructure
        fields = [
            'id', 'reporting_requirement', 'reporting_requirement_id', 'fee_structure', 'fee_structure_id',
            'is_mandatory', 'is_waivable', 'waiver_conditions', 'amount_override', 'discount_percentage',
            'notes', 'is_active', 'effective_amount', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudentReportingRequirementFeeStructureSerializer(serializers.ModelSerializer):
    student_reporting_requirement = serializers.StringRelatedField(read_only=True)
    fee_structure = serializers.StringRelatedField(read_only=True)
    student_reporting_requirement_id = serializers.UUIDField(write_only=True)
    fee_structure_id = serializers.UUIDField(write_only=True)
    waived_by = serializers.StringRelatedField(read_only=True)
    exempted_by = serializers.StringRelatedField(read_only=True)
    is_paid = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    can_report = serializers.BooleanField(read_only=True)

    class Meta:
        model = StudentReportingRequirementFeeStructure
        fields = [
            'id', 'student_reporting_requirement', 'student_reporting_requirement_id',
            'fee_structure', 'fee_structure_id', 'payment_status', 'required_amount',
            'paid_amount', 'balance_amount', 'payment_due_date', 'payment_date',
            'payment_reference', 'is_waived', 'waiver_reason', 'waived_by', 'waived_date',
            'is_exempted', 'exemption_reason', 'exempted_by', 'exempted_date',
            'notes', 'is_paid', 'is_overdue', 'can_report', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_required_amount(self, value):
        """Validate that required amount is positive."""
        if value <= 0:
            raise serializers.ValidationError("Required amount must be positive.")
        return value

    def validate_paid_amount(self, value):
        """Validate that paid amount is not negative."""
        if value < 0:
            raise serializers.ValidationError("Paid amount cannot be negative.")
        return value


# =============================================================================
# ENHANCED SERIALIZERS WITH FEE STRUCTURE SUPPORT
# =============================================================================

class ProgramIntakeSerializer(serializers.ModelSerializer):
    program = serializers.StringRelatedField(read_only=True)
    intake = serializers.StringRelatedField(read_only=True)
    program_id = serializers.UUIDField(write_only=True)
    intake_id = serializers.UUIDField(write_only=True)
    enrollment_percentage = serializers.FloatField(read_only=True)
    is_application_open = serializers.BooleanField(read_only=True)
    fee_structures = ProgramIntakeFeeStructureSerializer(many=True, read_only=True)
    total_fee_amount = serializers.SerializerMethodField()

    class Meta:
        model = ProgramIntake
        fields = [
            'id', 'program', 'program_id', 'intake', 'intake_id', 'max_capacity',
            'current_enrollment', 'application_fee', 'tuition_fee', 'is_active',
            'is_accepting_applications', 'notes', 'enrollment_percentage',
            'is_application_open', 'fee_structures', 'total_fee_amount',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate capacity constraints and fee amounts."""
        # Validate capacity constraints
        max_capacity = data.get('max_capacity') or getattr(self.instance, 'max_capacity', None)
        current_enrollment = getattr(self.instance, 'current_enrollment', 0) if self.instance else 0
        
        if max_capacity is not None:
            if max_capacity <= 0:
                raise serializers.ValidationError({
                    'max_capacity': 'Maximum capacity must be greater than 0.'
                })
            
            if current_enrollment > max_capacity:
                raise serializers.ValidationError({
                    'max_capacity': f'Maximum capacity ({max_capacity}) cannot be less than current enrollment ({current_enrollment}).'
                })
        
        # Validate fee amounts if provided
        application_fee = data.get('application_fee')
        if application_fee is not None and application_fee < 0:
            raise serializers.ValidationError({
                'application_fee': 'Application fee cannot be negative.'
            })
        
        tuition_fee = data.get('tuition_fee')
        if tuition_fee is not None and tuition_fee < 0:
            raise serializers.ValidationError({
                'tuition_fee': 'Tuition fee cannot be negative.'
            })
        
        return data

    def get_total_fee_amount(self, obj):
        """Get total fee amount for this program intake."""
        return obj.get_total_fee_amount()


class MinimumReportingRequirementSerializer(serializers.ModelSerializer):
    program_intake = serializers.StringRelatedField(read_only=True)
    program_intake_id = serializers.UUIDField(write_only=True)
    is_deadline_passed = serializers.BooleanField(read_only=True)
    fee_structures = MinimumReportingRequirementFeeStructureSerializer(many=True, read_only=True)
    total_fee_amount = serializers.SerializerMethodField()

    class Meta:
        model = MinimumReportingRequirement
        fields = [
            'id', 'program_intake', 'program_intake_id', 'title', 'description',
            'category', 'required_documents', 'required_fees', 'required_actions',
            'deadline_date', 'can_report_without', 'auto_approve',
            'requires_manual_verification', 'verified_by_role', 'instructions',
            'notes', 'is_active', 'is_deadline_passed', 'fee_structures',
            'total_fee_amount', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_fee_amount(self, obj):
        """Get total fee amount for this reporting requirement."""
        return obj.get_total_fee_amount()


class ProgramRequirementSerializer(serializers.ModelSerializer):
    """Serializer for ProgramRequirement."""
    program_intake = serializers.StringRelatedField(read_only=True)
    program_intake_id = serializers.UUIDField(write_only=True)
    is_mandatory = serializers.BooleanField(read_only=True)
    is_age_requirement_met = serializers.SerializerMethodField()
    is_gpa_requirement_met = serializers.SerializerMethodField()
    is_percentage_requirement_met = serializers.SerializerMethodField()

    class Meta:
        model = ProgramRequirement
        fields = [
            'id', 'program_intake', 'program_intake_id', 'title', 'description',
            'requirement_type', 'priority_level', 'minimum_age', 'maximum_age',
            'minimum_gpa', 'minimum_percentage', 'required_documents',
            'document_deadline', 'language_requirements', 'notes', 'is_active',
            'is_mandatory', 'is_age_requirement_met', 'is_gpa_requirement_met',
            'is_percentage_requirement_met', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_mandatory(self, obj):
        """Check if requirement is mandatory."""
        return obj.is_mandatory()

    def get_is_age_requirement_met(self, obj):
        """Check if age requirement is met (requires age parameter)."""
        age = self.context.get('age')
        if age is not None:
            return obj.is_age_requirement_met(age)
        return None

    def get_is_gpa_requirement_met(self, obj):
        """Check if GPA requirement is met (requires gpa parameter)."""
        gpa = self.context.get('gpa')
        if gpa is not None:
            return obj.is_gpa_requirement_met(gpa)
        return None

    def get_is_percentage_requirement_met(self, obj):
        """Check if percentage requirement is met (requires percentage parameter)."""
        percentage = self.context.get('percentage')
        if percentage is not None:
            return obj.is_percentage_requirement_met(percentage)
        return None


class EnrollmentRequirementSerializer(serializers.ModelSerializer):
    """Serializer for EnrollmentRequirement."""
    program = serializers.StringRelatedField(read_only=True)
    program_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = EnrollmentRequirement
        fields = [
            'id', 'program', 'program_id', 'requirement_type', 'title', 'description',
            'is_mandatory', 'deadline_days', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class IntakeAdmissionSerializer(serializers.ModelSerializer):
    """Serializer for IntakeAdmission."""
    program_intake_id = serializers.UUIDField(write_only=True)
    user_id = serializers.UUIDField(write_only=True)
    student_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    processed_by_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    program_intake = serializers.StringRelatedField(read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    student = serializers.StringRelatedField(read_only=True)
    processed_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = IntakeAdmission
        fields = [
            'id', 'uni_id', 'program_intake', 'program_intake_id', 'user', 'user_id',
            'student', 'student_id', 'admission_status', 'admission_date', 'confirmation_date',
            'enrollment_date', 'confirmation_fee_amount', 'confirmation_fee_paid',
            'confirmation_fee_payment_date', 'confirmation_fee_receipt_number',
            'admission_grade', 'scholarship_awarded', 'scholarship_amount',
            'special_conditions', 'processed_by', 'processed_by_id',
            'admission_notes', 'student_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


class StudentReportingRequirementSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    reporting_requirement = serializers.StringRelatedField(read_only=True)
    verified_by = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    reporting_requirement_id = serializers.UUIDField(write_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    can_report = serializers.BooleanField(read_only=True)
    completion_percentage = serializers.FloatField(read_only=True)
    missing_items = serializers.ListField(read_only=True)
    fee_structures = StudentReportingRequirementFeeStructureSerializer(many=True, read_only=True)
    total_fee_amount = serializers.SerializerMethodField()
    total_paid_amount = serializers.SerializerMethodField()
    total_balance_amount = serializers.SerializerMethodField()
    can_report_with_fees = serializers.BooleanField(read_only=True)

    class Meta:
        model = StudentReportingRequirement
        fields = [
            'id', 'student', 'student_id', 'reporting_requirement', 'reporting_requirement_id',
            'status', 'completion_date', 'verification_date', 'verified_by',
            'submitted_documents', 'submitted_fees', 'completed_actions',
            'verification_notes', 'rejection_reason', 'exemption_reason',
            'student_notes', 'staff_notes', 'is_completed', 'is_verified',
            'can_report', 'completion_percentage', 'missing_items', 'fee_structures',
            'total_fee_amount', 'total_paid_amount', 'total_balance_amount',
            'can_report_with_fees', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_fee_amount(self, obj):
        """Get total fee amount for this student reporting requirement."""
        return obj.get_total_fee_amount()

    def get_total_paid_amount(self, obj):
        """Get total paid amount for this student reporting requirement."""
        return obj.get_total_paid_amount()

    def get_total_balance_amount(self, obj):
        """Get total balance amount for this student reporting requirement."""
        return obj.get_total_balance_amount()

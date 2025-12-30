"""
Enhanced API Serializers with Nested Relationships, Validation, and Computed Fields
This file contains improved serializers that address the issues identified in the analysis.
"""
from rest_framework import serializers
from django.utils import timezone
from django.db import models
from academics.models import (
    FacultyOrganizational, School, Department, Faculty, FacultyRank, 
    FacultyAppointment, DepartmentLeadership, ResearchGroup, Course, CoursePrerequisite, PrerequisiteRule,
    CoursePrerequisiteGroup, CoursePrerequisiteItem, Corequisite,
    CourseEquivalency, CourseCrossListing, CourseLearningOutcome,
    CourseMaterial, PlacementTest, PrerequisiteWaiver, PrerequisiteCheck,
    OfficeHours, ProgramVersion, Concentration, ProgramConcentration,
    AcademicPlan, PlanCourse, RequirementCategory, DegreeRequirement,
    CourseRequirement, CreditRequirement, GPARequirement, SpecialRequirement,
    TransferInstitution, CourseArticulation, TransferCredit, DegreeAudit,
    AuditRequirementStatus, WhatIfAnalysis, AcademicYear, AcademicTerm,
    AcademicCalendar, Holiday, ImportantDate, RegistrationPeriod,
    AddDropPeriod, WithdrawalPeriod, ExamPeriod, GradingPeriod,
    EnrollmentWindow, AcademicEvent, Building, Room, TimeBlock,
    CourseOffering, CourseSection, MeetingPattern, FacultyAssignment,
    RoomAssignment, SpecialSchedule, SectionEnrollment, Waitlist,
    EnrollmentCapacity, ScheduleConflict, RegistrationCart, CartItem,
    RegistrationHold, CoursePermission, RegistrationAppointment,
    RegistrationStatus, RegistrationHistory, RegistrationAttempt,
    StudentSchedule, ScheduleValidation, DegreeProgress,
    EnrollmentVerification, GradeScale, GradeScheme, GradeSubmission,
    GradeChange, IncompleteGrade, AcademicStanding, Assessment,
    AssessmentSubmission, DataMigration, MigrationLog, DataValidation,
    IntegrationMapping, DataImport, ExternalSystem, SyncOperation
)


# =====================================================================
# NESTED SERIALIZERS (for read-only display of related objects)
# =====================================================================

class SchoolNestedSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested School display"""
    class Meta:
        model = School
        fields = ['id', 'name', 'code']
        read_only_fields = fields


class DepartmentNestedSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested Department display"""
    school = SchoolNestedSerializer(read_only=True)
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'school']
        read_only_fields = fields


class FacultyNestedSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested Faculty display"""
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Faculty
        fields = ['id', 'full_name', 'email', 'current_rank']
        read_only_fields = fields
    
    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"


class CourseNestedSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested Course display"""
    full_code = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = ['id', 'code', 'title', 'full_code', 'credits']
        read_only_fields = fields
    
    def get_full_code(self, obj):
        return f"{obj.department.code}-{obj.code}"


# =====================================================================
# ENHANCED SERIALIZERS (with validation and computed fields)
# =====================================================================

class FacultyOrganizationalSerializer(serializers.ModelSerializer):
    """Enhanced Faculty Organizational serializer with nested relationships"""
    dean = FacultyNestedSerializer(read_only=True)
    dean_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    school_count = serializers.SerializerMethodField()
    department_count = serializers.SerializerMethodField()
    
    class Meta:
        model = FacultyOrganizational
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_school_count(self, obj):
        return obj.schools.count()
    
    def get_department_count(self, obj):
        # Count departments through schools
        total = 0
        for school in obj.schools.all():
            total += school.departments.count()
        return total
    
    def validate_code(self, value):
        """Ensure code is uppercase"""
        return value.upper()
    
    def validate(self, data):
        """Cross-field validation"""
        from django.utils import timezone
        if data.get('established_date') and data['established_date'] > timezone.now().date():
            raise serializers.ValidationError({
                'established_date': 'Established date cannot be in the future.'
            })
        return data


class SchoolSerializer(serializers.ModelSerializer):
    """Enhanced School serializer with nested relationships"""
    dean = FacultyNestedSerializer(read_only=True)
    dean_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    faculty_code = serializers.CharField(source='faculty.code', read_only=True)
    faculty_id = serializers.UUIDField(source='faculty.id', read_only=True)
    department_count = serializers.SerializerMethodField()
    
    class Meta:
        model = School
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_department_count(self, obj):
        return obj.departments.count()
    
    def validate_code(self, value):
        """Ensure code is uppercase"""
        return value.upper()
    
    def validate(self, data):
        """Cross-field validation"""
        if data.get('established_date') and data['established_date'] > timezone.now().date():
            raise serializers.ValidationError({
                'established_date': 'Established date cannot be in the future.'
            })
        return data


class DepartmentSerializer(serializers.ModelSerializer):
    """Enhanced Department serializer with nested relationships"""
    school = SchoolNestedSerializer(read_only=True)
    school_id = serializers.UUIDField(write_only=True)
    chair = FacultyNestedSerializer(read_only=True)
    chair_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    course_count = serializers.SerializerMethodField()
    faculty_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_course_count(self, obj):
        return obj.courses.filter(is_active=True).count()
    
    def get_faculty_count(self, obj):
        return obj.appointments.filter(is_active=True).count()
    
    def validate_code(self, value):
        """Ensure code is uppercase"""
        return value.upper()


class CourseSerializer(serializers.ModelSerializer):
    """Enhanced Course serializer with nested relationships and validation"""
    department = DepartmentNestedSerializer(read_only=True)
    department_id = serializers.UUIDField(write_only=True)
    full_code = serializers.SerializerMethodField()
    is_variable_credit_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_full_code(self, obj):
        return f"{obj.department.code}-{obj.code}"
    
    def get_is_variable_credit_display(self, obj):
        if obj.is_variable_credit:
            return f"{obj.min_credits}-{obj.max_credits} credits"
        return f"{obj.credits} credits"
    
    def validate(self, data):
        """Cross-field validation"""
        # Validate variable credit courses
        if data.get('is_variable_credit'):
            if not data.get('min_credits') or not data.get('max_credits'):
                raise serializers.ValidationError({
                    'is_variable_credit': 'Variable credit courses must have min_credits and max_credits.'
                })
            if data['min_credits'] >= data['max_credits']:
                raise serializers.ValidationError({
                    'min_credits': 'Minimum credits must be less than maximum credits.'
                })
        
        # Validate dates
        if data.get('effective_date') and data.get('end_date'):
            if data['effective_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'effective_date': 'Effective date must be before end date.'
                })
        
        return data


class CourseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for course listings (without full description)"""
    department_name = serializers.CharField(source='department.name', read_only=True)
    full_code = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = ['id', 'code', 'title', 'full_code', 'department_name', 'credits', 'level', 'is_active']
        read_only_fields = fields
    
    def get_full_code(self, obj):
        return f"{obj.department.code}-{obj.code}"


# =====================================================================
# PHASE 2: CURRICULUM MANAGEMENT
# =====================================================================

class ProgramVersionSerializer(serializers.ModelSerializer):
    """Enhanced ProgramVersion serializer with validation"""
    program_name = serializers.CharField(source='program.name', read_only=True)
    is_currently_active = serializers.SerializerMethodField()

    class Meta:
        model = ProgramVersion
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_currently_active(self, obj):
        today = timezone.now().date()
        if obj.end_date:
            return obj.is_active and obj.effective_date <= today <= obj.end_date
        return obj.is_active and obj.effective_date <= today

    def validate(self, data):
        """Validate date ranges and GPA"""
        if data.get('effective_date') and data.get('end_date'):
            if data['effective_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'effective_date': 'Effective date must be before end date.'
                })

        if data.get('minimum_gpa'):
            if data['minimum_gpa'] < 0 or data['minimum_gpa'] > 4.0:
                raise serializers.ValidationError({
                    'minimum_gpa': 'GPA must be between 0.0 and 4.0.'
                })

        return data


class ConcentrationSerializer(serializers.ModelSerializer):
    """Enhanced Concentration serializer"""
    program_count = serializers.SerializerMethodField()

    class Meta:
        model = Concentration
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_program_count(self, obj):
        return obj.program_concentrations.count()

    def validate(self, data):
        """Validate credit requirements"""
        if data.get('minimum_credits') and data.get('maximum_credits'):
            if data['minimum_credits'] > data['maximum_credits']:
                raise serializers.ValidationError({
                    'minimum_credits': 'Minimum credits cannot exceed maximum credits.'
                })
        return data


# =====================================================================
# PHASE 3: ACADEMIC CALENDAR & TERMS
# =====================================================================

class AcademicTermSerializer(serializers.ModelSerializer):
    """Enhanced AcademicTerm serializer with computed fields"""
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    is_current = serializers.SerializerMethodField()
    duration_days = serializers.SerializerMethodField()

    class Meta:
        model = AcademicTerm
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_current(self, obj):
        today = timezone.now().date()
        return obj.start_date <= today <= obj.end_date

    def get_duration_days(self, obj):
        return (obj.end_date - obj.start_date).days

    def validate(self, data):
        """Validate date ranges"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'start_date': 'Start date must be before end date.'
                })

        if data.get('registration_start') and data.get('registration_end'):
            if data['registration_start'] >= data['registration_end']:
                raise serializers.ValidationError({
                    'registration_start': 'Registration start must be before registration end.'
                })

        return data


# =====================================================================
# PHASE 4: COURSE OFFERING & SCHEDULING
# =====================================================================

class CourseSectionSerializer(serializers.ModelSerializer):
    """Enhanced CourseSection serializer with enrollment info"""
    course = CourseNestedSerializer(read_only=True)
    course_id = serializers.UUIDField(write_only=True)
    term_name = serializers.CharField(source='term.name', read_only=True)
    enrollment_count = serializers.SerializerMethodField()
    available_seats = serializers.SerializerMethodField()
    is_full = serializers.SerializerMethodField()

    class Meta:
        model = CourseSection
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_enrollment_count(self, obj):
        return obj.enrollments.filter(status='enrolled').count()

    def get_available_seats(self, obj):
        enrolled = self.get_enrollment_count(obj)
        return max(0, obj.max_enrollment - enrolled)

    def get_is_full(self, obj):
        return self.get_enrollment_count(obj) >= obj.max_enrollment

    def validate(self, data):
        """Validate enrollment limits"""
        if data.get('max_enrollment') and data.get('min_enrollment'):
            if data['min_enrollment'] > data['max_enrollment']:
                raise serializers.ValidationError({
                    'min_enrollment': 'Minimum enrollment cannot exceed maximum enrollment.'
                })
        return data


# =====================================================================
# PHASE 6: GRADING & ASSESSMENT
# =====================================================================

class GradeSubmissionSerializer(serializers.ModelSerializer):
    """Enhanced GradeSubmission serializer with validation"""
    student_name = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    grade_display = serializers.SerializerMethodField()

    class Meta:
        model = GradeSubmission
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'submitted_at', 'approved_at']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_course_code(self, obj):
        return f"{obj.section.course.department.code}-{obj.section.course.code}"

    def get_grade_display(self, obj):
        if obj.grade_scheme:
            return obj.grade_scheme.grade
        return obj.numeric_grade

    def validate(self, data):
        """Validate grade values"""
        if data.get('numeric_grade'):
            if data['numeric_grade'] < 0 or data['numeric_grade'] > 100:
                raise serializers.ValidationError({
                    'numeric_grade': 'Numeric grade must be between 0 and 100.'
                })

        # Ensure either grade_scheme or numeric_grade is provided
        if not data.get('grade_scheme') and not data.get('numeric_grade'):
            raise serializers.ValidationError(
                'Either grade_scheme or numeric_grade must be provided.'
            )

        return data


# =====================================================================
# PHASE 1: ORGANIZATION MODELS (Continued)
# =====================================================================

class FacultyAppointmentNestedSerializer(serializers.ModelSerializer):
    """Nested serializer for appointments in Faculty"""
    department_name = serializers.CharField(source='department.name', read_only=True)
    department_code = serializers.CharField(source='department.code', read_only=True)
    school_name = serializers.CharField(source='department.school.name', read_only=True)
    
    class Meta:
        model = FacultyAppointment
        fields = ['id', 'department', 'department_name', 'department_code', 'school_name', 'appointment_type', 'percentage', 'start_date', 'is_active']
        read_only_fields = fields


class FacultySerializer(serializers.ModelSerializer):
    """Enhanced Faculty serializer"""
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    rank_name = serializers.CharField(source='current_rank.name', read_only=True)
    department_count = serializers.SerializerMethodField()
    appointments = FacultyAppointmentNestedSerializer(many=True, read_only=True)
    user_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    # Allow creating faculty with email and names instead of user
    email_input = serializers.EmailField(write_only=True, required=False)
    first_name_input = serializers.CharField(write_only=True, required=False)
    last_name_input = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Faculty
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'user']
        extra_kwargs = {
            'user': {'required': False}
        }

    def get_full_name(self, obj):
        if hasattr(obj, 'user') and obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}"
        return f"{obj.first_name} {obj.last_name}"

    def get_department_count(self, obj):
        return obj.appointments.filter(is_active=True).count()

    def validate(self, data):
        """Validate dates and ensure user is provided"""
        if data.get('hire_date') and data['hire_date'] > timezone.now().date():
            raise serializers.ValidationError({
                'hire_date': 'Hire date cannot be in the future.'
            })
        return data

    def create(self, validated_data):
        """Create faculty member, creating user if needed"""
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        # Extract user-related data
        user_id = validated_data.pop('user_id', None)
        email_input = validated_data.pop('email_input', None)
        first_name_input = validated_data.pop('first_name_input', None)
        last_name_input = validated_data.pop('last_name_input', None)
        
        # Get or create user
        user = None
        if user_id:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise serializers.ValidationError({'user_id': 'User with this ID does not exist.'})
        elif email_input:
            # Try to get existing user by email
            try:
                user = User.objects.get(email=email_input)
            except User.DoesNotExist:
                # Create new user
                if not first_name_input or not last_name_input:
                    raise serializers.ValidationError({
                        'first_name_input': 'First name is required when creating a new user.',
                        'last_name_input': 'Last name is required when creating a new user.'
                    })
                
                user = User.objects.create_user(
                    email=email_input,
                    first_name=first_name_input,
                    last_name=last_name_input,
                    password='TempPassword123!'  # Default password, should be changed
                )
        
        if not user:
            # If no user provided and no email, use the user from validated_data if present
            user = validated_data.get('user')
        
        if not user:
            raise serializers.ValidationError({
                'user': 'A user account must be provided. Use user_id or email_input.'
            })
        
        # Set user in validated_data
        validated_data['user'] = user
        
        # Generate faculty_id if not provided
        if not validated_data.get('faculty_id'):
            import random
            existing_ids = set(Faculty.objects.values_list('faculty_id', flat=True))
            while True:
                faculty_id = f"FAC{random.randint(1000, 9999)}"
                if faculty_id not in existing_ids:
                    validated_data['faculty_id'] = faculty_id
                    break
        
        # Use email from user if email not provided
        if not validated_data.get('email'):
            validated_data['email'] = user.email
        
        # Use names from user if not provided
        if not validated_data.get('first_name'):
            validated_data['first_name'] = user.first_name
        if not validated_data.get('last_name'):
            validated_data['last_name'] = user.last_name
        
        return super().create(validated_data)


class FacultyAppointmentSerializer(serializers.ModelSerializer):
    """Enhanced FacultyAppointment serializer"""
    faculty_name = serializers.SerializerMethodField()
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = FacultyAppointment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_faculty_name(self, obj):
        return f"{obj.faculty.user.first_name} {obj.faculty.user.last_name}"

    def validate(self, data):
        """Validate dates and percentages"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'start_date': 'Start date must be before end date.'
                })

        if data.get('appointment_percentage'):
            if data['appointment_percentage'] < 0 or data['appointment_percentage'] > 100:
                raise serializers.ValidationError({
                    'appointment_percentage': 'Appointment percentage must be between 0 and 100.'
                })

        return data


class ResearchGroupSerializer(serializers.ModelSerializer):
    """Enhanced ResearchGroup serializer"""
    department_name = serializers.CharField(source='department.name', read_only=True)
    leader_name = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = ResearchGroup
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_leader_name(self, obj):
        if obj.leader:
            return f"{obj.leader.user.first_name} {obj.leader.user.last_name}"
        return None

    def get_member_count(self, obj):
        return obj.members.count()


# =====================================================================
# PHASE 1: COURSE MODELS (Continued)
# =====================================================================

class CoursePrerequisiteSerializer(serializers.ModelSerializer):
    """Enhanced CoursePrerequisite serializer"""
    course_code = serializers.SerializerMethodField()
    prerequisite_course_code = serializers.SerializerMethodField()

    class Meta:
        model = CoursePrerequisite
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_code(self, obj):
        return f"{obj.course.department.code}-{obj.course.code}"

    def get_prerequisite_course_code(self, obj):
        return f"{obj.prerequisite_course.department.code}-{obj.prerequisite_course.code}"

    def validate(self, data):
        """Prevent circular prerequisites"""
        if data.get('course') == data.get('prerequisite_course'):
            raise serializers.ValidationError(
                'A course cannot be a prerequisite of itself.'
            )
        return data


class CorequisiteSerializer(serializers.ModelSerializer):
    """Enhanced Corequisite serializer"""
    course_code = serializers.SerializerMethodField()
    corequisite_course_code = serializers.SerializerMethodField()

    class Meta:
        model = Corequisite
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_code(self, obj):
        return f"{obj.course.department.code}-{obj.course.code}"

    def get_corequisite_course_code(self, obj):
        return f"{obj.corequisite_course.department.code}-{obj.corequisite_course.code}"

    def validate(self, data):
        """Prevent circular corequisites"""
        if data.get('course') == data.get('corequisite_course'):
            raise serializers.ValidationError(
                'A course cannot be a corequisite of itself.'
            )
        return data


class CourseLearningOutcomeSerializer(serializers.ModelSerializer):
    """Enhanced CourseLearningOutcome serializer"""
    course_code = serializers.SerializerMethodField()

    class Meta:
        model = CourseLearningOutcome
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_code(self, obj):
        return f"{obj.course.department.code}-{obj.course.code}"

    def validate_order(self, value):
        """Ensure order is positive"""
        if value < 0:
            raise serializers.ValidationError('Order must be a positive number.')
        return value


class CourseMaterialSerializer(serializers.ModelSerializer):
    """Enhanced CourseMaterial serializer"""
    course_code = serializers.SerializerMethodField()

    class Meta:
        model = CourseMaterial
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_code(self, obj):
        return f"{obj.course.department.code}-{obj.course.code}"

    def validate(self, data):
        """Validate cost"""
        if data.get('estimated_cost'):
            if data['estimated_cost'] < 0:
                raise serializers.ValidationError({
                    'estimated_cost': 'Cost cannot be negative.'
                })
        return data


# =====================================================================
# PHASE 2: REQUIREMENTS MODELS
# =====================================================================

class DegreeRequirementSerializer(serializers.ModelSerializer):
    """Enhanced DegreeRequirement serializer"""
    program_version_name = serializers.CharField(source='program_version.program.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = DegreeRequirement
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate credit requirements"""
        if data.get('minimum_credits'):
            if data['minimum_credits'] < 0:
                raise serializers.ValidationError({
                    'minimum_credits': 'Minimum credits cannot be negative.'
                })
        return data


class CourseRequirementSerializer(serializers.ModelSerializer):
    """Enhanced CourseRequirement serializer"""
    requirement_name = serializers.CharField(source='requirement.name', read_only=True)
    course_code = serializers.SerializerMethodField()

    class Meta:
        model = CourseRequirement
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_code(self, obj):
        if obj.course:
            return f"{obj.course.department.code}-{obj.course.code}"
        return None


class GPARequirementSerializer(serializers.ModelSerializer):
    """Enhanced GPARequirement serializer"""
    requirement_name = serializers.CharField(source='requirement.name', read_only=True)

    class Meta:
        model = GPARequirement
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate GPA values"""
        if data.get('minimum_gpa'):
            if data['minimum_gpa'] < 0 or data['minimum_gpa'] > 4.0:
                raise serializers.ValidationError({
                    'minimum_gpa': 'GPA must be between 0.0 and 4.0.'
                })

        if data.get('minimum_credits'):
            if data['minimum_credits'] < 0:
                raise serializers.ValidationError({
                    'minimum_credits': 'Minimum credits cannot be negative.'
                })

        return data


class TransferCreditSerializer(serializers.ModelSerializer):
    """Enhanced TransferCredit serializer"""
    student_name = serializers.SerializerMethodField()
    institution_name = serializers.CharField(source='transfer_institution.name', read_only=True)
    equivalent_course_code = serializers.SerializerMethodField()

    class Meta:
        model = TransferCredit
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'evaluated_date']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_equivalent_course_code(self, obj):
        if obj.equivalent_course:
            return f"{obj.equivalent_course.department.code}-{obj.equivalent_course.code}"
        return None

    def validate(self, data):
        """Validate credits and grades"""
        if data.get('credits_earned'):
            if data['credits_earned'] < 0:
                raise serializers.ValidationError({
                    'credits_earned': 'Credits cannot be negative.'
                })

        if data.get('credits_transferred'):
            if data['credits_transferred'] < 0:
                raise serializers.ValidationError({
                    'credits_transferred': 'Credits cannot be negative.'
                })
            if data.get('credits_earned') and data['credits_transferred'] > data['credits_earned']:
                raise serializers.ValidationError({
                    'credits_transferred': 'Transferred credits cannot exceed earned credits.'
                })

        return data


class DegreeAuditSerializer(serializers.ModelSerializer):
    """Enhanced DegreeAudit serializer"""
    student_name = serializers.SerializerMethodField()
    program_name = serializers.CharField(source='program_version.program.name', read_only=True)
    completion_percentage = serializers.SerializerMethodField()

    class Meta:
        model = DegreeAudit
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'audit_date']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_completion_percentage(self, obj):
        if obj.total_requirements > 0:
            return round((obj.completed_requirements / obj.total_requirements) * 100, 2)
        return 0


# =====================================================================
# PHASE 3: ACADEMIC CALENDAR MODELS (Continued)
# =====================================================================

class AcademicYearSerializer(serializers.ModelSerializer):
    """Enhanced AcademicYear serializer"""
    is_current = serializers.SerializerMethodField()
    term_count = serializers.SerializerMethodField()

    class Meta:
        model = AcademicYear
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_current(self, obj):
        today = timezone.now().date()
        return obj.start_date <= today <= obj.end_date

    def get_term_count(self, obj):
        return obj.terms.count()

    def validate(self, data):
        """Validate date ranges"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'start_date': 'Start date must be before end date.'
                })
        return data


class RegistrationPeriodSerializer(serializers.ModelSerializer):
    """Enhanced RegistrationPeriod serializer"""
    term_name = serializers.CharField(source='term.name', read_only=True)
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = RegistrationPeriod
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_active(self, obj):
        now = timezone.now()
        return obj.start_date <= now <= obj.end_date

    def validate(self, data):
        """Validate date ranges"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] >= data['end_date']:
                raise serializers.ValidationError({
                    'start_date': 'Start date must be before end date.'
                })
        return data


# =====================================================================
# PHASE 4: FACILITIES & SCHEDULING MODELS
# =====================================================================

class BuildingSerializer(serializers.ModelSerializer):
    """Enhanced Building serializer"""
    room_count = serializers.SerializerMethodField()

    class Meta:
        model = Building
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_room_count(self, obj):
        return obj.rooms.count()

    def validate_code(self, value):
        """Ensure code is uppercase"""
        return value.upper()


class RoomSerializer(serializers.ModelSerializer):
    """Enhanced Room serializer"""
    building_name = serializers.CharField(source='building.name', read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return f"{obj.building.code}-{obj.room_number}"

    def validate(self, data):
        """Validate capacity"""
        if data.get('capacity'):
            if data['capacity'] < 0:
                raise serializers.ValidationError({
                    'capacity': 'Capacity cannot be negative.'
                })
        return data


class MeetingPatternSerializer(serializers.ModelSerializer):
    """Enhanced MeetingPattern serializer"""
    section_code = serializers.CharField(source='section.section_number', read_only=True)
    room_name = serializers.SerializerMethodField()

    class Meta:
        model = MeetingPattern
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_room_name(self, obj):
        if obj.room:
            return f"{obj.room.building.code}-{obj.room.room_number}"
        return None

    def validate(self, data):
        """Validate time ranges"""
        if data.get('start_time') and data.get('end_time'):
            if data['start_time'] >= data['end_time']:
                raise serializers.ValidationError({
                    'start_time': 'Start time must be before end time.'
                })
        return data


class FacultyAssignmentSerializer(serializers.ModelSerializer):
    """Enhanced FacultyAssignment serializer"""
    faculty_name = serializers.SerializerMethodField()
    section_code = serializers.CharField(source='section.section_number', read_only=True)
    course_code = serializers.SerializerMethodField()

    class Meta:
        model = FacultyAssignment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_faculty_name(self, obj):
        return f"{obj.faculty.user.first_name} {obj.faculty.user.last_name}"

    def get_course_code(self, obj):
        return f"{obj.section.course.department.code}-{obj.section.course.code}"

    def validate(self, data):
        """Validate workload percentage"""
        if data.get('workload_percentage'):
            if data['workload_percentage'] < 0 or data['workload_percentage'] > 100:
                raise serializers.ValidationError({
                    'workload_percentage': 'Workload percentage must be between 0 and 100.'
                })
        return data


# =====================================================================
# PHASE 4: ENROLLMENT MODELS
# =====================================================================

class SectionEnrollmentSerializer(serializers.ModelSerializer):
    """Enhanced SectionEnrollment serializer"""
    student_name = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    section_number = serializers.CharField(source='section.section_number', read_only=True)

    class Meta:
        model = SectionEnrollment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'enrollment_date', 'drop_date']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_course_code(self, obj):
        return f"{obj.section.course.department.code}-{obj.section.course.code}"

    def validate(self, data):
        """Validate enrollment"""
        if data.get('drop_date') and data.get('enrollment_date'):
            if data['drop_date'] < data['enrollment_date']:
                raise serializers.ValidationError({
                    'drop_date': 'Drop date cannot be before enrollment date.'
                })
        return data


class WaitlistSerializer(serializers.ModelSerializer):
    """Enhanced Waitlist serializer"""
    student_name = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    position_display = serializers.SerializerMethodField()

    class Meta:
        model = Waitlist
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'added_date', 'removed_date']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_course_code(self, obj):
        return f"{obj.section.course.department.code}-{obj.section.course.code}"

    def get_position_display(self, obj):
        return f"Position {obj.position}"


# =====================================================================
# PHASE 5: REGISTRATION MODELS
# =====================================================================

class RegistrationCartSerializer(serializers.ModelSerializer):
    """Enhanced RegistrationCart serializer"""
    student_name = serializers.SerializerMethodField()
    term_name = serializers.CharField(source='term.name', read_only=True)
    item_count = serializers.SerializerMethodField()
    total_credits = serializers.SerializerMethodField()

    class Meta:
        model = RegistrationCart
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_item_count(self, obj):
        return obj.items.count()

    def get_total_credits(self, obj):
        return sum(item.section.course.credits for item in obj.items.all())


class CartItemSerializer(serializers.ModelSerializer):
    """Enhanced CartItem serializer"""
    course_code = serializers.SerializerMethodField()
    section_number = serializers.CharField(source='section.section_number', read_only=True)
    credits = serializers.IntegerField(source='section.course.credits', read_only=True)

    class Meta:
        model = CartItem
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'added_date']

    def get_course_code(self, obj):
        return f"{obj.section.course.department.code}-{obj.section.course.code}"


class RegistrationHoldSerializer(serializers.ModelSerializer):
    """Enhanced RegistrationHold serializer"""
    student_name = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = RegistrationHold
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'placed_date', 'released_date']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_is_active(self, obj):
        return obj.is_active and not obj.released_date


class RegistrationAppointmentSerializer(serializers.ModelSerializer):
    """Enhanced RegistrationAppointment serializer"""
    student_name = serializers.SerializerMethodField()
    term_name = serializers.CharField(source='term.name', read_only=True)
    is_current = serializers.SerializerMethodField()

    class Meta:
        model = RegistrationAppointment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_is_current(self, obj):
        now = timezone.now()
        return obj.start_time <= now <= obj.end_time

    def validate(self, data):
        """Validate time ranges"""
        if data.get('start_time') and data.get('end_time'):
            if data['start_time'] >= data['end_time']:
                raise serializers.ValidationError({
                    'start_time': 'Start time must be before end time.'
                })
        return data


# =====================================================================
# PHASE 5: STUDENT PROGRESS MODELS
# =====================================================================

class StudentScheduleSerializer(serializers.ModelSerializer):
    """Enhanced StudentSchedule serializer"""
    student_name = serializers.SerializerMethodField()
    term_name = serializers.CharField(source='term.name', read_only=True)
    total_credits = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()

    class Meta:
        model = StudentSchedule
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_total_credits(self, obj):
        return obj.enrollments.aggregate(
            total=models.Sum('section__course__credits')
        )['total'] or 0

    def get_course_count(self, obj):
        return obj.enrollments.count()


class DegreeProgressSerializer(serializers.ModelSerializer):
    """Enhanced DegreeProgress serializer"""
    student_name = serializers.SerializerMethodField()
    program_name = serializers.CharField(source='program_version.program.name', read_only=True)
    completion_percentage = serializers.SerializerMethodField()

    class Meta:
        model = DegreeProgress
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_updated']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def get_completion_percentage(self, obj):
        if obj.total_credits_required > 0:
            return round((obj.credits_completed / obj.total_credits_required) * 100, 2)
        return 0

    def validate(self, data):
        """Validate GPA"""
        if data.get('cumulative_gpa'):
            if data['cumulative_gpa'] < 0 or data['cumulative_gpa'] > 4.0:
                raise serializers.ValidationError({
                    'cumulative_gpa': 'GPA must be between 0.0 and 4.0.'
                })
        return data


# =====================================================================
# PHASE 6: GRADING MODELS (Continued)
# =====================================================================

class GradeScaleSerializer(serializers.ModelSerializer):
    """Enhanced GradeScale serializer"""
    scheme_count = serializers.SerializerMethodField()

    class Meta:
        model = GradeScale
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_scheme_count(self, obj):
        return obj.schemes.count()


class GradeSchemeSerializer(serializers.ModelSerializer):
    """Enhanced GradeScheme serializer"""
    scale_name = serializers.CharField(source='grade_scale.name', read_only=True)

    class Meta:
        model = GradeScheme
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate percentages and points"""
        if data.get('min_percentage'):
            if data['min_percentage'] < 0 or data['min_percentage'] > 100:
                raise serializers.ValidationError({
                    'min_percentage': 'Percentage must be between 0 and 100.'
                })

        if data.get('max_percentage'):
            if data['max_percentage'] < 0 or data['max_percentage'] > 100:
                raise serializers.ValidationError({
                    'max_percentage': 'Percentage must be between 0 and 100.'
                })

        if data.get('min_percentage') and data.get('max_percentage'):
            if data['min_percentage'] >= data['max_percentage']:
                raise serializers.ValidationError({
                    'min_percentage': 'Minimum percentage must be less than maximum percentage.'
                })

        if data.get('grade_points'):
            if data['grade_points'] < 0 or data['grade_points'] > 4.0:
                raise serializers.ValidationError({
                    'grade_points': 'Grade points must be between 0.0 and 4.0.'
                })

        return data


class GradeChangeSerializer(serializers.ModelSerializer):
    """Enhanced GradeChange serializer"""
    student_name = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    old_grade_display = serializers.CharField(source='old_grade.grade', read_only=True)
    new_grade_display = serializers.CharField(source='new_grade.grade', read_only=True)

    class Meta:
        model = GradeChange
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'change_date', 'approved_date']

    def get_student_name(self, obj):
        return f"{obj.grade_submission.student.user.first_name} {obj.grade_submission.student.user.last_name}"

    def get_course_code(self, obj):
        section = obj.grade_submission.section
        return f"{section.course.department.code}-{section.course.code}"


class AcademicStandingSerializer(serializers.ModelSerializer):
    """Enhanced AcademicStanding serializer"""
    student_name = serializers.SerializerMethodField()
    term_name = serializers.CharField(source='term.name', read_only=True)

    class Meta:
        model = AcademicStanding
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_student_name(self, obj):
        return f"{obj.student.user.first_name} {obj.student.user.last_name}"

    def validate(self, data):
        """Validate GPA"""
        if data.get('term_gpa'):
            if data['term_gpa'] < 0 or data['term_gpa'] > 4.0:
                raise serializers.ValidationError({
                    'term_gpa': 'GPA must be between 0.0 and 4.0.'
                })

        if data.get('cumulative_gpa'):
            if data['cumulative_gpa'] < 0 or data['cumulative_gpa'] > 4.0:
                raise serializers.ValidationError({
                    'cumulative_gpa': 'GPA must be between 0.0 and 4.0.'
                })

        return data


# =====================================================================
# PHASE 7: MIGRATION & INTEGRATION MODELS
# =====================================================================

class DataMigrationSerializer(serializers.ModelSerializer):
    """Enhanced DataMigration serializer"""
    duration_display = serializers.SerializerMethodField()
    success_rate = serializers.SerializerMethodField()

    class Meta:
        model = DataMigration
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'started_at', 'completed_at']

    def get_duration_display(self, obj):
        if obj.started_at and obj.completed_at:
            duration = obj.completed_at - obj.started_at
            return str(duration)
        return None

    def get_success_rate(self, obj):
        total = obj.records_processed
        if total > 0:
            return round((obj.records_successful / total) * 100, 2)
        return 0


class MigrationLogSerializer(serializers.ModelSerializer):
    """Enhanced MigrationLog serializer"""
    migration_name = serializers.CharField(source='migration.name', read_only=True)

    class Meta:
        model = MigrationLog
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'timestamp']


class DataValidationSerializer(serializers.ModelSerializer):
    """Enhanced DataValidation serializer"""
    migration_name = serializers.CharField(source='migration.name', read_only=True)

    class Meta:
        model = DataValidation
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'detected_at', 'resolved_at']


class ExternalSystemSerializer(serializers.ModelSerializer):
    """Enhanced ExternalSystem serializer"""
    sync_count = serializers.SerializerMethodField()
    last_sync_display = serializers.SerializerMethodField()

    class Meta:
        model = ExternalSystem
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync']
        extra_kwargs = {
            'api_key': {'write_only': True},
            'api_secret': {'write_only': True},
        }

    def get_sync_count(self, obj):
        return obj.sync_operations.count()

    def get_last_sync_display(self, obj):
        if obj.last_sync:
            return obj.last_sync.strftime('%Y-%m-%d %H:%M:%S')
        return 'Never'


class SyncOperationSerializer(serializers.ModelSerializer):
    """Enhanced SyncOperation serializer"""
    system_name = serializers.CharField(source='system.name', read_only=True)
    duration_display = serializers.SerializerMethodField()
    success_rate = serializers.SerializerMethodField()

    class Meta:
        model = SyncOperation
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'started_at', 'completed_at']

    def get_duration_display(self, obj):
        if obj.started_at and obj.completed_at:
            duration = obj.completed_at - obj.started_at
            return str(duration)
        return None

    def get_success_rate(self, obj):
        total = obj.records_processed
        if total > 0:
            return round((obj.records_synced / total) * 100, 2)
        return 0


# =====================================================================
# SERIALIZER EXPORTS
# =====================================================================

__all__ = [
    # Nested Serializers
    'SchoolNestedSerializer',
    'DepartmentNestedSerializer',
    'FacultyNestedSerializer',
    'CourseNestedSerializer',

    # Phase 1: Organization
    'FacultyOrganizationalSerializer',
    'SchoolSerializer',
    'DepartmentSerializer',
    'FacultySerializer',
    'FacultyAppointmentSerializer',
    'ResearchGroupSerializer',

    # Phase 1: Courses
    'CourseSerializer',
    'CourseListSerializer',
    'CoursePrerequisiteSerializer',
    'CorequisiteSerializer',
    'CourseLearningOutcomeSerializer',
    'CourseMaterialSerializer',

    # Phase 2: Curriculum
    'ProgramVersionSerializer',
    'ConcentrationSerializer',

    # Phase 2: Requirements
    'DegreeRequirementSerializer',
    'CourseRequirementSerializer',
    'GPARequirementSerializer',
    'TransferCreditSerializer',
    'DegreeAuditSerializer',

    # Phase 3: Calendar
    'AcademicYearSerializer',
    'AcademicTermSerializer',
    'RegistrationPeriodSerializer',

    # Phase 4: Facilities & Scheduling
    'BuildingSerializer',
    'RoomSerializer',
    'CourseSectionSerializer',
    'MeetingPatternSerializer',
    'FacultyAssignmentSerializer',

    # Phase 4: Enrollment
    'SectionEnrollmentSerializer',
    'WaitlistSerializer',

    # Phase 5: Registration
    'RegistrationCartSerializer',
    'CartItemSerializer',
    'RegistrationHoldSerializer',
    'RegistrationAppointmentSerializer',

    # Phase 5: Student Progress
    'StudentScheduleSerializer',
    'DegreeProgressSerializer',

    # Phase 6: Grading
    'GradeScaleSerializer',
    'GradeSchemeSerializer',
    'GradeSubmissionSerializer',
    'GradeChangeSerializer',
    'AcademicStandingSerializer',

    # Phase 7: Migration & Integration
    'DataMigrationSerializer',
    'MigrationLogSerializer',
    'DataValidationSerializer',
    'ExternalSystemSerializer',
    'SyncOperationSerializer',
]


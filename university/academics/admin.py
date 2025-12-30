"""
Admin interfaces for Academic Management
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    # Organization
    FacultyOrganizational,
    School, Department, Faculty, FacultyAppointment,
    DepartmentLeadership, FacultyRank, ResearchGroup,
    # Courses
    Course, CoursePrerequisite, PrerequisiteRule,
    CoursePrerequisiteGroup, CoursePrerequisiteItem,
    Corequisite, CourseEquivalency, CourseCrossListing,
    # Course Enhancements
    CourseLearningOutcome, CourseMaterial, PlacementTest,
    PrerequisiteWaiver, PrerequisiteCheck, OfficeHours,
)

# Import Phase 2 admin registrations
from . import admin_phase2  # noqa

# Import Phase 3 admin
from . import admin_phase3  # noqa

# Import Phase 4 admin
from . import admin_phase4  # noqa
from . import admin_phase5  # noqa
from . import admin_phase6  # noqa
from . import admin_phase7  # noqa


# ============================================================================
# ORGANIZATION ADMIN
# ============================================================================

@admin.register(FacultyOrganizational)
class FacultyOrganizationalAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'university', 'dean', 'is_active', 'established_date']
    list_filter = ['university', 'is_active', 'established_date']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('university', 'name', 'code', 'description')
        }),
        ('Leadership', {
            'fields': ('dean',)
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website')
        }),
        ('Location', {
            'fields': ('building', 'office_number')
        }),
        ('Status', {
            'fields': ('is_active', 'established_date')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'university', 'dean', 'is_active', 'established_date']
    list_filter = ['university', 'is_active', 'established_date']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('university', 'name', 'code', 'description')
        }),
        ('Leadership', {
            'fields': ('dean',)
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website')
        }),
        ('Location', {
            'fields': ('building', 'office_number')
        }),
        ('Status', {
            'fields': ('is_active', 'established_date')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'school', 'chair', 'is_active', 'established_date']
    list_filter = ['school', 'is_active', 'established_date']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('school', 'name', 'code', 'description')
        }),
        ('Leadership', {
            'fields': ('chair',)
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website')
        }),
        ('Location', {
            'fields': ('building', 'office_number')
        }),
        ('Status', {
            'fields': ('is_active', 'established_date')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FacultyRank)
class FacultyRankAdmin(admin.ModelAdmin):
    list_display = ['name', 'rank_type', 'level', 'university', 'requires_phd', 
                   'requires_tenure', 'is_active']
    list_filter = ['university', 'rank_type', 'requires_phd', 'requires_tenure', 'is_active']
    search_fields = ['name', 'description']
    ordering = ['level', 'name']


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ['faculty_id', 'full_name', 'email', 'current_rank', 
                   'employment_type', 'is_tenured', 'status', 'hire_date']
    list_filter = ['current_rank', 'employment_type', 'is_tenured', 'status', 'is_active']
    search_fields = ['faculty_id', 'first_name', 'last_name', 'email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('User Account', {
            'fields': ('user',)
        }),
        ('Identification', {
            'fields': ('faculty_id',)
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'middle_name', 'preferred_name')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'office_phone')
        }),
        ('Academic Credentials', {
            'fields': ('highest_degree', 'degree_field', 'degree_institution', 'degree_year')
        }),
        ('Employment', {
            'fields': ('employment_type', 'hire_date', 'tenure_date', 'is_tenured', 'current_rank')
        }),
        ('Office Location', {
            'fields': ('building', 'office_number')
        }),
        ('Research & Teaching', {
            'fields': ('research_interests', 'teaching_interests', 'biography', 'cv_file'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'is_active')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class FacultyAppointmentInline(admin.TabularInline):
    model = FacultyAppointment
    extra = 1
    fields = ['department', 'appointment_type', 'percentage', 'start_date', 'end_date', 'is_active']


@admin.register(FacultyAppointment)
class FacultyAppointmentAdmin(admin.ModelAdmin):
    list_display = ['faculty', 'department', 'appointment_type', 'percentage', 
                   'start_date', 'end_date', 'is_active']
    list_filter = ['appointment_type', 'department', 'is_active']
    search_fields = ['faculty__first_name', 'faculty__last_name', 'department__name']
    date_hierarchy = 'start_date'


@admin.register(DepartmentLeadership)
class DepartmentLeadershipAdmin(admin.ModelAdmin):
    list_display = ['faculty', 'department', 'position', 'start_date', 'end_date', 'is_active']
    list_filter = ['position', 'department', 'is_active']
    search_fields = ['faculty__first_name', 'faculty__last_name', 'department__name']
    date_hierarchy = 'start_date'


@admin.register(ResearchGroup)
class ResearchGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'department', 'director', 'is_active', 'established_date']
    list_filter = ['department', 'is_active']
    search_fields = ['name', 'code', 'description', 'research_areas']
    filter_horizontal = ['members']


# ============================================================================
# COURSE ADMIN
# ============================================================================

class CoursePrerequisiteInline(admin.TabularInline):
    model = CoursePrerequisite
    fk_name = 'course'
    extra = 1
    fields = ['prerequisite_course', 'min_grade', 'is_concurrent_allowed', 'is_active']


class PrerequisiteRuleInline(admin.TabularInline):
    model = PrerequisiteRule
    extra = 1
    fields = ['rule_type', 'description', 'group_number', 'group_operator', 'is_active']


class CourseLearningOutcomeInline(admin.TabularInline):
    model = CourseLearningOutcome
    extra = 1
    fields = ['outcome_number', 'description', 'outcome_type', 'bloom_level', 'display_order']


class CourseMaterialInline(admin.TabularInline):
    model = CourseMaterial
    extra = 1
    fields = ['material_type', 'title', 'author', 'requirement_level', 'estimated_cost']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'title', 'department', 'level', 'credits',
                   'typical_delivery_mode', 'is_active']
    list_filter = ['department', 'level', 'typical_delivery_mode', 'is_active',
                  'is_repeatable', 'allow_pass_fail']
    search_fields = ['code', 'title', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    filter_horizontal = ['restricted_to_majors']

    inlines = [CoursePrerequisiteInline, PrerequisiteRuleInline,
              CourseLearningOutcomeInline, CourseMaterialInline]

    fieldsets = (
        ('Course Identification', {
            'fields': ('department', 'code', 'title', 'short_title')
        }),
        ('Course Details', {
            'fields': ('description', 'level', 'credits', 'min_credits', 'max_credits',
                      'is_variable_credit')
        }),
        ('Delivery', {
            'fields': ('typical_delivery_mode', 'is_lab_required', 'lab_credits', 'contact_hours')
        }),
        ('Repeatability', {
            'fields': ('is_repeatable', 'max_repeats', 'repeat_for_credit')
        }),
        ('Grading Options', {
            'fields': ('allow_pass_fail', 'allow_audit')
        }),
        ('Restrictions', {
            'fields': ('restricted_to_majors', 'restricted_to_class_standing'),
            'classes': ('collapse',)
        }),
        ('Catalog Information', {
            'fields': ('syllabus_url', 'course_website'),
            'classes': ('collapse',)
        }),
        ('Status & Approval', {
            'fields': ('is_active', 'effective_date', 'end_date', 'approval_date',
                      'last_reviewed_date')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CoursePrerequisite)
class CoursePrerequisiteAdmin(admin.ModelAdmin):
    list_display = ['course', 'prerequisite_course', 'min_grade',
                   'is_concurrent_allowed', 'is_active']
    list_filter = ['min_grade', 'is_concurrent_allowed', 'is_active']
    search_fields = ['course__code', 'course__title',
                    'prerequisite_course__code', 'prerequisite_course__title']


@admin.register(PrerequisiteRule)
class PrerequisiteRuleAdmin(admin.ModelAdmin):
    list_display = ['course', 'rule_type', 'description', 'group_number',
                   'group_operator', 'is_active']
    list_filter = ['rule_type', 'group_operator', 'is_active']
    search_fields = ['course__code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']


class CoursePrerequisiteItemInline(admin.TabularInline):
    model = CoursePrerequisiteItem
    extra = 1
    fields = ['prerequisite_course', 'min_grade', 'is_concurrent_allowed', 'is_active']


@admin.register(CoursePrerequisiteGroup)
class CoursePrerequisiteGroupAdmin(admin.ModelAdmin):
    list_display = ['course', 'name', 'operator', 'min_courses_required',
                   'display_order', 'is_active']
    list_filter = ['operator', 'is_active']
    search_fields = ['course__code', 'name', 'description']
    inlines = [CoursePrerequisiteItemInline]


@admin.register(CoursePrerequisiteItem)
class CoursePrerequisiteItemAdmin(admin.ModelAdmin):
    list_display = ['group', 'prerequisite_course', 'min_grade',
                   'is_concurrent_allowed', 'is_active']
    list_filter = ['min_grade', 'is_concurrent_allowed', 'is_active']
    search_fields = ['group__name', 'prerequisite_course__code']


@admin.register(Corequisite)
class CorequisiteAdmin(admin.ModelAdmin):
    list_display = ['course', 'corequisite_course', 'allow_prior_completion', 'is_active']
    list_filter = ['allow_prior_completion', 'is_active']
    search_fields = ['course__code', 'corequisite_course__code']


@admin.register(CourseEquivalency)
class CourseEquivalencyAdmin(admin.ModelAdmin):
    list_display = ['course', 'equivalent_course', 'external_institution',
                   'is_full_equivalent', 'equivalency_percentage', 'is_active']
    list_filter = ['is_full_equivalent', 'is_active', 'approved_by']
    search_fields = ['course__code', 'equivalent_course__code',
                    'external_institution', 'external_course_code']
    date_hierarchy = 'effective_date'


@admin.register(CourseCrossListing)
class CourseCrossListingAdmin(admin.ModelAdmin):
    list_display = ['primary_course', 'cross_listed_course', 'is_active', 'effective_date']
    list_filter = ['is_active']
    search_fields = ['primary_course__code', 'cross_listed_course__code']
    date_hierarchy = 'effective_date'


# ============================================================================
# COURSE ENHANCEMENTS ADMIN
# ============================================================================

@admin.register(CourseLearningOutcome)
class CourseLearningOutcomeAdmin(admin.ModelAdmin):
    list_display = ['course', 'outcome_number', 'outcome_type', 'bloom_level',
                   'display_order', 'is_active']
    list_filter = ['outcome_type', 'bloom_level', 'is_active']
    search_fields = ['course__code', 'description']
    ordering = ['course', 'display_order', 'outcome_number']


@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = ['course', 'title', 'material_type', 'requirement_level',
                   'author', 'estimated_cost', 'is_active']
    list_filter = ['material_type', 'requirement_level', 'is_active']
    search_fields = ['course__code', 'title', 'author', 'isbn']
    ordering = ['course', 'requirement_level', 'display_order']


@admin.register(PlacementTest)
class PlacementTestAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'max_score', 'passing_score',
                   'validity_period_days', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    filter_horizontal = ['places_into_courses']


@admin.register(PrerequisiteWaiver)
class PrerequisiteWaiverAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'status', 'requested_date',
                   'approved_by', 'decision_date']
    list_filter = ['status', 'requested_date', 'decision_date']
    search_fields = ['student__student_id', 'student__first_name',
                    'student__last_name', 'course__code']
    readonly_fields = ['id', 'requested_date', 'created_at', 'updated_at']
    date_hierarchy = 'requested_date'

    fieldsets = (
        ('Request Information', {
            'fields': ('student', 'course', 'reason', 'supporting_documents',
                      'requested_by', 'requested_date')
        }),
        ('Decision', {
            'fields': ('status', 'approved_by', 'decision_date', 'decision_notes')
        }),
        ('Validity', {
            'fields': ('expiration_date',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PrerequisiteCheck)
class PrerequisiteCheckAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'prerequisites_met', 'check_date']
    list_filter = ['prerequisites_met', 'check_date']
    search_fields = ['student__student_id', 'course__code']
    readonly_fields = ['id', 'check_date']
    date_hierarchy = 'check_date'

    def has_add_permission(self, request):
        # Prerequisite checks are created programmatically
        return False


@admin.register(OfficeHours)
class OfficeHoursAdmin(admin.ModelAdmin):
    list_display = ['faculty', 'day_of_week_display', 'start_time', 'end_time',
                   'meeting_type', 'is_by_appointment_only', 'is_active']
    list_filter = ['day_of_week', 'meeting_type', 'is_by_appointment_only', 'is_active']
    search_fields = ['faculty__first_name', 'faculty__last_name', 'location']
    date_hierarchy = 'start_date'

    def day_of_week_display(self, obj):
        return obj.get_day_of_week_display()
    day_of_week_display.short_description = 'Day'


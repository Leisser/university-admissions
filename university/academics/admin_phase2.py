"""
Admin interfaces for Phase 2: Curriculum Management
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    # Curriculum
    ProgramVersion, Concentration, ProgramConcentration, AcademicPlan, PlanCourse,
    # Requirements
    RequirementCategory, DegreeRequirement, CourseRequirement, 
    CreditRequirement, GPARequirement, SpecialRequirement,
    # Transfer & Audit
    TransferInstitution, CourseArticulation, TransferCredit,
    DegreeAudit, AuditRequirementStatus, WhatIfAnalysis,
)


# =============================================================================
# CURRICULUM ADMIN
# =============================================================================

class ProgramConcentrationInline(admin.TabularInline):
    model = ProgramConcentration
    extra = 1
    fields = ('concentration', 'is_required', 'is_default', 'max_students', 'is_active')


class AcademicPlanInline(admin.TabularInline):
    model = AcademicPlan
    extra = 0
    fields = ('name', 'plan_type', 'total_terms', 'years_to_complete', 'is_default', 'is_active')
    show_change_link = True


@admin.register(ProgramVersion)
class ProgramVersionAdmin(admin.ModelAdmin):
    list_display = ('program', 'version_number', 'effective_date', 'end_date', 'is_current', 'is_active', 'total_credits_required')
    list_filter = ('is_current', 'is_active', 'effective_date', 'program__degree_type')
    search_fields = ('program__name', 'version_number', 'version_name')
    date_hierarchy = 'effective_date'
    inlines = [ProgramConcentrationInline, AcademicPlanInline]
    
    fieldsets = (
        ('Program', {
            'fields': ('program',)
        }),
        ('Version Information', {
            'fields': ('version_number', 'version_name', 'effective_date', 'end_date')
        }),
        ('Academic Requirements', {
            'fields': ('total_credits_required', 'minimum_gpa', 'maximum_years_to_complete')
        }),
        ('Catalog Information', {
            'fields': ('catalog_description', 'learning_outcomes', 'accreditation_info'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_current')
        }),
        ('Approval', {
            'fields': ('approved_by', 'approved_date'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Concentration)
class ConcentrationAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'minimum_credits', 'maximum_credits', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'name')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'description')
        }),
        ('Requirements', {
            'fields': ('minimum_credits', 'maximum_credits')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(ProgramConcentration)
class ProgramConcentrationAdmin(admin.ModelAdmin):
    list_display = ('program_version', 'concentration', 'is_required', 'is_default', 'current_enrollment', 'max_students', 'is_active')
    list_filter = ('is_required', 'is_default', 'is_active')
    search_fields = ('program_version__program__name', 'concentration__name')


class PlanCourseInline(admin.TabularInline):
    model = PlanCourse
    extra = 1
    fields = ('course', 'year_number', 'term_number', 'course_type', 'is_required', 'sequence_order')
    ordering = ('year_number', 'term_number', 'sequence_order')


@admin.register(AcademicPlan)
class AcademicPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'program_version', 'plan_type', 'total_terms', 'years_to_complete', 'total_credits', 'is_default', 'is_active')
    list_filter = ('plan_type', 'is_default', 'is_active')
    search_fields = ('name', 'program_version__program__name')
    inlines = [PlanCourseInline]
    
    fieldsets = (
        ('Program', {
            'fields': ('program_version', 'concentration')
        }),
        ('Plan Information', {
            'fields': ('name', 'plan_type', 'description')
        }),
        ('Duration', {
            'fields': ('total_terms', 'years_to_complete', 'total_credits')
        }),
        ('Recommendations', {
            'fields': ('recommended_for',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_default')
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )


@admin.register(PlanCourse)
class PlanCourseAdmin(admin.ModelAdmin):
    list_display = ('academic_plan', 'course', 'year_number', 'term_number', 'course_type', 'is_required', 'sequence_order')
    list_filter = ('course_type', 'is_required', 'year_number', 'term_number')
    search_fields = ('academic_plan__name', 'course__code', 'course__name')
    ordering = ('academic_plan', 'year_number', 'term_number', 'sequence_order')


# =============================================================================
# REQUIREMENTS ADMIN
# =============================================================================

@admin.register(RequirementCategory)
class RequirementCategoryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category_type', 'parent_category', 'display_order', 'is_active')
    list_filter = ('category_type', 'is_active')
    search_fields = ('code', 'name')
    ordering = ('display_order', 'name')


class CourseRequirementInline(admin.StackedInline):
    model = CourseRequirement
    extra = 0
    filter_horizontal = ('courses',)


class CreditRequirementInline(admin.TabularInline):
    model = CreditRequirement
    extra = 0


class GPARequirementInline(admin.TabularInline):
    model = GPARequirement
    extra = 0


class SpecialRequirementInline(admin.StackedInline):
    model = SpecialRequirement
    extra = 0


@admin.register(DegreeRequirement)
class DegreeRequirementAdmin(admin.ModelAdmin):
    list_display = ('name', 'program_version', 'category', 'requirement_type', 'is_required', 'can_waive', 'is_active')
    list_filter = ('requirement_type', 'is_required', 'can_waive', 'is_active', 'category__category_type')
    search_fields = ('name', 'program_version__program__name', 'category__name')
    inlines = [CourseRequirementInline, CreditRequirementInline, GPARequirementInline, SpecialRequirementInline]

    fieldsets = (
        ('Program', {
            'fields': ('program_version', 'category')
        }),
        ('Requirement Information', {
            'fields': ('name', 'requirement_type', 'description')
        }),
        ('Rules', {
            'fields': ('is_required', 'can_waive', 'waiver_conditions')
        }),
        ('Display', {
            'fields': ('display_order',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(CourseRequirement)
class CourseRequirementAdmin(admin.ModelAdmin):
    list_display = ('degree_requirement', 'selection_type', 'courses_required', 'credits_required')
    list_filter = ('selection_type',)
    search_fields = ('degree_requirement__name',)
    filter_horizontal = ('courses',)


@admin.register(CreditRequirement)
class CreditRequirementAdmin(admin.ModelAdmin):
    list_display = ('degree_requirement', 'credit_type', 'minimum_credits', 'maximum_credits')
    list_filter = ('credit_type',)
    search_fields = ('degree_requirement__name',)


@admin.register(GPARequirement)
class GPARequirementAdmin(admin.ModelAdmin):
    list_display = ('degree_requirement', 'gpa_type', 'minimum_gpa')
    list_filter = ('gpa_type',)
    search_fields = ('degree_requirement__name',)


@admin.register(SpecialRequirement)
class SpecialRequirementAdmin(admin.ModelAdmin):
    list_display = ('title', 'degree_requirement', 'requirement_type', 'minimum_score', 'minimum_hours')
    list_filter = ('requirement_type',)
    search_fields = ('title', 'degree_requirement__name')


# =============================================================================
# TRANSFER & AUDIT ADMIN
# =============================================================================

class CourseArticulationInline(admin.TabularInline):
    model = CourseArticulation
    extra = 1
    fields = ('external_course_code', 'external_course_name', 'internal_course', 'is_exact_equivalent', 'is_active')


@admin.register(TransferInstitution)
class TransferInstitutionAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'institution_type', 'country', 'is_accredited', 'has_articulation_agreement', 'is_active')
    list_filter = ('institution_type', 'is_accredited', 'has_articulation_agreement', 'is_active', 'country')
    search_fields = ('code', 'name', 'city')
    inlines = [CourseArticulationInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'institution_type')
        }),
        ('Location', {
            'fields': ('country', 'state_province', 'city')
        }),
        ('Contact', {
            'fields': ('website', 'contact_email', 'contact_phone')
        }),
        ('Accreditation', {
            'fields': ('is_accredited', 'accreditation_body')
        }),
        ('Transfer Agreement', {
            'fields': ('has_articulation_agreement', 'agreement_start_date', 'agreement_end_date')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(CourseArticulation)
class CourseArticulationAdmin(admin.ModelAdmin):
    list_display = ('transfer_institution', 'external_course_code', 'external_course_name', 'internal_course', 'is_exact_equivalent', 'effective_date', 'is_active')
    list_filter = ('is_exact_equivalent', 'is_active', 'transfer_institution')
    search_fields = ('external_course_code', 'external_course_name', 'internal_course__code')
    date_hierarchy = 'effective_date'


@admin.register(TransferCredit)
class TransferCreditAdmin(admin.ModelAdmin):
    list_display = ('student', 'external_course_code', 'transfer_institution', 'evaluation_status', 'equivalent_course', 'credits_awarded', 'evaluated_date')
    list_filter = ('evaluation_status', 'transfer_institution', 'evaluated_date')
    search_fields = ('student__first_name', 'student__last_name', 'external_course_code', 'external_course_name')
    date_hierarchy = 'evaluated_date'

    fieldsets = (
        ('Student', {
            'fields': ('student', 'transfer_institution')
        }),
        ('External Course', {
            'fields': ('external_course_code', 'external_course_name', 'external_credits', 'grade_received', 'term_taken', 'year_taken')
        }),
        ('Articulation', {
            'fields': ('articulation',)
        }),
        ('Internal Equivalency', {
            'fields': ('equivalent_course', 'credits_awarded')
        }),
        ('Evaluation', {
            'fields': ('evaluation_status', 'evaluated_by', 'evaluated_date', 'evaluation_notes')
        }),
        ('Documentation', {
            'fields': ('transcript_file', 'syllabus_file'),
            'classes': ('collapse',)
        }),
    )


class AuditRequirementStatusInline(admin.TabularInline):
    model = AuditRequirementStatus
    extra = 0
    fields = ('degree_requirement', 'status', 'credits_completed', 'credits_required', 'current_gpa')
    readonly_fields = ('credits_completed', 'credits_required')


@admin.register(DegreeAudit)
class DegreeAuditAdmin(admin.ModelAdmin):
    list_display = ('student', 'program_version', 'audit_date', 'audit_status', 'total_credits_earned', 'credits_remaining', 'current_gpa')
    list_filter = ('audit_status', 'audit_date', 'program_version__program')
    search_fields = ('student__first_name', 'student__last_name', 'program_version__program__name')
    date_hierarchy = 'audit_date'
    inlines = [AuditRequirementStatusInline]

    fieldsets = (
        ('Student & Program', {
            'fields': ('student', 'program_version', 'concentration')
        }),
        ('Audit Information', {
            'fields': ('audit_status',)
        }),
        ('Progress Summary', {
            'fields': ('total_credits_earned', 'total_credits_required', 'credits_remaining', 'current_gpa', 'required_gpa')
        }),
        ('Completion Estimate', {
            'fields': ('estimated_completion_term', 'estimated_completion_year')
        }),
        ('Report', {
            'fields': ('audit_report', 'report_pdf'),
            'classes': ('collapse',)
        }),
        ('Auditor', {
            'fields': ('audited_by',)
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )


@admin.register(AuditRequirementStatus)
class AuditRequirementStatusAdmin(admin.ModelAdmin):
    list_display = ('degree_audit', 'degree_requirement', 'status', 'credits_completed', 'credits_required', 'current_gpa')
    list_filter = ('status',)
    search_fields = ('degree_audit__student__first_name', 'degree_audit__student__last_name', 'degree_requirement__name')
    filter_horizontal = ('courses_applied',)


@admin.register(WhatIfAnalysis)
class WhatIfAnalysisAdmin(admin.ModelAdmin):
    list_display = ('student', 'scenario_name', 'whatif_program_version', 'credits_that_apply', 'credits_still_needed', 'estimated_terms_to_complete', 'created_at')
    list_filter = ('whatif_program_version__program', 'created_at')
    search_fields = ('student__first_name', 'student__last_name', 'scenario_name')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Student', {
            'fields': ('student',)
        }),
        ('Scenario', {
            'fields': ('scenario_name', 'description')
        }),
        ('What-If Program', {
            'fields': ('whatif_program_version', 'whatif_concentration')
        }),
        ('Analysis Results', {
            'fields': ('credits_that_apply', 'credits_still_needed', 'estimated_terms_to_complete')
        }),
        ('Report', {
            'fields': ('analysis_report', 'report_pdf'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )


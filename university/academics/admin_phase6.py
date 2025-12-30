"""
Admin interfaces for Phase 6: Grading & Assessment System
"""
from django.contrib import admin
from .models import (
    GradeScale,
    GradeScheme,
    GradeSubmission,
    GradeChange,
    IncompleteGrade,
    AcademicStanding,
    Assessment,
    AssessmentSubmission,
)


# =====================================================================
# GRADE SCALES & SCHEMES
# =====================================================================

class GradeSchemeInline(admin.TabularInline):
    model = GradeScheme
    extra = 0
    fields = ['grade', 'grade_points', 'min_percentage', 'max_percentage', 
             'is_passing', 'counts_toward_gpa', 'display_order']
    ordering = ['display_order', '-min_percentage']


@admin.register(GradeScale)
class GradeScaleAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'scale_type', 'university', 'min_value', 'max_value', 
                   'is_default', 'is_active']
    list_filter = ['scale_type', 'is_default', 'is_active', 'university']
    search_fields = ['name', 'code', 'description']
    inlines = [GradeSchemeInline]
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['university', 'name', 'code', 'description']
        }),
        ('Scale Type', {
            'fields': ['scale_type', 'min_value', 'max_value']
        }),
        ('Status', {
            'fields': ['is_default', 'is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(GradeScheme)
class GradeSchemeAdmin(admin.ModelAdmin):
    list_display = ['grade', 'grade_scale', 'grade_points', 'min_percentage', 'max_percentage',
                   'is_passing', 'counts_toward_gpa', 'display_order']
    list_filter = ['grade_scale', 'is_passing', 'counts_toward_gpa', 'is_active']
    search_fields = ['grade', 'description']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['grade_scale', 'grade', 'grade_points']
        }),
        ('Range', {
            'fields': ['min_percentage', 'max_percentage']
        }),
        ('Properties', {
            'fields': ['is_passing', 'counts_toward_gpa', 'display_order']
        }),
        ('Details', {
            'fields': ['description', 'is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    readonly_fields = ['created_at', 'updated_at']


# =====================================================================
# GRADE SUBMISSIONS & CHANGES
# =====================================================================

@admin.register(GradeSubmission)
class GradeSubmissionAdmin(admin.ModelAdmin):
    list_display = ['section_enrollment', 'grade', 'grade_points', 'numeric_grade', 
                   'status', 'submitted_date', 'posted_date']
    list_filter = ['status', 'submitted_date', 'posted_date']
    search_fields = ['section_enrollment__student__email', 'section_enrollment__student__first_name',
                    'section_enrollment__student__last_name', 'grade']
    date_hierarchy = 'submitted_date'
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['section_enrollment']
        }),
        ('Grade Details', {
            'fields': ['grade', 'grade_points', 'numeric_grade']
        }),
        ('Submission', {
            'fields': ['status', 'submitted_by', 'submitted_date']
        }),
        ('Approval', {
            'fields': ['approved_by', 'approved_date']
        }),
        ('Posting', {
            'fields': ['posted_date']
        }),
        ('Comments', {
            'fields': ['comments', 'internal_notes']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(GradeChange)
class GradeChangeAdmin(admin.ModelAdmin):
    list_display = ['grade_submission', 'change_type', 'old_grade', 'new_grade', 
                   'status', 'requested_date', 'reviewed_date']
    list_filter = ['change_type', 'status', 'requested_date']
    search_fields = ['grade_submission__section_enrollment__student__email',
                    'grade_submission__section_enrollment__student__first_name',
                    'grade_submission__section_enrollment__student__last_name']
    date_hierarchy = 'requested_date'
    readonly_fields = ['requested_date', 'created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['grade_submission', 'change_type']
        }),
        ('Change Details', {
            'fields': ['old_grade', 'new_grade', 'old_grade_points', 'new_grade_points']
        }),
        ('Request', {
            'fields': ['reason', 'requested_by', 'requested_date', 'supporting_documents']
        }),
        ('Review', {
            'fields': ['status', 'reviewed_by', 'reviewed_date', 'review_comments']
        }),
        ('Final Approval', {
            'fields': ['final_approver', 'final_approval_date']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


@admin.register(IncompleteGrade)
class IncompleteGradeAdmin(admin.ModelAdmin):
    list_display = ['grade_submission', 'status', 'original_deadline', 'extended_deadline',
                   'resolved_grade', 'is_overdue']
    list_filter = ['status', 'original_deadline', 'reminder_sent']
    search_fields = ['grade_submission__section_enrollment__student__email',
                    'grade_submission__section_enrollment__student__first_name',
                    'grade_submission__section_enrollment__student__last_name']
    date_hierarchy = 'original_deadline'
    readonly_fields = ['is_overdue', 'created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['grade_submission', 'status']
        }),
        ('Details', {
            'fields': ['reason', 'work_remaining']
        }),
        ('Deadlines', {
            'fields': ['original_deadline', 'extended_deadline', 'is_overdue']
        }),
        ('Resolution', {
            'fields': ['resolved_grade', 'resolved_date', 'resolution_notes']
        }),
        ('Approval', {
            'fields': ['approved_by', 'approved_date']
        }),
        ('Reminders', {
            'fields': ['reminder_sent', 'reminder_sent_date']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


# =====================================================================
# ACADEMIC STANDING
# =====================================================================

@admin.register(AcademicStanding)
class AcademicStandingAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_term', 'standing', 'term_gpa', 'cumulative_gpa',
                   'determination_date', 'notification_sent']
    list_filter = ['standing', 'academic_term', 'notification_sent', 'can_appeal']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    date_hierarchy = 'determination_date'
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['student', 'academic_term', 'standing']
        }),
        ('GPA', {
            'fields': ['term_gpa', 'cumulative_gpa']
        }),
        ('Credits', {
            'fields': ['term_credits_attempted', 'term_credits_earned', 'cumulative_credits_earned']
        }),
        ('Determination', {
            'fields': ['determination_date', 'determined_by', 'reason', 'notes']
        }),
        ('Actions', {
            'fields': ['actions_required']
        }),
        ('Notification', {
            'fields': ['notification_sent', 'notification_sent_date']
        }),
        ('Appeal', {
            'fields': ['can_appeal', 'appeal_deadline']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


# =====================================================================
# ASSESSMENTS
# =====================================================================

class AssessmentSubmissionInline(admin.TabularInline):
    model = AssessmentSubmission
    extra = 0
    fields = ['student', 'status', 'points_earned', 'percentage', 'submitted_date', 'is_late']
    readonly_fields = ['submitted_date']
    show_change_link = True


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'course_section', 'assessment_type', 'max_points', 'weight',
                   'due_date', 'is_published', 'is_overdue']
    list_filter = ['assessment_type', 'is_published', 'is_active', 'is_required', 'is_group_work']
    search_fields = ['title', 'description', 'course_section__course_offering__course__code']
    date_hierarchy = 'due_date'
    readonly_fields = ['is_overdue', 'created_at', 'updated_at']
    inlines = [AssessmentSubmissionInline]

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'title', 'assessment_type', 'description']
        }),
        ('Grading', {
            'fields': ['max_points', 'weight', 'rubric']
        }),
        ('Dates', {
            'fields': ['assigned_date', 'due_date', 'available_from', 'available_until', 'is_overdue']
        }),
        ('Submission', {
            'fields': ['allows_late_submission', 'late_penalty_percent']
        }),
        ('Settings', {
            'fields': ['is_required', 'is_group_work', 'max_group_size']
        }),
        ('Status', {
            'fields': ['is_published', 'is_active']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by']
        }),
    ]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AssessmentSubmission)
class AssessmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ['student', 'assessment', 'status', 'points_earned', 'percentage',
                   'submitted_date', 'is_late', 'graded_date']
    list_filter = ['status', 'is_late', 'submitted_date', 'plagiarism_checked']
    search_fields = ['student__email', 'student__first_name', 'student__last_name',
                    'assessment__title']
    date_hierarchy = 'submitted_date'
    readonly_fields = ['grade_percentage', 'created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['assessment', 'student', 'status']
        }),
        ('Submission', {
            'fields': ['submission_text', 'submission_file', 'submission_url']
        }),
        ('Dates', {
            'fields': ['submitted_date', 'is_late', 'days_late']
        }),
        ('Grading', {
            'fields': ['points_earned', 'percentage', 'grade_percentage']
        }),
        ('Feedback', {
            'fields': ['feedback', 'graded_by', 'graded_date', 'rubric_scores']
        }),
        ('Resubmission', {
            'fields': ['allows_resubmission', 'resubmission_deadline', 'resubmission_count']
        }),
        ('Group Work', {
            'fields': ['group_members']
        }),
        ('Plagiarism', {
            'fields': ['plagiarism_checked', 'plagiarism_score', 'plagiarism_report_url']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]


"""
Admin interfaces for Phase 3: Academic Calendar & Terms System
"""
from django.contrib import admin
from .models import (
    AcademicYear,
    AcademicTerm,
    AcademicCalendar,
    Holiday,
    ImportantDate,
    RegistrationPeriod,
    AddDropPeriod,
    WithdrawalPeriod,
    ExamPeriod,
    GradingPeriod,
    EnrollmentWindow,
    AcademicEvent,
)


# =====================================================================
# INLINE ADMINS
# =====================================================================

class AcademicTermInline(admin.TabularInline):
    model = AcademicTerm
    extra = 0
    fields = ('term_code', 'name', 'term_type', 'start_date', 'end_date', 'is_current', 'is_active')
    show_change_link = True


class HolidayInline(admin.TabularInline):
    model = Holiday
    extra = 0
    fields = ('name', 'holiday_type', 'start_date', 'end_date', 'classes_suspended')
    show_change_link = True


class ImportantDateInline(admin.TabularInline):
    model = ImportantDate
    extra = 0
    fields = ('title', 'category', 'date', 'is_deadline', 'priority')
    show_change_link = True


class RegistrationPeriodInline(admin.TabularInline):
    model = RegistrationPeriod
    extra = 0
    fields = ('name', 'registration_type', 'start_date', 'end_date', 'student_level')
    show_change_link = True


class AddDropPeriodInline(admin.TabularInline):
    model = AddDropPeriod
    extra = 0
    fields = ('name', 'start_date', 'end_date', 'can_add_courses', 'can_drop_courses', 'refund_percentage')
    show_change_link = True


class ExamPeriodInline(admin.TabularInline):
    model = ExamPeriod
    extra = 0
    fields = ('name', 'exam_type', 'start_date', 'end_date', 'classes_suspended')
    show_change_link = True


class GradingPeriodInline(admin.TabularInline):
    model = GradingPeriod
    extra = 0
    fields = ('name', 'grade_type', 'start_date', 'hard_deadline')
    show_change_link = True


class EnrollmentWindowInline(admin.TabularInline):
    model = EnrollmentWindow
    extra = 0
    fields = ('name', 'start_date', 'end_date', 'student_level', 'priority_order')
    show_change_link = True


class AcademicEventInline(admin.TabularInline):
    model = AcademicEvent
    extra = 0
    fields = ('title', 'event_type', 'start_date', 'location', 'is_mandatory')
    show_change_link = True


# =====================================================================
# MODEL ADMINS
# =====================================================================

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('year_code', 'name', 'university', 'start_date', 'end_date', 'is_current', 'is_active')
    list_filter = ('university', 'is_current', 'is_active', 'start_date')
    search_fields = ('year_code', 'name')
    date_hierarchy = 'start_date'
    inlines = [AcademicTermInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('university', 'year_code', 'name')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Status', {
            'fields': ('is_current', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    list_display = ('term_code', 'name', 'academic_year', 'term_type', 'start_date', 'end_date', 'weeks_count', 'is_current', 'is_active')
    list_filter = ('academic_year__university', 'term_type', 'is_current', 'is_active', 'is_summer_term', 'is_intersession')
    search_fields = ('term_code', 'name')
    date_hierarchy = 'start_date'
    inlines = [
        ImportantDateInline,
        RegistrationPeriodInline,
        AddDropPeriodInline,
        ExamPeriodInline,
        GradingPeriodInline,
        EnrollmentWindowInline,
        AcademicEventInline,
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_year', 'term_code', 'name', 'term_type', 'term_number')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date', 'weeks_count')
        }),
        ('Term Details', {
            'fields': ('is_summer_term', 'is_intersession')
        }),
        ('Credit Limits', {
            'fields': ('max_credits_full_time', 'min_credits_full_time', 'max_credits_part_time')
        }),
        ('Status', {
            'fields': ('is_current', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AcademicCalendar)
class AcademicCalendarAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_term', 'classes_begin', 'classes_end', 'finals_begin', 'finals_end', 'is_published', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'is_published', 'is_active')
    search_fields = ('name', 'academic_term__name')
    date_hierarchy = 'classes_begin'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'description')
        }),
        ('Class Dates', {
            'fields': ('classes_begin', 'classes_end')
        }),
        ('Finals Dates', {
            'fields': ('finals_begin', 'finals_end')
        }),
        ('Registration Dates', {
            'fields': ('registration_opens', 'registration_closes', 'late_registration_deadline')
        }),
        ('Add/Drop/Withdrawal Dates', {
            'fields': ('add_deadline', 'drop_deadline', 'withdrawal_deadline')
        }),
        ('Grade Submission', {
            'fields': ('grade_submission_deadline', 'final_grade_deadline')
        }),
        ('Status', {
            'fields': ('is_published', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('name', 'holiday_type', 'university', 'start_date', 'end_date', 'classes_suspended', 'offices_closed', 'is_active')
    list_filter = ('university', 'holiday_type', 'classes_suspended', 'offices_closed', 'is_recurring', 'is_active')
    search_fields = ('name', 'description')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('university', 'academic_term', 'name', 'holiday_type', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Impact', {
            'fields': ('classes_suspended', 'offices_closed')
        }),
        ('Recurrence', {
            'fields': ('is_recurring', 'recurrence_pattern')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(ImportantDate)
class ImportantDateAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'academic_term', 'date', 'time', 'is_deadline', 'priority', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'category', 'is_deadline', 'show_to_students', 'show_to_faculty', 'is_active')
    search_fields = ('title', 'description')
    date_hierarchy = 'date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'title', 'category', 'description')
        }),
        ('Date/Time', {
            'fields': ('date', 'time', 'end_date')
        }),
        ('Visibility', {
            'fields': ('show_to_students', 'show_to_faculty', 'show_to_staff')
        }),
        ('Priority', {
            'fields': ('is_deadline', 'priority')
        }),
        ('Notifications', {
            'fields': ('send_reminder', 'reminder_days_before')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(RegistrationPeriod)
class RegistrationPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'registration_type', 'academic_term', 'start_date', 'end_date', 'student_level', 'has_late_fee', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'registration_type', 'has_late_fee', 'is_active')
    search_fields = ('name', 'description', 'student_level')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'registration_type', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'start_time', 'end_date', 'end_time')
        }),
        ('Eligibility', {
            'fields': ('student_level', 'min_credits_earned', 'max_credits_earned')
        }),
        ('Fees', {
            'fields': ('has_late_fee', 'late_fee_amount')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(AddDropPeriod)
class AddDropPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_term', 'start_date', 'end_date', 'can_add_courses', 'can_drop_courses', 'refund_percentage', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'can_add_courses', 'can_drop_courses', 'requires_advisor_approval', 'is_active')
    search_fields = ('name', 'description')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Permissions', {
            'fields': ('can_add_courses', 'can_drop_courses', 'can_swap_courses')
        }),
        ('Restrictions', {
            'fields': ('requires_advisor_approval', 'requires_instructor_approval', 'max_credits_allowed')
        }),
        ('Fees', {
            'fields': ('has_add_fee', 'add_fee_amount', 'has_drop_fee', 'drop_fee_amount')
        }),
        ('Refund Policy', {
            'fields': ('refund_percentage',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(WithdrawalPeriod)
class WithdrawalPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_term', 'start_date', 'end_date', 'grade_notation', 'refund_percentage', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'requires_advisor_approval', 'requires_dean_approval', 'affects_gpa', 'is_active')
    search_fields = ('name', 'description')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Permissions', {
            'fields': ('requires_advisor_approval', 'requires_dean_approval', 'requires_documentation')
        }),
        ('Grade Impact', {
            'fields': ('grade_notation', 'affects_gpa')
        }),
        ('Refund', {
            'fields': ('refund_percentage',)
        }),
        ('Limits', {
            'fields': ('max_withdrawals_per_term', 'max_withdrawals_per_program')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(ExamPeriod)
class ExamPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'exam_type', 'academic_term', 'start_date', 'end_date', 'classes_suspended', 'reading_days', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'exam_type', 'classes_suspended', 'is_active')
    search_fields = ('name', 'description')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'exam_type', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Schedule', {
            'fields': ('schedule_published_date', 'conflicts_deadline')
        }),
        ('Rules', {
            'fields': ('classes_suspended', 'reading_days')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(GradingPeriod)
class GradingPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'grade_type', 'academic_term', 'start_date', 'soft_deadline', 'hard_deadline', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'grade_type', 'send_reminders', 'is_active')
    search_fields = ('name', 'description')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'grade_type', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Deadlines', {
            'fields': ('soft_deadline', 'hard_deadline')
        }),
        ('Notifications', {
            'fields': ('send_reminders', 'reminder_days')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(EnrollmentWindow)
class EnrollmentWindowAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_term', 'start_date', 'end_date', 'student_level', 'min_gpa', 'priority_order', 'is_active')
    list_filter = ('academic_term__academic_year__university', 'is_active')
    search_fields = ('name', 'description', 'student_level', 'program_codes', 'major_codes')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'name', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'start_time', 'end_date', 'end_time')
        }),
        ('Eligibility Criteria', {
            'fields': ('student_level', 'min_gpa', 'min_credits_earned', 'max_credits_earned')
        }),
        ('Program/Major Restrictions', {
            'fields': ('program_codes', 'major_codes')
        }),
        ('Priority', {
            'fields': ('priority_order',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(AcademicEvent)
class AcademicEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'start_date', 'start_time', 'location', 'is_mandatory', 'is_cancelled', 'is_active')
    list_filter = ('event_type', 'is_mandatory', 'is_virtual', 'is_cancelled', 'is_active', 'show_to_students', 'show_to_faculty')
    search_fields = ('title', 'description', 'location')
    date_hierarchy = 'start_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_term', 'title', 'event_type', 'description')
        }),
        ('Date/Time', {
            'fields': ('start_date', 'start_time', 'end_date', 'end_time')
        }),
        ('Location', {
            'fields': ('location', 'room', 'is_virtual', 'virtual_link')
        }),
        ('Attendance', {
            'fields': ('is_mandatory', 'requires_registration', 'max_attendees')
        }),
        ('Visibility', {
            'fields': ('show_to_students', 'show_to_faculty', 'show_to_staff', 'show_to_public')
        }),
        ('Organizer', {
            'fields': ('organizer', 'contact_email', 'contact_phone')
        }),
        ('Status', {
            'fields': ('is_cancelled', 'is_active')
        }),
    )



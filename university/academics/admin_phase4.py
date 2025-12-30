"""
Admin interfaces for Phase 4: Course Offering & Scheduling System
"""
from django.contrib import admin
from .models import (
    Building,
    Room,
    TimeBlock,
    CourseOffering,
    CourseSection,
    MeetingPattern,
    FacultyAssignment,
    RoomAssignment,
    SpecialSchedule,
    SectionEnrollment,
    Waitlist,
    EnrollmentCapacity,
    ScheduleConflict,
)


# =====================================================================
# FACILITIES
# =====================================================================

class RoomInline(admin.TabularInline):
    model = Room
    extra = 0
    fields = ['room_number', 'name', 'room_type', 'floor', 'capacity', 'is_active']
    show_change_link = True


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'campus', 'floors', 'is_accessible', 'is_active']
    list_filter = ['is_active', 'is_accessible', 'has_elevator', 'campus']
    search_fields = ['code', 'name', 'address']
    inlines = [RoomInline]
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['university', 'code', 'name', 'short_name']
        }),
        ('Location', {
            'fields': ['address', 'campus', 'latitude', 'longitude']
        }),
        ('Building Details', {
            'fields': ['floors', 'year_built']
        }),
        ('Accessibility', {
            'fields': ['is_accessible', 'has_elevator']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
    ]


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'room_type', 'floor', 'capacity', 'exam_capacity', 
                   'has_projector', 'is_schedulable', 'is_active']
    list_filter = ['building', 'room_type', 'is_schedulable', 'is_accessible', 'is_active',
                  'has_projector', 'has_computer', 'has_whiteboard']
    search_fields = ['room_number', 'name', 'building__code', 'building__name']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['building', 'room_number', 'name', 'room_type', 'floor']
        }),
        ('Capacity', {
            'fields': ['capacity', 'exam_capacity']
        }),
        ('Features', {
            'fields': ['has_projector', 'has_computer', 'has_whiteboard', 
                      'has_smartboard', 'has_video_conference', 'has_recording']
        }),
        ('Scheduling', {
            'fields': ['is_schedulable', 'requires_approval', 'is_accessible']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
    ]


@admin.register(TimeBlock)
class TimeBlockAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'start_time', 'end_time', 'duration_minutes', 'is_active']
    list_filter = ['is_active', 'university']
    search_fields = ['code', 'name']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['university', 'code', 'name']
        }),
        ('Time', {
            'fields': ['start_time', 'end_time', 'days_of_week', 'duration_minutes']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
    ]


# =====================================================================
# COURSE OFFERINGS
# =====================================================================

class CourseSectionInline(admin.TabularInline):
    model = CourseSection
    extra = 0
    fields = ['section_number', 'crn', 'delivery_mode', 'capacity', 'enrolled_count', 'status']
    readonly_fields = ['enrolled_count']
    show_change_link = True


@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    list_display = ['course', 'academic_term', 'offering_number', 'coordinator', 
                   'total_seats', 'total_enrolled', 'status', 'is_active']
    list_filter = ['academic_term', 'status', 'is_active', 'is_honors', 'is_online', 'is_hybrid']
    search_fields = ['course__code', 'course__title', 'offering_number']
    date_hierarchy = 'created_at'
    inlines = [CourseSectionInline]
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['course', 'academic_term', 'offering_number', 'coordinator']
        }),
        ('Enrollment', {
            'fields': ['total_seats', 'total_enrolled', 'total_waitlisted']
        }),
        ('Dates', {
            'fields': ['start_date', 'end_date']
        }),
        ('Special Flags', {
            'fields': ['is_honors', 'is_online', 'is_hybrid']
        }),
        ('Status', {
            'fields': ['status', 'is_active', 'notes']
        }),
    ]
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


class MeetingPatternInline(admin.TabularInline):
    model = MeetingPattern
    extra = 0
    fields = ['meeting_type', 'days_of_week', 'start_time', 'end_time', 'room', 'instructor']
    show_change_link = True


class FacultyAssignmentInline(admin.TabularInline):
    model = FacultyAssignment
    extra = 0
    fields = ['faculty', 'role', 'credit_hours', 'percentage', 'is_active']
    show_change_link = True


class RoomAssignmentInline(admin.TabularInline):
    model = RoomAssignment
    extra = 0
    fields = ['room', 'meeting_type', 'days_of_week', 'start_time', 'end_time']
    show_change_link = True


@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'crn', 'delivery_mode', 'capacity', 'enrolled_count', 
                   'seats_available', 'waitlist_count', 'status', 'is_active']
    list_filter = ['course_offering__academic_term', 'delivery_mode', 'status', 'is_active',
                  'requires_permission', 'is_honors', 'is_writing_intensive']
    search_fields = ['section_number', 'crn', 'course_offering__course__code', 
                    'course_offering__course__title']
    readonly_fields = ['enrolled_count', 'waitlist_count', 'seats_available']
    inlines = [MeetingPatternInline, FacultyAssignmentInline, RoomAssignmentInline]

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_offering', 'section_number', 'crn', 'delivery_mode']
        }),
        ('Enrollment', {
            'fields': ['capacity', 'enrolled_count', 'seats_available',
                      'waitlist_capacity', 'waitlist_count']
        }),
        ('Enrollment Controls', {
            'fields': ['requires_permission', 'requires_prerequisite_check']
        }),
        ('Restrictions', {
            'fields': ['restricted_to_majors', 'restricted_to_levels', 'min_class_standing']
        }),
        ('Fees', {
            'fields': ['additional_fee', 'fee_description']
        }),
        ('Special Flags', {
            'fields': ['is_honors', 'is_writing_intensive', 'is_service_learning']
        }),
        ('Status', {
            'fields': ['status', 'is_active', 'notes', 'syllabus_url']
        }),
    ]


# =====================================================================
# SCHEDULING
# =====================================================================

@admin.register(MeetingPattern)
class MeetingPatternAdmin(admin.ModelAdmin):
    list_display = ['course_section', 'meeting_type', 'days_of_week', 'start_time',
                   'end_time', 'room', 'instructor', 'is_active']
    list_filter = ['meeting_type', 'is_active']
    search_fields = ['course_section__section_number', 'course_section__course_offering__course__code']

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'meeting_type']
        }),
        ('Time', {
            'fields': ['start_time', 'end_time', 'days_of_week']
        }),
        ('Location & Instructor', {
            'fields': ['room', 'instructor']
        }),
        ('Dates', {
            'fields': ['start_date', 'end_date']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
    ]


@admin.register(FacultyAssignment)
class FacultyAssignmentAdmin(admin.ModelAdmin):
    list_display = ['faculty', 'course_section', 'role', 'credit_hours', 'percentage', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['faculty__user__first_name', 'faculty__user__last_name',
                    'course_section__course_offering__course__code']

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'faculty', 'role']
        }),
        ('Workload', {
            'fields': ['credit_hours', 'percentage']
        }),
        ('Dates', {
            'fields': ['start_date', 'end_date']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
    ]


@admin.register(RoomAssignment)
class RoomAssignmentAdmin(admin.ModelAdmin):
    list_display = ['room', 'course_section', 'meeting_type', 'days_of_week',
                   'start_time', 'end_time', 'is_active']
    list_filter = ['room__building', 'is_active']
    search_fields = ['room__room_number', 'room__building__code',
                    'course_section__course_offering__course__code']

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'room', 'meeting_type']
        }),
        ('Time', {
            'fields': ['start_time', 'end_time', 'days_of_week']
        }),
        ('Dates', {
            'fields': ['start_date', 'end_date']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
    ]


@admin.register(SpecialSchedule)
class SpecialScheduleAdmin(admin.ModelAdmin):
    list_display = ['course_section', 'event_type', 'title', 'date', 'start_time',
                   'end_time', 'room', 'is_active']
    list_filter = ['event_type', 'is_active']
    search_fields = ['title', 'course_section__course_offering__course__code']
    date_hierarchy = 'date'

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'event_type', 'title', 'description']
        }),
        ('Date & Time', {
            'fields': ['date', 'start_time', 'end_time']
        }),
        ('Location', {
            'fields': ['room', 'location_notes']
        }),
        ('Status', {
            'fields': ['is_active']
        }),
    ]


# =====================================================================
# ENROLLMENT
# =====================================================================

@admin.register(SectionEnrollment)
class SectionEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course_section', 'status', 'grading_option', 'credits',
                   'enrollment_date', 'is_active']
    list_filter = ['status', 'grading_option', 'is_active']
    search_fields = ['student__email', 'student__first_name', 'student__last_name',
                    'course_section__course_offering__course__code']
    date_hierarchy = 'enrollment_date'

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'student', 'status']
        }),
        ('Grading', {
            'fields': ['grading_option', 'credits']
        }),
        ('Permissions', {
            'fields': ['permission_number', 'permission_granted_by', 'permission_granted_date']
        }),
        ('Drop/Withdrawal', {
            'fields': ['drop_date', 'withdrawal_date']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
    ]


@admin.register(Waitlist)
class WaitlistAdmin(admin.ModelAdmin):
    list_display = ['student', 'course_section', 'position', 'status', 'added_date',
                   'notification_sent', 'is_active']
    list_filter = ['status', 'notification_sent', 'is_active']
    search_fields = ['student__email', 'student__first_name', 'student__last_name',
                    'course_section__course_offering__course__code']
    date_hierarchy = 'added_date'

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'student', 'position', 'status']
        }),
        ('Notification', {
            'fields': ['notification_sent', 'notification_sent_date']
        }),
        ('Enrollment/Removal', {
            'fields': ['enrolled_date', 'removed_date', 'removal_reason']
        }),
        ('Status', {
            'fields': ['is_active', 'notes']
        }),
    ]


@admin.register(EnrollmentCapacity)
class EnrollmentCapacityAdmin(admin.ModelAdmin):
    list_display = ['course_section', 'capacity', 'waitlist_capacity', 'effective_date',
                   'changed_by', 'reason']
    list_filter = ['effective_date']
    search_fields = ['course_section__course_offering__course__code', 'reason']
    date_hierarchy = 'effective_date'

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'capacity', 'waitlist_capacity']
        }),
        ('Change Details', {
            'fields': ['reason', 'effective_date', 'changed_by']
        }),
    ]


@admin.register(ScheduleConflict)
class ScheduleConflictAdmin(admin.ModelAdmin):
    list_display = ['course_section', 'conflict_type', 'severity', 'is_resolved',
                   'detected_date', 'resolved_date']
    list_filter = ['conflict_type', 'severity', 'is_resolved']
    search_fields = ['course_section__course_offering__course__code', 'description']
    date_hierarchy = 'detected_date'

    fieldsets = [
        ('Basic Information', {
            'fields': ['course_section', 'conflict_type', 'severity', 'description']
        }),
        ('Related Objects', {
            'fields': ['conflicting_section', 'student']
        }),
        ('Resolution', {
            'fields': ['is_resolved', 'resolved_date', 'resolved_by', 'resolution_notes']
        }),
    ]


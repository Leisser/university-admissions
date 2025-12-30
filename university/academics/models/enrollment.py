"""
Phase 4: Course Offering & Scheduling System - Enrollment
Models for section enrollment, waitlists, and conflicts
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from .offerings import CourseSection


class SectionEnrollment(models.Model):
    """Student enrollment in a course section"""
    ENROLLMENT_STATUS = [
        ('enrolled', 'Enrolled'),
        ('dropped', 'Dropped'),
        ('withdrawn', 'Withdrawn'),
        ('completed', 'Completed'),
    ]
    
    GRADING_OPTIONS = [
        ('letter', 'Letter Grade'),
        ('pass_fail', 'Pass/Fail'),
        ('audit', 'Audit'),
        ('credit_no_credit', 'Credit/No Credit'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='enrollments')
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='section_enrollments')
    
    # Enrollment details
    enrollment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=ENROLLMENT_STATUS, default='enrolled')
    
    # Grading
    grading_option = models.CharField(max_length=20, choices=GRADING_OPTIONS, default='letter')
    
    # Credits
    credits = models.DecimalField(max_digits=5, decimal_places=2, 
                                 help_text="Credits for this enrollment (can vary for variable credit courses)")
    
    # Permissions
    permission_number = models.CharField(max_length=50, blank=True, 
                                        help_text="Permission/override number if required")
    permission_granted_by = models.ForeignKey('core.User', null=True, blank=True, 
                                             on_delete=models.SET_NULL, related_name='+')
    permission_granted_date = models.DateTimeField(null=True, blank=True)
    
    # Drop/Withdrawal
    drop_date = models.DateTimeField(null=True, blank=True)
    withdrawal_date = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_section_enrollment'
        unique_together = ['course_section', 'student']
        ordering = ['-enrollment_date']
        verbose_name = 'Section Enrollment'
        verbose_name_plural = 'Section Enrollments'
    
    def __str__(self):
        return f"{self.student} - {self.course_section}"


class Waitlist(models.Model):
    """Waitlist for full course sections"""
    WAITLIST_STATUS = [
        ('active', 'Active'),
        ('enrolled', 'Enrolled from Waitlist'),
        ('removed', 'Removed'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='waitlist_entries')
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='waitlist_entries')
    
    # Waitlist details
    position = models.IntegerField(validators=[MinValueValidator(1)])
    added_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=WAITLIST_STATUS, default='active')
    
    # Notification
    notification_sent = models.BooleanField(default=False)
    notification_sent_date = models.DateTimeField(null=True, blank=True)
    
    # Enrollment from waitlist
    enrolled_date = models.DateTimeField(null=True, blank=True)
    removed_date = models.DateTimeField(null=True, blank=True)
    removal_reason = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_waitlist'
        unique_together = ['course_section', 'student']
        ordering = ['course_section', 'position']
        verbose_name = 'Waitlist Entry'
        verbose_name_plural = 'Waitlist Entries'
    
    def __str__(self):
        return f"{self.student} - {self.course_section} (Position {self.position})"


class EnrollmentCapacity(models.Model):
    """Enrollment capacity tracking and history"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='capacity_history')
    
    # Capacity
    capacity = models.IntegerField(validators=[MinValueValidator(1)])
    waitlist_capacity = models.IntegerField(default=0)
    
    # Reason for change
    reason = models.CharField(max_length=200, blank=True)
    
    # Effective date
    effective_date = models.DateTimeField(auto_now_add=True)
    
    # Changed by
    changed_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'academics_enrollment_capacity'
        ordering = ['-effective_date']
        verbose_name = 'Enrollment Capacity'
        verbose_name_plural = 'Enrollment Capacities'
    
    def __str__(self):
        return f"{self.course_section} - Capacity: {self.capacity} ({self.effective_date})"


class ScheduleConflict(models.Model):
    """Detected scheduling conflicts"""
    CONFLICT_TYPES = [
        ('time', 'Time Conflict'),
        ('room', 'Room Double-Booking'),
        ('faculty', 'Faculty Double-Booking'),
        ('student', 'Student Schedule Conflict'),
        ('prerequisite', 'Prerequisite Not Met'),
        ('capacity', 'Over Capacity'),
        ('other', 'Other'),
    ]
    
    SEVERITY_LEVELS = [
        ('critical', 'Critical'),
        ('warning', 'Warning'),
        ('info', 'Information'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='conflicts')
    
    # Conflict details
    conflict_type = models.CharField(max_length=20, choices=CONFLICT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='warning')
    description = models.TextField()
    
    # Related objects (optional)
    conflicting_section = models.ForeignKey(CourseSection, null=True, blank=True, 
                                           on_delete=models.CASCADE, related_name='causing_conflicts')
    student = models.ForeignKey('core.User', null=True, blank=True, 
                               on_delete=models.CASCADE, related_name='schedule_conflicts')
    
    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolved_date = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey('core.User', null=True, blank=True, 
                                   on_delete=models.SET_NULL, related_name='+')
    resolution_notes = models.TextField(blank=True)
    
    # Metadata
    detected_date = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_schedule_conflict'
        ordering = ['-detected_date', 'severity']
        verbose_name = 'Schedule Conflict'
        verbose_name_plural = 'Schedule Conflicts'
    
    def __str__(self):
        return f"{self.conflict_type} - {self.course_section} ({self.severity})"


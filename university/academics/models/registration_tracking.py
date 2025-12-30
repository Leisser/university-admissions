"""
Phase 5: Student Course Registration System - Tracking
Models for registration history, status, and attempts
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from .offerings import CourseSection
from .calendar import AcademicTerm


class RegistrationStatus(models.Model):
    """Overall registration status for a student in a term"""
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('on_hold', 'On Hold'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_statuses')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_statuses')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    # Enrollment
    total_credits_registered = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_courses_registered = models.IntegerField(default=0)
    
    # Dates
    first_registration_date = models.DateTimeField(null=True, blank=True)
    last_registration_date = models.DateTimeField(null=True, blank=True)
    
    # Flags
    is_full_time = models.BooleanField(default=False)
    is_part_time = models.BooleanField(default=False)
    has_holds = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_registration_status'
        unique_together = ['student', 'academic_term']
        ordering = ['-academic_term', 'student']
        verbose_name = 'Registration Status'
        verbose_name_plural = 'Registration Statuses'
    
    def __str__(self):
        return f"{self.student} - {self.academic_term} ({self.status})"


class RegistrationHistory(models.Model):
    """History of registration actions"""
    ACTION_TYPES = [
        ('add', 'Add Course'),
        ('drop', 'Drop Course'),
        ('swap', 'Swap Course'),
        ('waitlist_add', 'Add to Waitlist'),
        ('waitlist_remove', 'Remove from Waitlist'),
        ('permission_granted', 'Permission Granted'),
        ('hold_placed', 'Hold Placed'),
        ('hold_removed', 'Hold Removed'),
        ('cart_add', 'Add to Cart'),
        ('cart_remove', 'Remove from Cart'),
        ('validate', 'Validation Check'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_history')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_history')
    
    # Action details
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    course_section = models.ForeignKey(CourseSection, null=True, blank=True, 
                                      on_delete=models.SET_NULL, related_name='registration_history')
    
    # Details
    description = models.TextField()
    credits = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Result
    was_successful = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    
    # Performed by
    performed_by = models.ForeignKey('core.User', null=True, blank=True, 
                                    on_delete=models.SET_NULL, related_name='+',
                                    help_text="User who performed action (may be different from student)")
    
    # IP tracking
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Metadata
    action_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'academics_registration_history'
        ordering = ['-action_date']
        verbose_name = 'Registration History'
        verbose_name_plural = 'Registration Histories'
        indexes = [
            models.Index(fields=['student', 'academic_term', '-action_date']),
            models.Index(fields=['action_type', '-action_date']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.action_type} ({self.action_date})"


class RegistrationAttempt(models.Model):
    """Individual registration attempt (for tracking failures)"""
    ATTEMPT_STATUS = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_attempts')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_attempts')
    
    # Attempt details
    attempt_number = models.IntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=ATTEMPT_STATUS)
    
    # Courses attempted
    courses_attempted = models.IntegerField(default=0)
    courses_successful = models.IntegerField(default=0)
    courses_failed = models.IntegerField(default=0)
    
    # Credits
    credits_attempted = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    credits_registered = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Errors
    error_summary = models.TextField(blank=True, help_text="Summary of errors encountered")
    
    # Timing
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'academics_registration_attempt'
        ordering = ['-start_time']
        verbose_name = 'Registration Attempt'
        verbose_name_plural = 'Registration Attempts'
        indexes = [
            models.Index(fields=['student', 'academic_term', '-start_time']),
        ]
    
    def __str__(self):
        return f"{self.student} - Attempt #{self.attempt_number} ({self.status})"


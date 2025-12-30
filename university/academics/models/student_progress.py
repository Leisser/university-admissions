"""
Phase 5: Student Course Registration System - Progress
Models for student schedule, validation, and degree progress
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .offerings import CourseSection
from .calendar import AcademicTerm
from .curriculum import ProgramVersion


class StudentSchedule(models.Model):
    """Student's course schedule for a term"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='schedules')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='student_schedules')
    
    # Schedule details
    total_credits = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_courses = models.IntegerField(default=0)
    
    # Status
    is_finalized = models.BooleanField(default=False, 
                                      help_text="Schedule is locked and cannot be changed")
    finalized_date = models.DateTimeField(null=True, blank=True)
    
    # Validation
    is_validated = models.BooleanField(default=False)
    last_validated = models.DateTimeField(null=True, blank=True)
    has_conflicts = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_student_schedule'
        unique_together = ['student', 'academic_term']
        ordering = ['-academic_term', 'student']
        verbose_name = 'Student Schedule'
        verbose_name_plural = 'Student Schedules'
    
    def __str__(self):
        return f"{self.student} - {self.academic_term}"


class ScheduleValidation(models.Model):
    """Validation results for a student's schedule"""
    VALIDATION_TYPES = [
        ('time_conflict', 'Time Conflict'),
        ('prerequisite', 'Prerequisite Not Met'),
        ('corequisite', 'Corequisite Not Met'),
        ('credit_limit', 'Credit Limit Exceeded'),
        ('duplicate', 'Duplicate Course'),
        ('restriction', 'Restriction Violation'),
        ('capacity', 'Section Full'),
        ('hold', 'Registration Hold'),
        ('other', 'Other'),
    ]
    
    SEVERITY_LEVELS = [
        ('error', 'Error - Blocks Registration'),
        ('warning', 'Warning - Allows with Override'),
        ('info', 'Information Only'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='schedule_validations')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='schedule_validations')
    course_section = models.ForeignKey(CourseSection, null=True, blank=True, 
                                      on_delete=models.CASCADE, related_name='validations')
    
    # Validation details
    validation_type = models.CharField(max_length=20, choices=VALIDATION_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='error')
    message = models.TextField()
    
    # Related section (for conflicts)
    conflicting_section = models.ForeignKey(CourseSection, null=True, blank=True, 
                                           on_delete=models.CASCADE, related_name='causing_validations')
    
    # Resolution
    can_override = models.BooleanField(default=False)
    override_required = models.CharField(max_length=100, blank=True, 
                                        help_text="Type of override needed")
    
    is_resolved = models.BooleanField(default=False)
    resolved_date = models.DateTimeField(null=True, blank=True)
    resolution_method = models.CharField(max_length=200, blank=True)
    
    # Metadata
    validation_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'academics_schedule_validation'
        ordering = ['-validation_date', 'severity']
        verbose_name = 'Schedule Validation'
        verbose_name_plural = 'Schedule Validations'
        indexes = [
            models.Index(fields=['student', 'academic_term', '-validation_date']),
            models.Index(fields=['validation_type', 'severity']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.validation_type} ({self.severity})"


class DegreeProgress(models.Model):
    """Student's progress toward degree completion"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='degree_progress')
    program_version = models.ForeignKey(ProgramVersion, on_delete=models.CASCADE, related_name='student_progress')
    
    # Progress metrics
    total_credits_earned = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total_credits_required = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    credits_remaining = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # GPA
    cumulative_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(4)])
    major_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                   validators=[MinValueValidator(0), MaxValueValidator(4)])
    
    # Completion
    percent_complete = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                          validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Requirements
    requirements_met = models.IntegerField(default=0)
    requirements_total = models.IntegerField(default=0)
    requirements_in_progress = models.IntegerField(default=0)
    
    # Expected completion
    expected_graduation_term = models.ForeignKey(AcademicTerm, null=True, blank=True, 
                                                on_delete=models.SET_NULL, related_name='+')
    
    # Status
    is_on_track = models.BooleanField(default=True)
    
    # Last calculation
    last_calculated = models.DateTimeField(auto_now=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_degree_progress'
        unique_together = ['student', 'program_version']
        ordering = ['student', 'program_version']
        verbose_name = 'Degree Progress'
        verbose_name_plural = 'Degree Progress'
    
    def __str__(self):
        return f"{self.student} - {self.program_version} ({self.percent_complete}%)"


class EnrollmentVerification(models.Model):
    """Enrollment verification for students"""
    VERIFICATION_TYPES = [
        ('full_time', 'Full-Time Enrollment'),
        ('part_time', 'Part-Time Enrollment'),
        ('degree_seeking', 'Degree-Seeking Status'),
        ('good_standing', 'Good Academic Standing'),
        ('financial_aid', 'Financial Aid Eligibility'),
        ('insurance', 'Insurance Purposes'),
        ('loan_deferment', 'Loan Deferment'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='enrollment_verifications')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='enrollment_verifications')
    
    # Verification details
    verification_type = models.CharField(max_length=20, choices=VERIFICATION_TYPES)
    verification_number = models.CharField(max_length=50, unique=True)
    
    # Enrollment details
    credits_enrolled = models.DecimalField(max_digits=5, decimal_places=2)
    is_full_time = models.BooleanField(default=False)
    enrollment_status = models.CharField(max_length=50)
    
    # Requested by
    requested_by = models.CharField(max_length=200, help_text="Organization or person requesting")
    purpose = models.TextField()
    
    # Dates
    issue_date = models.DateField(auto_now_add=True)
    valid_until = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_enrollment_verification'
        ordering = ['-issue_date']
        verbose_name = 'Enrollment Verification'
        verbose_name_plural = 'Enrollment Verifications'
    
    def __str__(self):
        return f"{self.verification_number} - {self.student} ({self.verification_type})"


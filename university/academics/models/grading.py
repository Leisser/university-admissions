"""
Phase 6: Grading & Assessment System - Grading
Models for grade scales, schemes, and submissions
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from .enrollment import SectionEnrollment


class GradeScale(models.Model):
    """Grade scale definition (e.g., A, B, C or 4.0 scale)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey('core.University', on_delete=models.CASCADE, related_name='grade_scales')
    
    # Scale details
    name = models.CharField(max_length=100, help_text="e.g., 'Standard Letter Grade', '4.0 Scale'")
    code = models.CharField(max_length=20, help_text="e.g., 'LETTER', 'NUMERIC'")
    description = models.TextField(blank=True)
    
    # Scale type
    scale_type = models.CharField(max_length=20, choices=[
        ('letter', 'Letter Grade (A, B, C)'),
        ('numeric', 'Numeric (0-100)'),
        ('gpa', 'GPA Scale (0.0-4.0)'),
        ('pass_fail', 'Pass/Fail'),
        ('satisfactory', 'Satisfactory/Unsatisfactory'),
        ('other', 'Other'),
    ], default='letter')
    
    # Range
    min_value = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                   help_text="Minimum value (e.g., 0 for 0-100 scale)")
    max_value = models.DecimalField(max_digits=5, decimal_places=2, default=100,
                                   help_text="Maximum value (e.g., 100 for 0-100 scale)")
    
    # Status
    is_default = models.BooleanField(default=False, help_text="Default scale for university")
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_grade_scale'
        unique_together = ['university', 'code']
        ordering = ['university', 'name']
        verbose_name = 'Grade Scale'
        verbose_name_plural = 'Grade Scales'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class GradeScheme(models.Model):
    """Individual grade within a scale (e.g., A = 90-100)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    grade_scale = models.ForeignKey(GradeScale, on_delete=models.CASCADE, related_name='grades')
    
    # Grade details
    grade = models.CharField(max_length=10, help_text="e.g., 'A', 'B+', 'Pass'")
    grade_points = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                      help_text="GPA points (e.g., 4.0 for A)")
    
    # Range
    min_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)],
                                        help_text="Minimum percentage for this grade")
    max_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)],
                                        help_text="Maximum percentage for this grade")
    
    # Properties
    is_passing = models.BooleanField(default=True, help_text="Does this grade count as passing?")
    counts_toward_gpa = models.BooleanField(default=True, help_text="Include in GPA calculation?")
    
    # Display
    display_order = models.IntegerField(default=0, help_text="Order for display (lower = first)")
    description = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_grade_scheme'
        ordering = ['grade_scale', 'display_order', '-min_percentage']
        verbose_name = 'Grade Scheme'
        verbose_name_plural = 'Grade Schemes'
    
    def __str__(self):
        return f"{self.grade} ({self.grade_points} points)"


class GradeSubmission(models.Model):
    """Grade submission for a student in a course section"""
    SUBMISSION_STATUS = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('posted', 'Posted to Transcript'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    section_enrollment = models.ForeignKey(SectionEnrollment, on_delete=models.CASCADE, 
                                          related_name='grade_submissions')
    
    # Grade details
    grade = models.CharField(max_length=10, help_text="Letter grade (A, B, C, etc.)")
    grade_points = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                      help_text="GPA points for this grade")
    numeric_grade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                       validators=[MinValueValidator(0), MaxValueValidator(100)],
                                       help_text="Numeric grade (0-100)")
    
    # Submission details
    status = models.CharField(max_length=20, choices=SUBMISSION_STATUS, default='draft')
    submitted_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True,
                                    related_name='submitted_grades')
    submitted_date = models.DateTimeField(null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='approved_grades')
    approved_date = models.DateTimeField(null=True, blank=True)
    
    # Posting
    posted_date = models.DateTimeField(null=True, blank=True,
                                      help_text="When grade was posted to transcript")
    
    # Comments
    comments = models.TextField(blank=True, help_text="Instructor comments")
    internal_notes = models.TextField(blank=True, help_text="Internal notes (not visible to student)")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_grade_submission'
        ordering = ['-submitted_date']
        verbose_name = 'Grade Submission'
        verbose_name_plural = 'Grade Submissions'
        indexes = [
            models.Index(fields=['status', '-submitted_date']),
        ]
    
    def __str__(self):
        return f"{self.section_enrollment.student} - {self.grade} ({self.status})"


class GradeChange(models.Model):
    """Grade change request and approval"""
    CHANGE_TYPES = [
        ('correction', 'Grade Correction'),
        ('appeal', 'Grade Appeal'),
        ('incomplete_resolution', 'Incomplete Grade Resolution'),
        ('administrative', 'Administrative Change'),
        ('other', 'Other'),
    ]

    CHANGE_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    grade_submission = models.ForeignKey(GradeSubmission, on_delete=models.CASCADE,
                                        related_name='grade_changes')

    # Change details
    change_type = models.CharField(max_length=30, choices=CHANGE_TYPES)
    old_grade = models.CharField(max_length=10)
    new_grade = models.CharField(max_length=10)
    old_grade_points = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    new_grade_points = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)

    # Request
    reason = models.TextField(help_text="Reason for grade change")
    requested_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True,
                                    related_name='requested_grade_changes')
    requested_date = models.DateTimeField(auto_now_add=True)

    # Supporting documents
    supporting_documents = models.TextField(blank=True, help_text="Links or references to documents")

    # Approval
    status = models.CharField(max_length=20, choices=CHANGE_STATUS, default='pending')
    reviewed_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='reviewed_grade_changes')
    reviewed_date = models.DateTimeField(null=True, blank=True)
    review_comments = models.TextField(blank=True)

    # Final approval (for appeals)
    final_approver = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                      related_name='final_approved_grade_changes')
    final_approval_date = models.DateTimeField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_grade_change'
        ordering = ['-requested_date']
        verbose_name = 'Grade Change'
        verbose_name_plural = 'Grade Changes'

    def __str__(self):
        return f"{self.grade_submission.section_enrollment.student} - {self.old_grade} → {self.new_grade}"


class IncompleteGrade(models.Model):
    """Incomplete grade tracking and resolution"""
    RESOLUTION_STATUS = [
        ('active', 'Active - In Progress'),
        ('extended', 'Extended'),
        ('resolved', 'Resolved - Grade Submitted'),
        ('expired', 'Expired - Converted to F'),
        ('withdrawn', 'Withdrawn'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    grade_submission = models.OneToOneField(GradeSubmission, on_delete=models.CASCADE,
                                           related_name='incomplete_grade')

    # Incomplete details
    reason = models.TextField(help_text="Reason for incomplete grade")
    work_remaining = models.TextField(help_text="Description of work remaining")

    # Deadlines
    original_deadline = models.DateField(help_text="Original deadline to complete work")
    extended_deadline = models.DateField(null=True, blank=True,
                                        help_text="Extended deadline if granted")

    # Status
    status = models.CharField(max_length=20, choices=RESOLUTION_STATUS, default='active')

    # Resolution
    resolved_grade = models.CharField(max_length=10, blank=True,
                                     help_text="Final grade after completion")
    resolved_date = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)

    # Approval
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True,
                                   related_name='approved_incompletes')
    approved_date = models.DateTimeField(null=True, blank=True)

    # Reminders
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_date = models.DateTimeField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_incomplete_grade'
        ordering = ['original_deadline']
        verbose_name = 'Incomplete Grade'
        verbose_name_plural = 'Incomplete Grades'

    def __str__(self):
        return f"{self.grade_submission.section_enrollment.student} - I ({self.status})"

    @property
    def is_overdue(self):
        """Check if incomplete is past deadline"""
        deadline = self.extended_deadline or self.original_deadline
        return timezone.now().date() > deadline and self.status == 'active'


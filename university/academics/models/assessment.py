"""
Phase 6: Grading & Assessment System - Assessment
Models for academic standing and course assessments
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from .calendar import AcademicTerm
from .offerings import CourseSection


class AcademicStanding(models.Model):
    """Student's academic standing for a term"""
    STANDING_TYPES = [
        ('good_standing', 'Good Standing'),
        ('deans_list', "Dean's List"),
        ('honors', 'Honors'),
        ('probation', 'Academic Probation'),
        ('warning', 'Academic Warning'),
        ('suspension', 'Academic Suspension'),
        ('dismissal', 'Academic Dismissal'),
        ('readmission', 'Readmission'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='academic_standings')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='academic_standings')
    
    # Standing details
    standing = models.CharField(max_length=20, choices=STANDING_TYPES)
    
    # GPA at time of determination
    term_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                  validators=[MinValueValidator(0), MaxValueValidator(4)])
    cumulative_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(4)])
    
    # Credits
    term_credits_attempted = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    term_credits_earned = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    cumulative_credits_earned = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Determination
    determination_date = models.DateField(default=timezone.now)
    determined_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='determined_standings')
    
    # Reason and notes
    reason = models.TextField(blank=True, help_text="Reason for this standing")
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    # Actions required
    actions_required = models.TextField(blank=True, 
                                       help_text="Actions student must take (e.g., meet with advisor)")
    
    # Notification
    notification_sent = models.BooleanField(default=False)
    notification_sent_date = models.DateTimeField(null=True, blank=True)
    
    # Appeal
    can_appeal = models.BooleanField(default=False)
    appeal_deadline = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_academic_standing'
        unique_together = ['student', 'academic_term']
        ordering = ['-academic_term', 'student']
        verbose_name = 'Academic Standing'
        verbose_name_plural = 'Academic Standings'
    
    def __str__(self):
        return f"{self.student} - {self.standing} ({self.academic_term})"


class Assessment(models.Model):
    """Course assessment/assignment definition"""
    ASSESSMENT_TYPES = [
        ('exam', 'Exam'),
        ('midterm', 'Midterm Exam'),
        ('final', 'Final Exam'),
        ('quiz', 'Quiz'),
        ('assignment', 'Assignment'),
        ('project', 'Project'),
        ('presentation', 'Presentation'),
        ('lab', 'Lab Work'),
        ('participation', 'Participation'),
        ('discussion', 'Discussion'),
        ('paper', 'Paper/Essay'),
        ('portfolio', 'Portfolio'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='assessments')
    
    # Assessment details
    title = models.CharField(max_length=200)
    assessment_type = models.CharField(max_length=20, choices=ASSESSMENT_TYPES)
    description = models.TextField(blank=True)
    
    # Grading
    max_points = models.DecimalField(max_digits=6, decimal_places=2, 
                                    validators=[MinValueValidator(0)],
                                    help_text="Maximum points possible")
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                validators=[MinValueValidator(0), MaxValueValidator(100)],
                                help_text="Weight in final grade (%)")
    
    # Dates
    assigned_date = models.DateField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    available_from = models.DateTimeField(null=True, blank=True,
                                         help_text="When assessment becomes available")
    available_until = models.DateTimeField(null=True, blank=True,
                                          help_text="When assessment is no longer available")
    
    # Submission
    allows_late_submission = models.BooleanField(default=False)
    late_penalty_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                              validators=[MinValueValidator(0), MaxValueValidator(100)],
                                              help_text="Penalty per day late (%)")
    
    # Settings
    is_required = models.BooleanField(default=True)
    is_group_work = models.BooleanField(default=False)
    max_group_size = models.IntegerField(null=True, blank=True,
                                        validators=[MinValueValidator(1)])
    
    # Rubric
    rubric = models.TextField(blank=True, help_text="Grading rubric or criteria")
    
    # Status
    is_published = models.BooleanField(default=False, help_text="Visible to students")
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    class Meta:
        db_table = 'academics_assessment'
        ordering = ['course_section', 'due_date', 'title']
        verbose_name = 'Assessment'
        verbose_name_plural = 'Assessments'
    
    def __str__(self):
        return f"{self.course_section} - {self.title}"
    
    @property
    def is_overdue(self):
        """Check if assessment is past due"""
        if not self.due_date:
            return False
        return timezone.now() > self.due_date


class AssessmentSubmission(models.Model):
    """Student submission for an assessment"""
    SUBMISSION_STATUS = [
        ('not_submitted', 'Not Submitted'),
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('late', 'Late Submission'),
        ('graded', 'Graded'),
        ('returned', 'Returned to Student'),
        ('resubmitted', 'Resubmitted'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='assessment_submissions')

    # Submission details
    status = models.CharField(max_length=20, choices=SUBMISSION_STATUS, default='not_submitted')
    submission_text = models.TextField(blank=True, help_text="Text submission")
    submission_file = models.FileField(upload_to='assessment_submissions/', null=True, blank=True)
    submission_url = models.URLField(blank=True, help_text="External submission URL")

    # Dates
    submitted_date = models.DateTimeField(null=True, blank=True)
    is_late = models.BooleanField(default=False)
    days_late = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Grading
    points_earned = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True,
                                       validators=[MinValueValidator(0)])
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                    validators=[MinValueValidator(0), MaxValueValidator(100)])

    # Feedback
    feedback = models.TextField(blank=True, help_text="Instructor feedback")
    graded_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name='graded_submissions')
    graded_date = models.DateTimeField(null=True, blank=True)

    # Rubric scores (JSON)
    rubric_scores = models.TextField(blank=True, help_text="JSON of rubric item scores")

    # Resubmission
    allows_resubmission = models.BooleanField(default=False)
    resubmission_deadline = models.DateTimeField(null=True, blank=True)
    resubmission_count = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Group work
    group_members = models.TextField(blank=True, help_text="Comma-separated list of group member IDs")

    # Plagiarism check
    plagiarism_checked = models.BooleanField(default=False)
    plagiarism_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                          validators=[MinValueValidator(0), MaxValueValidator(100)],
                                          help_text="Similarity percentage")
    plagiarism_report_url = models.URLField(blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_assessment_submission'
        unique_together = ['assessment', 'student']
        ordering = ['-submitted_date']
        verbose_name = 'Assessment Submission'
        verbose_name_plural = 'Assessment Submissions'
        indexes = [
            models.Index(fields=['status', '-submitted_date']),
            models.Index(fields=['assessment', 'student']),
        ]

    def __str__(self):
        return f"{self.student} - {self.assessment.title} ({self.status})"

    @property
    def grade_percentage(self):
        """Calculate grade as percentage"""
        if self.points_earned is None or self.assessment.max_points == 0:
            return None
        return (self.points_earned / self.assessment.max_points) * 100


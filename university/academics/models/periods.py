"""
Phase 3: Academic Calendar & Terms System - Periods
Models for add/drop periods, exam periods, grading periods, etc.
"""
import uuid
from datetime import date
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .calendar import AcademicTerm


class AddDropPeriod(models.Model):
    """Add/Drop period configuration for a term"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='add_drop_periods')
    
    # Period details
    name = models.CharField(max_length=200, help_text="e.g., 'Add Period', 'Drop Period'")
    description = models.TextField(blank=True)
    
    # Dates
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Permissions
    can_add_courses = models.BooleanField(default=True)
    can_drop_courses = models.BooleanField(default=True)
    can_swap_courses = models.BooleanField(default=True)
    
    # Restrictions
    requires_advisor_approval = models.BooleanField(default=False)
    requires_instructor_approval = models.BooleanField(default=False)
    max_credits_allowed = models.IntegerField(null=True, blank=True)
    
    # Fees
    has_add_fee = models.BooleanField(default=False)
    add_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    has_drop_fee = models.BooleanField(default=False)
    drop_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Refund policy
    refund_percentage = models.IntegerField(
        default=100,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage of tuition refunded for dropped courses"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_add_drop_period'
        ordering = ['start_date']
        verbose_name = 'Add/Drop Period'
        verbose_name_plural = 'Add/Drop Periods'
    
    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"


class WithdrawalPeriod(models.Model):
    """Course withdrawal period configuration"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='withdrawal_periods')
    
    # Period details
    name = models.CharField(max_length=200, help_text="e.g., 'Withdrawal Period', 'Late Withdrawal'")
    description = models.TextField(blank=True)
    
    # Dates
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Permissions
    requires_advisor_approval = models.BooleanField(default=True)
    requires_dean_approval = models.BooleanField(default=False)
    requires_documentation = models.BooleanField(default=False)
    
    # Grade impact
    grade_notation = models.CharField(max_length=5, default='W', help_text="Grade shown on transcript (e.g., W, WP, WF)")
    affects_gpa = models.BooleanField(default=False)
    
    # Refund
    refund_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Limits
    max_withdrawals_per_term = models.IntegerField(null=True, blank=True)
    max_withdrawals_per_program = models.IntegerField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_withdrawal_period'
        ordering = ['start_date']
        verbose_name = 'Withdrawal Period'
        verbose_name_plural = 'Withdrawal Periods'
    
    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"


class ExamPeriod(models.Model):
    """Examination period configuration"""
    EXAM_TYPES = [
        ('midterm', 'Midterm Exams'),
        ('final', 'Final Exams'),
        ('makeup', 'Makeup Exams'),
        ('comprehensive', 'Comprehensive Exams'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='exam_periods')
    
    # Period details
    name = models.CharField(max_length=200)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPES)
    description = models.TextField(blank=True)
    
    # Dates
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Schedule
    schedule_published_date = models.DateField(null=True, blank=True)
    conflicts_deadline = models.DateField(null=True, blank=True, help_text="Deadline to report exam conflicts")
    
    # Rules
    classes_suspended = models.BooleanField(default=True)
    reading_days = models.IntegerField(default=0, help_text="Study days before exams")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_exam_period'
        ordering = ['start_date']
        verbose_name = 'Exam Period'
        verbose_name_plural = 'Exam Periods'
    
    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"


class GradingPeriod(models.Model):
    """Grade submission period for faculty"""
    GRADE_TYPES = [
        ('midterm', 'Midterm Grades'),
        ('final', 'Final Grades'),
        ('incomplete', 'Incomplete Grades'),
        ('makeup', 'Makeup Grades'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='grading_periods')

    # Period details
    name = models.CharField(max_length=200)
    grade_type = models.CharField(max_length=20, choices=GRADE_TYPES)
    description = models.TextField(blank=True)

    # Dates
    start_date = models.DateField()
    end_date = models.DateField()

    # Deadlines
    soft_deadline = models.DateField(null=True, blank=True, help_text="Recommended deadline")
    hard_deadline = models.DateField(help_text="Absolute deadline")

    # Notifications
    send_reminders = models.BooleanField(default=True)
    reminder_days = models.IntegerField(default=3, help_text="Days before deadline to send reminder")

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_grading_period'
        ordering = ['start_date']
        verbose_name = 'Grading Period'
        verbose_name_plural = 'Grading Periods'

    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"


class EnrollmentWindow(models.Model):
    """Enrollment windows for specific student groups"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='enrollment_windows')

    # Window details
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Dates
    start_date = models.DateField()
    start_time = models.TimeField()
    end_date = models.DateField()
    end_time = models.TimeField()

    # Eligibility criteria
    student_level = models.CharField(max_length=50, blank=True, help_text="e.g., 'Senior', 'Junior'")
    min_gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    min_credits_earned = models.IntegerField(null=True, blank=True)
    max_credits_earned = models.IntegerField(null=True, blank=True)

    # Program/major restrictions
    program_codes = models.TextField(blank=True, help_text="Comma-separated program codes")
    major_codes = models.TextField(blank=True, help_text="Comma-separated major codes")

    # Priority
    priority_order = models.IntegerField(default=0, help_text="Lower number = higher priority")

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_enrollment_window'
        ordering = ['priority_order', 'start_date']
        verbose_name = 'Enrollment Window'
        verbose_name_plural = 'Enrollment Windows'

    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"


class AcademicEvent(models.Model):
    """General academic events (orientations, convocations, etc.)"""
    EVENT_TYPES = [
        ('orientation', 'Orientation'),
        ('convocation', 'Convocation'),
        ('commencement', 'Commencement'),
        ('graduation', 'Graduation'),
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('conference', 'Conference'),
        ('meeting', 'Meeting'),
        ('deadline', 'Deadline'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, null=True, blank=True, on_delete=models.CASCADE, related_name='events')

    # Event details
    title = models.CharField(max_length=200)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    description = models.TextField(blank=True)

    # Date/time
    start_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)

    # Location
    location = models.CharField(max_length=200, blank=True)
    room = models.CharField(max_length=100, blank=True)
    is_virtual = models.BooleanField(default=False)
    virtual_link = models.URLField(blank=True)

    # Attendance
    is_mandatory = models.BooleanField(default=False)
    requires_registration = models.BooleanField(default=False)
    max_attendees = models.IntegerField(null=True, blank=True)

    # Visibility
    show_to_students = models.BooleanField(default=True)
    show_to_faculty = models.BooleanField(default=True)
    show_to_staff = models.BooleanField(default=True)
    show_to_public = models.BooleanField(default=False)

    # Organizer
    organizer = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='organized_events')
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)

    # Status
    is_cancelled = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_academic_event'
        ordering = ['start_date', 'start_time']
        verbose_name = 'Academic Event'
        verbose_name_plural = 'Academic Events'

    def __str__(self):
        return f"{self.title} - {self.start_date}"



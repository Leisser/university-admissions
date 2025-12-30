"""
Phase 3: Academic Calendar & Terms System
Models for academic years, terms, calendars, and important dates
"""
import uuid
from datetime import date, timedelta
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import University


class AcademicYear(models.Model):
    """Academic year definition (e.g., 2024-2025)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='academic_years')
    
    # Year identification
    year_code = models.CharField(max_length=20, help_text="e.g., 2024-2025, AY2024")
    name = models.CharField(max_length=100, help_text="e.g., Academic Year 2024-2025")
    
    # Dates
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Status
    is_current = models.BooleanField(default=False, help_text="Is this the current academic year?")
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    class Meta:
        db_table = 'academics_academic_year'
        unique_together = ['university', 'year_code']
        ordering = ['-start_date']
        verbose_name = 'Academic Year'
        verbose_name_plural = 'Academic Years'
    
    def __str__(self):
        return f"{self.university.code} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Ensure only one current year per university
        if self.is_current:
            AcademicYear.objects.filter(university=self.university, is_current=True).exclude(id=self.id).update(is_current=False)
        super().save(*args, **kwargs)


class AcademicTerm(models.Model):
    """Academic term/semester within a year"""
    TERM_TYPES = [
        ('fall', 'Fall Semester'),
        ('spring', 'Spring Semester'),
        ('summer', 'Summer Session'),
        ('winter', 'Winter Session'),
        ('trimester_1', 'Trimester 1'),
        ('trimester_2', 'Trimester 2'),
        ('trimester_3', 'Trimester 3'),
        ('quarter_1', 'Quarter 1'),
        ('quarter_2', 'Quarter 2'),
        ('quarter_3', 'Quarter 3'),
        ('quarter_4', 'Quarter 4'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms')
    
    # Term identification
    term_code = models.CharField(max_length=20, help_text="e.g., FALL2024, S1-2024")
    name = models.CharField(max_length=100, help_text="e.g., Fall 2024")
    term_type = models.CharField(max_length=20, choices=TERM_TYPES)
    term_number = models.IntegerField(help_text="Sequential number within academic year (1, 2, 3...)")
    
    # Dates
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Term details
    weeks_count = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(52)])
    is_summer_term = models.BooleanField(default=False)
    is_intersession = models.BooleanField(default=False, help_text="Short intensive session")
    
    # Credit limits
    max_credits_full_time = models.IntegerField(default=18)
    min_credits_full_time = models.IntegerField(default=12)
    max_credits_part_time = models.IntegerField(default=11)
    
    # Status
    is_current = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    class Meta:
        db_table = 'academics_academic_term'
        unique_together = ['academic_year', 'term_code']
        ordering = ['academic_year', 'term_number']
        verbose_name = 'Academic Term'
        verbose_name_plural = 'Academic Terms'
    
    def __str__(self):
        return f"{self.name} ({self.academic_year.year_code})"
    
    def save(self, *args, **kwargs):
        # Ensure only one current term per university
        if self.is_current:
            AcademicTerm.objects.filter(
                academic_year__university=self.academic_year.university,
                is_current=True
            ).exclude(id=self.id).update(is_current=False)
        super().save(*args, **kwargs)


class AcademicCalendar(models.Model):
    """Master calendar for an academic term"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.OneToOneField(AcademicTerm, on_delete=models.CASCADE, related_name='calendar')
    
    # Calendar details
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Key dates
    classes_begin = models.DateField()
    classes_end = models.DateField()
    finals_begin = models.DateField()
    finals_end = models.DateField()
    
    # Registration dates
    registration_opens = models.DateField()
    registration_closes = models.DateField()
    late_registration_deadline = models.DateField(null=True, blank=True)
    
    # Add/Drop dates
    add_deadline = models.DateField()
    drop_deadline = models.DateField()
    withdrawal_deadline = models.DateField()
    
    # Grade submission
    grade_submission_deadline = models.DateField()
    final_grade_deadline = models.DateField()

    # Status
    is_published = models.BooleanField(default=False, help_text="Is calendar published to students?")
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')

    class Meta:
        db_table = 'academics_academic_calendar'
        verbose_name = 'Academic Calendar'
        verbose_name_plural = 'Academic Calendars'

    def __str__(self):
        return f"Calendar: {self.academic_term.name}"


class Holiday(models.Model):
    """University holidays and breaks"""
    HOLIDAY_TYPES = [
        ('national', 'National Holiday'),
        ('religious', 'Religious Holiday'),
        ('university', 'University Holiday'),
        ('break', 'Academic Break'),
        ('recess', 'Recess'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='holidays')
    academic_term = models.ForeignKey(AcademicTerm, null=True, blank=True, on_delete=models.CASCADE, related_name='holidays')

    # Holiday details
    name = models.CharField(max_length=200)
    holiday_type = models.CharField(max_length=20, choices=HOLIDAY_TYPES)
    description = models.TextField(blank=True)

    # Dates
    start_date = models.DateField()
    end_date = models.DateField()

    # Impact
    classes_suspended = models.BooleanField(default=True)
    offices_closed = models.BooleanField(default=False)

    # Recurrence
    is_recurring = models.BooleanField(default=False)
    recurrence_pattern = models.CharField(max_length=100, blank=True, help_text="e.g., 'Annual', 'Every Monday'")

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_holiday'
        ordering = ['start_date']
        verbose_name = 'Holiday'
        verbose_name_plural = 'Holidays'

    def __str__(self):
        return f"{self.name} ({self.start_date})"


class ImportantDate(models.Model):
    """Important academic dates and deadlines"""
    DATE_CATEGORIES = [
        ('registration', 'Registration'),
        ('add_drop', 'Add/Drop'),
        ('withdrawal', 'Withdrawal'),
        ('exam', 'Examination'),
        ('grade', 'Grading'),
        ('payment', 'Payment'),
        ('housing', 'Housing'),
        ('financial_aid', 'Financial Aid'),
        ('graduation', 'Graduation'),
        ('orientation', 'Orientation'),
        ('advising', 'Advising'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='important_dates')

    # Date details
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=DATE_CATEGORIES)
    description = models.TextField(blank=True)

    # Date/time
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True, help_text="For multi-day events")

    # Visibility
    show_to_students = models.BooleanField(default=True)
    show_to_faculty = models.BooleanField(default=True)
    show_to_staff = models.BooleanField(default=True)

    # Priority
    is_deadline = models.BooleanField(default=False)
    priority = models.IntegerField(default=0, help_text="Higher number = higher priority")

    # Notifications
    send_reminder = models.BooleanField(default=False)
    reminder_days_before = models.IntegerField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_important_date'
        ordering = ['date', 'time']
        verbose_name = 'Important Date'
        verbose_name_plural = 'Important Dates'

    def __str__(self):
        return f"{self.title} - {self.date}"


class RegistrationPeriod(models.Model):
    """Registration periods for different student groups"""
    REGISTRATION_TYPES = [
        ('early', 'Early Registration'),
        ('priority', 'Priority Registration'),
        ('regular', 'Regular Registration'),
        ('late', 'Late Registration'),
        ('open', 'Open Registration'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_periods')

    # Period details
    name = models.CharField(max_length=200)
    registration_type = models.CharField(max_length=20, choices=REGISTRATION_TYPES)
    description = models.TextField(blank=True)

    # Dates
    start_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_date = models.DateField()
    end_time = models.TimeField(null=True, blank=True)

    # Eligibility
    student_level = models.CharField(max_length=50, blank=True, help_text="e.g., 'Senior', 'Graduate'")
    min_credits_earned = models.IntegerField(null=True, blank=True)
    max_credits_earned = models.IntegerField(null=True, blank=True)

    # Fees
    has_late_fee = models.BooleanField(default=False)
    late_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_registration_period'
        ordering = ['start_date', 'start_time']
        verbose_name = 'Registration Period'
        verbose_name_plural = 'Registration Periods'

    def __str__(self):
        return f"{self.name} - {self.academic_term.name}"



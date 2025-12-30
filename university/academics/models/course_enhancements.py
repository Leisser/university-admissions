"""
Course Enhancement Models
- Learning Outcomes
- Course Materials
- Placement Tests
- Prerequisite Waivers
- Prerequisite Checks
- Office Hours
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .courses import Course
from .organization import Faculty


class CourseLearningOutcome(models.Model):
    """Learning outcomes for courses"""
    OUTCOME_TYPES = [
        ('knowledge', 'Knowledge'),
        ('skill', 'Skill'),
        ('attitude', 'Attitude/Value'),
        ('competency', 'Competency'),
    ]
    
    BLOOM_LEVELS = [
        ('remember', 'Remember'),
        ('understand', 'Understand'),
        ('apply', 'Apply'),
        ('analyze', 'Analyze'),
        ('evaluate', 'Evaluate'),
        ('create', 'Create'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='learning_outcomes')
    
    # Outcome details
    outcome_number = models.IntegerField(help_text="e.g., 1, 2, 3")
    description = models.TextField(help_text="What students will be able to do")
    outcome_type = models.CharField(max_length=20, choices=OUTCOME_TYPES)
    bloom_level = models.CharField(max_length=20, choices=BLOOM_LEVELS, blank=True)
    
    # Assessment
    assessment_method = models.TextField(blank=True, 
                                        help_text="How this outcome is assessed")
    
    # Program outcomes mapping
    maps_to_program_outcomes = models.JSONField(default=list, blank=True,
                                               help_text="Program-level outcomes this supports")
    
    # Display order
    display_order = models.IntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_course_learning_outcome'
        ordering = ['course', 'display_order', 'outcome_number']
        unique_together = ['course', 'outcome_number']
        verbose_name = 'Course Learning Outcome'
        verbose_name_plural = 'Course Learning Outcomes'
    
    def __str__(self):
        return f"{self.course.code} - Outcome {self.outcome_number}"


class CourseMaterial(models.Model):
    """Required and recommended course materials"""
    MATERIAL_TYPES = [
        ('textbook', 'Textbook'),
        ('ebook', 'E-Book'),
        ('article', 'Article/Paper'),
        ('software', 'Software'),
        ('equipment', 'Equipment'),
        ('online_resource', 'Online Resource'),
        ('other', 'Other'),
    ]
    
    REQUIREMENT_LEVELS = [
        ('required', 'Required'),
        ('recommended', 'Recommended'),
        ('optional', 'Optional'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    
    # Material details
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPES)
    title = models.CharField(max_length=300)
    author = models.CharField(max_length=200, blank=True)
    edition = models.CharField(max_length=50, blank=True)
    publisher = models.CharField(max_length=200, blank=True)
    publication_year = models.IntegerField(null=True, blank=True)
    
    # Identification
    isbn = models.CharField(max_length=20, blank=True, verbose_name='ISBN')
    url = models.URLField(blank=True)
    
    # Requirement
    requirement_level = models.CharField(max_length=20, choices=REQUIREMENT_LEVELS, 
                                        default='required')
    
    # Cost
    estimated_cost = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True)
    
    # Display order
    display_order = models.IntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_course_material'
        ordering = ['course', 'requirement_level', 'display_order']
        verbose_name = 'Course Material'
        verbose_name_plural = 'Course Materials'
    
    def __str__(self):
        return f"{self.course.code}: {self.title}"


class PlacementTest(models.Model):
    """Placement tests for course placement"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=200, help_text="e.g., Math Placement Test")
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    
    # Test details
    duration_minutes = models.IntegerField(null=True, blank=True)
    max_score = models.IntegerField()
    passing_score = models.IntegerField()
    
    # Courses this test places into
    places_into_courses = models.ManyToManyField(Course, related_name='placement_tests',
                                                 blank=True)
    
    # Validity
    validity_period_days = models.IntegerField(default=365,
                                              help_text="How long test results are valid")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_placement_test'
        ordering = ['name']
        verbose_name = 'Placement Test'
        verbose_name_plural = 'Placement Tests'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class PrerequisiteWaiver(models.Model):
    """Waiver of course prerequisites"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
        ('expired', 'Expired'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('admissions.Student', on_delete=models.CASCADE,
                               related_name='prerequisite_waivers')
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                              related_name='prerequisite_waivers')

    # Waiver details
    reason = models.TextField(help_text="Student's reason for requesting waiver")
    supporting_documents = models.FileField(upload_to='prerequisite_waivers/',
                                           null=True, blank=True)

    # Request
    requested_date = models.DateTimeField(auto_now_add=True)
    requested_by = models.ForeignKey('core.User', on_delete=models.CASCADE,
                                    related_name='prerequisite_waiver_requests')

    # Decision
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(Faculty, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='approved_prerequisite_waivers')
    decision_date = models.DateTimeField(null=True, blank=True)
    decision_notes = models.TextField(blank=True)

    # Validity
    # TODO: Add AcademicTerm relationship in Phase 3
    # valid_for_term = models.ForeignKey('AcademicTerm', null=True, blank=True, on_delete=models.SET_NULL,
    #                                   help_text="Specific term this waiver is valid for")
    expiration_date = models.DateField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_prerequisite_waiver'
        ordering = ['-requested_date']
        verbose_name = 'Prerequisite Waiver'
        verbose_name_plural = 'Prerequisite Waivers'

    def __str__(self):
        return f"{self.student.student_id} - {self.course.code} waiver ({self.status})"


class PrerequisiteCheck(models.Model):
    """Log of prerequisite checks performed"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('admissions.Student', on_delete=models.CASCADE,
                               related_name='prerequisite_checks')
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                              related_name='prerequisite_checks')

    # Check results
    check_date = models.DateTimeField(auto_now_add=True)
    prerequisites_met = models.BooleanField()

    # Details
    missing_prerequisites = models.JSONField(default=list,
                                            help_text="List of missing prerequisite courses")
    missing_requirements = models.JSONField(default=list,
                                           help_text="List of other missing requirements (GPA, etc.)")
    warnings = models.JSONField(default=list,
                               help_text="Non-blocking warnings")

    # Waivers applied
    waivers_applied = models.ManyToManyField(PrerequisiteWaiver, blank=True,
                                            related_name='checks_applied_to')

    # Context
    # TODO: Add AcademicTerm relationship in Phase 3
    # checked_for_term = models.ForeignKey('AcademicTerm', null=True, blank=True, on_delete=models.SET_NULL)
    checked_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL)

    # Result details (full JSON of check)
    check_details = models.JSONField(default=dict)

    class Meta:
        db_table = 'academics_prerequisite_check'
        ordering = ['-check_date']
        verbose_name = 'Prerequisite Check'
        verbose_name_plural = 'Prerequisite Checks'
        indexes = [
            models.Index(fields=['student', 'course']),
            models.Index(fields=['check_date']),
        ]

    def __str__(self):
        status = "✓ Met" if self.prerequisites_met else "✗ Not Met"
        return f"{self.student.student_id} - {self.course.code}: {status}"


class OfficeHours(models.Model):
    """Faculty office hours"""
    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    MEETING_TYPES = [
        ('in_person', 'In-Person'),
        ('virtual', 'Virtual'),
        ('hybrid', 'Hybrid (Both)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='office_hours')

    # Schedule
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()

    # Location
    meeting_type = models.CharField(max_length=20, choices=MEETING_TYPES, default='in_person')
    location = models.CharField(max_length=200, blank=True,
                               help_text="Office location or meeting room")
    virtual_meeting_url = models.URLField(blank=True)
    virtual_meeting_id = models.CharField(max_length=100, blank=True)

    # Availability
    is_by_appointment_only = models.BooleanField(default=False)
    max_students_per_slot = models.IntegerField(default=1,
                                                help_text="For appointment-based hours")

    # Term-specific
    # TODO: Add AcademicTerm relationship in Phase 3
    # term = models.ForeignKey('AcademicTerm', null=True, blank=True,
    #                         on_delete=models.CASCADE,
    #                         related_name='office_hours',
    #                         help_text="Leave blank for permanent office hours")

    # Recurrence
    is_recurring = models.BooleanField(default=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Notes
    notes = models.TextField(blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_office_hours'
        ordering = ['faculty', 'day_of_week', 'start_time']
        verbose_name = 'Office Hours'
        verbose_name_plural = 'Office Hours'

    def __str__(self):
        day_name = dict(self.DAYS_OF_WEEK)[self.day_of_week]
        return f"{self.faculty.get_full_name()} - {day_name} {self.start_time}-{self.end_time}"


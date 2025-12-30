"""
Phase 4: Course Offering & Scheduling System - Offerings
Models for course offerings and sections
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .courses import Course
from .calendar import AcademicTerm
from .organization import Faculty, Department


class CourseOffering(models.Model):
    """Course offering for a specific term"""
    OFFERING_STATUS = [
        ('planned', 'Planned'),
        ('open', 'Open for Registration'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='offerings')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='course_offerings')
    
    # Offering details
    offering_number = models.CharField(max_length=20, help_text="Unique identifier for this offering")
    
    # Coordinator
    coordinator = models.ForeignKey(Faculty, null=True, blank=True, on_delete=models.SET_NULL, 
                                   related_name='coordinated_offerings',
                                   help_text="Faculty member coordinating this offering")
    
    # Enrollment
    total_seats = models.IntegerField(default=0, help_text="Total seats across all sections")
    total_enrolled = models.IntegerField(default=0, help_text="Total students enrolled")
    total_waitlisted = models.IntegerField(default=0, help_text="Total students on waitlist")
    
    # Dates (can override term dates)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=OFFERING_STATUS, default='planned')
    is_active = models.BooleanField(default=True)
    
    # Special flags
    is_honors = models.BooleanField(default=False)
    is_online = models.BooleanField(default=False)
    is_hybrid = models.BooleanField(default=False)
    
    # Notes
    notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    class Meta:
        db_table = 'academics_course_offering'
        unique_together = ['course', 'academic_term', 'offering_number']
        ordering = ['academic_term', 'course']
        verbose_name = 'Course Offering'
        verbose_name_plural = 'Course Offerings'
    
    def __str__(self):
        return f"{self.course.code} - {self.academic_term.name}"


class CourseSection(models.Model):
    """Individual section of a course offering"""
    SECTION_STATUS = [
        ('planned', 'Planned'),
        ('open', 'Open'),
        ('full', 'Full'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ]
    
    DELIVERY_MODES = [
        ('in_person', 'In-Person'),
        ('online_sync', 'Online Synchronous'),
        ('online_async', 'Online Asynchronous'),
        ('hybrid', 'Hybrid'),
        ('hyflex', 'HyFlex'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='sections')
    
    # Section identification
    section_number = models.CharField(max_length=10, help_text="e.g., 001, A, L1")
    crn = models.CharField(max_length=20, unique=True, help_text="Course Reference Number")
    
    # Delivery
    delivery_mode = models.CharField(max_length=20, choices=DELIVERY_MODES, default='in_person')
    
    # Enrollment capacity
    capacity = models.IntegerField(validators=[MinValueValidator(1)])
    enrolled_count = models.IntegerField(default=0)
    waitlist_capacity = models.IntegerField(default=0, help_text="Maximum waitlist size")
    waitlist_count = models.IntegerField(default=0)
    
    # Enrollment controls
    requires_permission = models.BooleanField(default=False, help_text="Requires instructor permission")
    requires_prerequisite_check = models.BooleanField(default=True)
    
    # Restrictions
    restricted_to_majors = models.TextField(blank=True, help_text="Comma-separated major codes")
    restricted_to_levels = models.TextField(blank=True, help_text="Comma-separated levels (freshman, sophomore, etc.)")
    min_class_standing = models.CharField(max_length=20, blank=True)
    
    # Fees
    additional_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0, 
                                        help_text="Additional section fee (e.g., lab fee)")
    fee_description = models.CharField(max_length=200, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=SECTION_STATUS, default='planned')
    is_active = models.BooleanField(default=True)
    
    # Special flags
    is_honors = models.BooleanField(default=False)
    is_writing_intensive = models.BooleanField(default=False)
    is_service_learning = models.BooleanField(default=False)
    
    # Notes
    notes = models.TextField(blank=True)
    syllabus_url = models.URLField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_course_section'
        unique_together = ['course_offering', 'section_number']
        ordering = ['course_offering', 'section_number']
        verbose_name = 'Course Section'
        verbose_name_plural = 'Course Sections'
    
    def __str__(self):
        return f"{self.course_offering.course.code} {self.section_number} - {self.course_offering.academic_term.term_code}"
    
    @property
    def seats_available(self):
        """Calculate available seats"""
        return max(0, self.capacity - self.enrolled_count)
    
    @property
    def is_full(self):
        """Check if section is full"""
        return self.enrolled_count >= self.capacity
    
    @property
    def waitlist_available(self):
        """Calculate available waitlist spots"""
        return max(0, self.waitlist_capacity - self.waitlist_count)


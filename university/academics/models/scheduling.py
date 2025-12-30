"""
Phase 4: Course Offering & Scheduling System - Scheduling
Models for class schedules, meeting patterns, and assignments
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from .offerings import CourseSection
from .facilities import Room, TimeBlock
from .organization import Faculty


class MeetingPattern(models.Model):
    """Meeting pattern for a course section"""
    MEETING_TYPES = [
        ('lecture', 'Lecture'),
        ('lab', 'Laboratory'),
        ('discussion', 'Discussion'),
        ('seminar', 'Seminar'),
        ('studio', 'Studio'),
        ('recitation', 'Recitation'),
        ('independent', 'Independent Study'),
        ('online', 'Online'),
    ]
    
    DAYS_OF_WEEK = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='meeting_patterns')
    
    # Meeting details
    meeting_type = models.CharField(max_length=20, choices=MEETING_TYPES, default='lecture')
    
    # Time
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Days (stored as comma-separated values)
    days_of_week = models.CharField(max_length=100, help_text="Comma-separated: monday,wednesday,friday")
    
    # Room
    room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL, related_name='meeting_patterns')
    
    # Instructor
    instructor = models.ForeignKey(Faculty, null=True, blank=True, on_delete=models.SET_NULL, related_name='meeting_patterns')
    
    # Dates (can be subset of term dates)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_meeting_pattern'
        ordering = ['course_section', 'meeting_type', 'start_time']
        verbose_name = 'Meeting Pattern'
        verbose_name_plural = 'Meeting Patterns'
    
    def __str__(self):
        days = self.days_of_week.replace(',', '')
        return f"{self.course_section} - {days} {self.start_time}-{self.end_time}"


class FacultyAssignment(models.Model):
    """Faculty assignment to a course section"""
    ASSIGNMENT_ROLES = [
        ('primary', 'Primary Instructor'),
        ('co_instructor', 'Co-Instructor'),
        ('teaching_assistant', 'Teaching Assistant'),
        ('grader', 'Grader'),
        ('lab_instructor', 'Lab Instructor'),
        ('guest', 'Guest Lecturer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='faculty_assignments')
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='section_assignments')
    
    # Assignment details
    role = models.CharField(max_length=20, choices=ASSIGNMENT_ROLES, default='primary')
    
    # Workload
    credit_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, 
                                      help_text="Credit hours for workload calculation")
    percentage = models.IntegerField(default=100, validators=[MinValueValidator(0)],
                                    help_text="Percentage of responsibility (for co-teaching)")
    
    # Dates
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_faculty_assignment'
        unique_together = ['course_section', 'faculty', 'role']
        ordering = ['course_section', 'role']
        verbose_name = 'Faculty Assignment'
        verbose_name_plural = 'Faculty Assignments'
    
    def __str__(self):
        return f"{self.faculty} - {self.course_section} ({self.role})"


class RoomAssignment(models.Model):
    """Room assignment to a course section"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='room_assignments')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='section_assignments')
    
    # Assignment details
    meeting_type = models.CharField(max_length=20, default='lecture', 
                                   help_text="lecture, lab, discussion, etc.")
    
    # Time
    start_time = models.TimeField()
    end_time = models.TimeField()
    days_of_week = models.CharField(max_length=100, help_text="Comma-separated days")
    
    # Dates
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_room_assignment'
        ordering = ['room', 'start_time']
        verbose_name = 'Room Assignment'
        verbose_name_plural = 'Room Assignments'
    
    def __str__(self):
        return f"{self.room} - {self.course_section}"


class SpecialSchedule(models.Model):
    """Special schedule events (exams, makeup classes, etc.)"""
    EVENT_TYPES = [
        ('exam', 'Exam'),
        ('makeup_class', 'Makeup Class'),
        ('review_session', 'Review Session'),
        ('field_trip', 'Field Trip'),
        ('guest_lecture', 'Guest Lecture'),
        ('cancelled', 'Class Cancelled'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='special_schedules')
    
    # Event details
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Date/Time
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Location
    room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL, related_name='special_schedules')
    location_notes = models.CharField(max_length=200, blank=True, help_text="For off-campus or special locations")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_special_schedule'
        ordering = ['date', 'start_time']
        verbose_name = 'Special Schedule'
        verbose_name_plural = 'Special Schedules'
    
    def __str__(self):
        return f"{self.course_section} - {self.title} ({self.date})"


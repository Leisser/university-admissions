"""
Phase 4: Course Offering & Scheduling System - Facilities
Models for buildings, rooms, and scheduling infrastructure
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import University


class Building(models.Model):
    """University buildings"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='buildings')
    
    # Building identification
    code = models.CharField(max_length=20, help_text="e.g., SCI, ENG, LIB")
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    
    # Location
    address = models.TextField(blank=True)
    campus = models.CharField(max_length=100, blank=True, help_text="Campus name if multi-campus")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Building details
    floors = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    year_built = models.IntegerField(null=True, blank=True)
    
    # Accessibility
    is_accessible = models.BooleanField(default=True, help_text="ADA accessible")
    has_elevator = models.BooleanField(default=False)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_building'
        unique_together = ['university', 'code']
        ordering = ['code']
        verbose_name = 'Building'
        verbose_name_plural = 'Buildings'
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Room(models.Model):
    """Classrooms and facilities"""
    ROOM_TYPES = [
        ('classroom', 'Classroom'),
        ('lab', 'Laboratory'),
        ('lecture_hall', 'Lecture Hall'),
        ('seminar', 'Seminar Room'),
        ('computer_lab', 'Computer Lab'),
        ('studio', 'Studio'),
        ('auditorium', 'Auditorium'),
        ('conference', 'Conference Room'),
        ('office', 'Office'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='rooms')
    
    # Room identification
    room_number = models.CharField(max_length=20, help_text="e.g., 101, A-205")
    name = models.CharField(max_length=200, blank=True, help_text="Optional room name")
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    
    # Location
    floor = models.IntegerField(validators=[MinValueValidator(-5), MaxValueValidator(100)])
    
    # Capacity
    capacity = models.IntegerField(validators=[MinValueValidator(1)])
    exam_capacity = models.IntegerField(null=True, blank=True, help_text="Capacity during exams (usually lower)")
    
    # Features
    has_projector = models.BooleanField(default=False)
    has_computer = models.BooleanField(default=False)
    has_whiteboard = models.BooleanField(default=False)
    has_smartboard = models.BooleanField(default=False)
    has_video_conference = models.BooleanField(default=False)
    has_recording = models.BooleanField(default=False)
    
    # Accessibility
    is_accessible = models.BooleanField(default=True)
    
    # Scheduling
    is_schedulable = models.BooleanField(default=True, help_text="Can be scheduled for classes")
    requires_approval = models.BooleanField(default=False, help_text="Requires special approval to book")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_room'
        unique_together = ['building', 'room_number']
        ordering = ['building', 'room_number']
        verbose_name = 'Room'
        verbose_name_plural = 'Rooms'
    
    def __str__(self):
        return f"{self.building.code} {self.room_number}"
    
    @property
    def full_name(self):
        """Return full room identifier"""
        return f"{self.building.code} {self.room_number}"


class TimeBlock(models.Model):
    """Standard time blocks for scheduling"""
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
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='time_blocks')
    
    # Time block identification
    code = models.CharField(max_length=20, help_text="e.g., MWF-9AM, TR-2PM")
    name = models.CharField(max_length=100, help_text="e.g., 'MWF 9:00-9:50 AM'")
    
    # Time
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Days (stored as comma-separated values)
    days_of_week = models.CharField(max_length=100, help_text="Comma-separated: monday,wednesday,friday")
    
    # Duration in minutes
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_time_block'
        unique_together = ['university', 'code']
        ordering = ['start_time', 'code']
        verbose_name = 'Time Block'
        verbose_name_plural = 'Time Blocks'
    
    def __str__(self):
        return f"{self.code} - {self.name}"


"""
Phase 5: Student Course Registration System - Registration
Models for registration cart, holds, and permissions
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from .offerings import CourseSection
from .calendar import AcademicTerm


class RegistrationCart(models.Model):
    """Shopping cart for course registration"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_carts')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_carts')
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_registration_cart'
        unique_together = ['student', 'academic_term']
        ordering = ['-created_at']
        verbose_name = 'Registration Cart'
        verbose_name_plural = 'Registration Carts'
    
    def __str__(self):
        return f"{self.student} - {self.academic_term}"
    
    @property
    def total_credits(self):
        """Calculate total credits in cart"""
        return sum(item.credits for item in self.items.filter(is_active=True))
    
    @property
    def item_count(self):
        """Count active items in cart"""
        return self.items.filter(is_active=True).count()


class CartItem(models.Model):
    """Individual course section in registration cart"""
    ITEM_STATUS = [
        ('pending', 'Pending'),
        ('validated', 'Validated'),
        ('error', 'Error'),
        ('registered', 'Registered'),
        ('removed', 'Removed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cart = models.ForeignKey(RegistrationCart, on_delete=models.CASCADE, related_name='items')
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='cart_items')
    
    # Registration details
    credits = models.DecimalField(max_digits=5, decimal_places=2, 
                                 help_text="Credits for this course")
    grading_option = models.CharField(max_length=20, default='letter',
                                     help_text="letter, pass_fail, audit, etc.")
    
    # Status
    status = models.CharField(max_length=20, choices=ITEM_STATUS, default='pending')
    
    # Validation
    has_errors = models.BooleanField(default=False)
    error_messages = models.TextField(blank=True, help_text="JSON array of error messages")
    
    # Waitlist
    add_to_waitlist = models.BooleanField(default=False, 
                                         help_text="Add to waitlist if section is full")
    
    # Priority
    priority = models.IntegerField(default=0, validators=[MinValueValidator(0)],
                                  help_text="Registration priority (higher = more important)")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    added_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_cart_item'
        unique_together = ['cart', 'course_section']
        ordering = ['-priority', 'added_date']
        verbose_name = 'Cart Item'
        verbose_name_plural = 'Cart Items'
    
    def __str__(self):
        return f"{self.cart.student} - {self.course_section}"


class RegistrationHold(models.Model):
    """Registration holds that prevent student registration"""
    HOLD_TYPES = [
        ('academic', 'Academic Hold'),
        ('financial', 'Financial Hold'),
        ('administrative', 'Administrative Hold'),
        ('advising', 'Advising Hold'),
        ('health', 'Health Hold'),
        ('disciplinary', 'Disciplinary Hold'),
        ('immunization', 'Immunization Hold'),
        ('library', 'Library Hold'),
        ('parking', 'Parking Hold'),
        ('other', 'Other'),
    ]
    
    SEVERITY_LEVELS = [
        ('critical', 'Critical - Blocks All Registration'),
        ('warning', 'Warning - Allows Registration with Override'),
        ('info', 'Information Only'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_holds')
    
    # Hold details
    hold_type = models.CharField(max_length=20, choices=HOLD_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='critical')
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Dates
    effective_date = models.DateField(default=timezone.now)
    expiration_date = models.DateField(null=True, blank=True, 
                                      help_text="Leave blank for indefinite hold")
    
    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolved_date = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey('core.User', null=True, blank=True, 
                                   on_delete=models.SET_NULL, related_name='+')
    resolution_notes = models.TextField(blank=True)
    
    # Contact
    contact_office = models.CharField(max_length=200, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')
    
    class Meta:
        db_table = 'academics_registration_hold'
        ordering = ['-severity', '-effective_date']
        verbose_name = 'Registration Hold'
        verbose_name_plural = 'Registration Holds'
    
    def __str__(self):
        return f"{self.student} - {self.title} ({self.hold_type})"


class CoursePermission(models.Model):
    """Permission/override to register for a course"""
    PERMISSION_TYPES = [
        ('instructor', 'Instructor Permission'),
        ('department', 'Department Override'),
        ('dean', 'Dean Override'),
        ('registrar', 'Registrar Override'),
        ('prerequisite', 'Prerequisite Waiver'),
        ('capacity', 'Capacity Override'),
        ('restriction', 'Restriction Override'),
        ('corequisite', 'Corequisite Waiver'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='course_permissions')
    course_section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='permissions')

    # Permission details
    permission_type = models.CharField(max_length=20, choices=PERMISSION_TYPES)
    permission_number = models.CharField(max_length=50, unique=True,
                                        help_text="Unique permission/override number")

    # Reason
    reason = models.TextField(help_text="Reason for granting permission")

    # Granted by
    granted_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True,
                                  related_name='granted_permissions')
    granted_date = models.DateTimeField(auto_now_add=True)

    # Validity
    valid_from = models.DateField(default=timezone.now)
    valid_until = models.DateField(null=True, blank=True,
                                  help_text="Leave blank for no expiration")

    # Usage
    is_used = models.BooleanField(default=False)
    used_date = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_revoked = models.BooleanField(default=False)
    revoked_date = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey('core.User', null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name='+')
    revocation_reason = models.TextField(blank=True)

    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_course_permission'
        ordering = ['-granted_date']
        verbose_name = 'Course Permission'
        verbose_name_plural = 'Course Permissions'

    def __str__(self):
        return f"{self.permission_number} - {self.student} - {self.course_section}"


class RegistrationAppointment(models.Model):
    """Registration appointment/time ticket for students"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='registration_appointments')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='registration_appointments')

    # Appointment time
    appointment_start = models.DateTimeField(help_text="When student can start registering")
    appointment_end = models.DateTimeField(null=True, blank=True,
                                          help_text="When appointment expires (optional)")

    # Priority
    priority_group = models.CharField(max_length=50, blank=True,
                                     help_text="e.g., Athletes, Honors, Seniors")
    priority_level = models.IntegerField(default=0, validators=[MinValueValidator(0)],
                                        help_text="Higher = earlier registration")

    # Criteria
    assigned_reason = models.TextField(blank=True,
                                      help_text="Why this appointment time was assigned")

    # Notification
    notification_sent = models.BooleanField(default=False)
    notification_sent_date = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='+')

    class Meta:
        db_table = 'academics_registration_appointment'
        unique_together = ['student', 'academic_term']
        ordering = ['appointment_start', '-priority_level']
        verbose_name = 'Registration Appointment'
        verbose_name_plural = 'Registration Appointments'

    def __str__(self):
        return f"{self.student} - {self.academic_term} ({self.appointment_start})"

    @property
    def is_open(self):
        """Check if appointment is currently open"""
        now = timezone.now()
        if now < self.appointment_start:
            return False
        if self.appointment_end and now > self.appointment_end:
            return False
        return True


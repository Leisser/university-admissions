
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from .managers import UserManager
import uuid
import re
from datetime import datetime


def generate_uni_id(model_class, criteria_data, prefix_length=2):
    """
    Generate a unique uni_id based on criteria (maximum 6 digits total).
    
    Args:
        model_class: The model class to generate ID for
        criteria_data: Dictionary containing criteria for ID generation
        prefix_length: Length of prefix to use (default 2)
    
    Returns:
        str: Generated uni_id (maximum 6 characters)
    """
    # Extract criteria
    name = criteria_data.get('name', '')
    date_joined = criteria_data.get('date_joined', timezone.now())
    age = criteria_data.get('age', None)
    university_code = criteria_data.get('university_code', '')
    account_type = criteria_data.get('account_type', '')
    
    # Generate prefix from name (first 2 characters, uppercase, alphanumeric only)
    if name:
        prefix = re.sub(r'[^A-Za-z0-9]', '', name.upper())[:prefix_length]
        if len(prefix) < prefix_length:
            prefix = prefix.ljust(prefix_length, 'X')
    else:
        prefix = 'UN'
    
    # Generate suffix based on criteria (remaining 4 digits)
    if model_class.__name__ == 'University':
        # For universities: 2-letter prefix + 4-digit sequence
        existing_count = model_class.objects.filter(
            uni_id__startswith=prefix
        ).count()
        suffix = f"{existing_count + 1:04d}"
        
    elif model_class.__name__ == 'User':
        # For users: 2-letter prefix + year (2 digits) + sequence (2 digits)
        year = date_joined.year % 100  # Last 2 digits of year
        existing_count = model_class.objects.filter(
            uni_id__startswith=f"{prefix}{year:02d}"
        ).count()
        suffix = f"{year:02d}{(existing_count + 1) % 100:02d}"
        
    elif model_class.__name__ == 'Account':
        # For accounts: 2-letter prefix + university code (1 digit) + account type (1 digit) + sequence (2 digits)
        if university_code and account_type:
            # Map university code to single digit
            uni_digit = str(hash(university_code) % 10)
            # Map account type to single digit
            type_mapping = {'student': '1', 'staff': '2', 'parent': '3', 'applicant': '4', 'alumni': '5'}
            type_digit = type_mapping.get(account_type, '0')
            
            existing_count = model_class.objects.filter(
                uni_id__startswith=f"{prefix}{uni_digit}{type_digit}"
            ).count()
            suffix = f"{uni_digit}{type_digit}{(existing_count + 1) % 100:02d}"
        else:
            # Fallback to date-based
            year = date_joined.year % 100
            month = date_joined.month
            existing_count = model_class.objects.filter(
                uni_id__startswith=f"{prefix}{year:02d}"
            ).count()
            suffix = f"{year:02d}{(existing_count + 1) % 100:02d}"
            
    elif model_class.__name__ == 'Intake':
        # For intakes: 2-letter prefix + year (2 digits) + sequence (2 digits)
        year = date_joined.year % 100
        existing_count = model_class.objects.filter(
            uni_id__startswith=f"{prefix}{year:02d}"
        ).count()
        suffix = f"{year:02d}{(existing_count + 1) % 100:02d}"
    else:
        # Default pattern: prefix + 4-digit sequence
        existing_count = model_class.objects.filter(
            uni_id__startswith=prefix
        ).count()
        suffix = f"{existing_count + 1:04d}"
    
    uni_id = f"{prefix}{suffix}"
    
    # Ensure uniqueness (if collision, increment last digit)
    counter = 1
    original_uni_id = uni_id
    while model_class.objects.filter(uni_id=uni_id).exists():
        # Try to increment the last digit
        if counter < 10:
            uni_id = f"{original_uni_id[:-1]}{counter}"
            counter += 1
        else:
            # If that fails, generate completely new ID
            uni_id = f"{prefix}{existing_count + counter:04d}"
        counter += 1
    
    return uni_id


class University(models.Model):
    """
    University/Institution Model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True, 
                             help_text="Auto-generated university identifier (6 characters)")
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    code = models.CharField(max_length=20, unique=True, blank=True)
    description = models.TextField(blank=True)
    
    # Contact Information
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line_1 = models.CharField(max_length=200, blank=True)
    address_line_2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state_province = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Additional Info
    logo = models.ImageField(upload_to='university_logos/', blank=True, null=True)
    established_year = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Universities"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.uni_id:
            criteria = {'name': self.name}
            self.uni_id = generate_uni_id(University, criteria)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.uni_id})"


class User(AbstractBaseUser, PermissionsMixin):
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated user identifier (6 characters)")
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ], blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    national_id = models.CharField(max_length=50, blank=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    active_account = models.ForeignKey('Account', on_delete=models.SET_NULL, null=True, blank=True, related_name='active_users')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    def get_full_name(self):
        return f"{self.first_name} {self.middle_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    def save(self, *args, **kwargs):
        if not self.uni_id:
            criteria = {
                'name': f"{self.first_name} {self.last_name}",
                'date_joined': self.date_joined
            }
            self.uni_id = generate_uni_id(User, criteria)
        super().save(*args, **kwargs)

    def get_age(self):
        if self.date_of_birth:
            today = timezone.now().date()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
        return None


class Account(models.Model):
    
    ACCOUNT_TYPES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('parent', 'Parent'),
        ('applicant', 'Applicant'),
        ('alumni', 'Alumni'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('pending', 'Pending'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated account identifier (6 characters)")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='accounts')
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    student_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    employee_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    department = models.CharField(max_length=100, blank=True)
    program = models.CharField(max_length=100, blank=True)
    year_of_admission = models.IntegerField(null=True, blank=True)
    expected_graduation = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'university', 'account_type']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.university.name} ({self.account_type})"

    def get_display_id(self):
        """Return the appropriate ID based on account type."""
        if self.account_type == 'student' and self.student_id:
            return self.student_id
        elif self.account_type == 'staff' and self.employee_id:
            return self.employee_id
        return self.uni_id

    def save(self, *args, **kwargs):
        if not self.uni_id:
            criteria = {
                'name': f"{self.user.first_name} {self.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code if self.university else '',
                'account_type': self.account_type
            }
            self.uni_id = generate_uni_id(Account, criteria)
        super().save(*args, **kwargs)


class Staff(models.Model):
    """Non-Academic Staff (Administrative, Support, etc.)"""
    STAFF_TYPES = [
        ('administrative', 'Administrative'),
        ('support', 'Support'),
        ('technical', 'Technical'),
        ('maintenance', 'Maintenance'),
        ('security', 'Security'),
        ('library', 'Library'),
        ('it', 'IT Support'),
        ('finance', 'Finance'),
        ('hr', 'Human Resources'),
        ('other', 'Other'),
    ]

    EMPLOYMENT_TYPES = [
        ('full_time', 'Full-Time'),
        ('part_time', 'Part-Time'),
        ('contract', 'Contract'),
        ('temporary', 'Temporary'),
        ('volunteer', 'Volunteer'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('on_leave', 'On Leave'),
        ('suspended', 'Suspended'),
        ('terminated', 'Terminated'),
        ('inactive', 'Inactive'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    
    # Identification
    staff_id = models.CharField(max_length=20, unique=True)
    
    # Personal Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    preferred_name = models.CharField(max_length=100, blank=True)
    
    # Contact
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    office_phone = models.CharField(max_length=20, blank=True)
    
    # Employment Details
    staff_type = models.CharField(max_length=20, choices=STAFF_TYPES, default='administrative')
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES, default='full_time')
    position = models.CharField(max_length=200, help_text="Job title/position")
    department = models.CharField(max_length=200, blank=True, help_text="Department or office")
    hire_date = models.DateField()
    termination_date = models.DateField(null=True, blank=True)
    
    # Office Location
    building = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)
    
    # Manager/Supervisor
    supervisor = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='subordinates')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_active = models.BooleanField(default=True)
    
    # Additional Info
    notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'core_staff'
        ordering = ['last_name', 'first_name']
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'

    def __str__(self):
        return f"{self.get_full_name()} ({self.staff_id})"

    def get_full_name(self):
        """Return full name"""
        if self.preferred_name:
            return f"{self.preferred_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return self.get_full_name()

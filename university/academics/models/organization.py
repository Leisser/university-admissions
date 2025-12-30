"""
Organizational Hierarchy Models
- Faculty (Organizational Unit)
- School/College
- Department
- Faculty (Teaching Staff)
- Faculty Appointments
- Department Leadership
- Faculty Ranks
- Research Groups
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import University, User


class FacultyOrganizational(models.Model):
    """Faculty - Top-level organizational unit (e.g., Faculty of Science, Faculty of Arts)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='faculties')
    name = models.CharField(max_length=200, help_text="e.g., Faculty of Engineering")
    code = models.CharField(max_length=20, help_text="e.g., FOE")
    description = models.TextField(blank=True)
    
    # Leadership
    dean = models.ForeignKey('Faculty', null=True, blank=True, on_delete=models.SET_NULL, 
                            related_name='faculties_as_dean')
    
    # Contact
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Location
    building = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    established_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_faculty_organizational'
        ordering = ['name']
        unique_together = ['university', 'code']
        verbose_name = 'Faculty (Organizational)'
        verbose_name_plural = 'Faculties (Organizational)'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class School(models.Model):
    """College/School - Academic division within a Faculty"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='schools')
    faculty = models.ForeignKey(FacultyOrganizational, on_delete=models.CASCADE, related_name='schools', 
                                null=True, blank=True, help_text="Faculty this school belongs to")
    name = models.CharField(max_length=200, help_text="e.g., School of Engineering")
    code = models.CharField(max_length=20, help_text="e.g., ENG")
    description = models.TextField(blank=True)
    
    # Leadership
    dean = models.ForeignKey('Faculty', null=True, blank=True, on_delete=models.SET_NULL, 
                            related_name='schools_as_dean')
    
    # Contact
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Location
    building = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    established_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_school'
        ordering = ['faculty', 'name']
        unique_together = ['university', 'code']
        verbose_name = 'School/College'
        verbose_name_plural = 'Schools/Colleges'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class Department(models.Model):
    """Academic Department within a School"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='departments')
    name = models.CharField(max_length=200, help_text="e.g., Computer Science")
    code = models.CharField(max_length=20, help_text="e.g., CS")
    description = models.TextField(blank=True)
    
    # Leadership
    chair = models.ForeignKey('Faculty', null=True, blank=True, on_delete=models.SET_NULL,
                             related_name='departments_as_chair')
    
    # Contact
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Location
    building = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    established_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_department'
        ordering = ['school', 'name']
        unique_together = ['school', 'code']
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
    
    def __str__(self):
        return f"{self.school.code}-{self.code}: {self.name}"


class FacultyRank(models.Model):
    """Faculty academic ranks"""
    RANK_TYPES = [
        ('instructor', 'Instructor'),
        ('lecturer', 'Lecturer'),
        ('assistant_professor', 'Assistant Professor'),
        ('associate_professor', 'Associate Professor'),
        ('professor', 'Professor'),
        ('distinguished_professor', 'Distinguished Professor'),
        ('emeritus', 'Professor Emeritus'),
        ('adjunct', 'Adjunct Faculty'),
        ('visiting', 'Visiting Faculty'),
        ('research', 'Research Faculty'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='faculty_ranks')
    name = models.CharField(max_length=100)
    rank_type = models.CharField(max_length=30, choices=RANK_TYPES)
    level = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)],
                               help_text="Hierarchy level (1=highest)")
    description = models.TextField(blank=True)
    
    # Requirements
    requires_phd = models.BooleanField(default=False)
    requires_tenure = models.BooleanField(default=False)
    is_tenure_track = models.BooleanField(default=False)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'academics_faculty_rank'
        ordering = ['level', 'name']
        unique_together = ['university', 'name']
        verbose_name = 'Faculty Rank'
        verbose_name_plural = 'Faculty Ranks'
    
    def __str__(self):
        return self.name


class Faculty(models.Model):
    """Faculty/Teaching Staff"""
    EMPLOYMENT_TYPES = [
        ('full_time', 'Full-Time'),
        ('part_time', 'Part-Time'),
        ('adjunct', 'Adjunct'),
        ('visiting', 'Visiting'),
        ('emeritus', 'Emeritus'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('on_leave', 'On Leave'),
        ('sabbatical', 'Sabbatical'),
        ('retired', 'Retired'),
        ('inactive', 'Inactive'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='faculty_profile')

    # Identification
    faculty_id = models.CharField(max_length=20, unique=True)

    # Personal Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    preferred_name = models.CharField(max_length=100, blank=True)

    # Contact
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    office_phone = models.CharField(max_length=20, blank=True)

    # Academic Credentials
    highest_degree = models.CharField(max_length=50, blank=True, help_text="e.g., Ph.D., Ed.D.")
    degree_field = models.CharField(max_length=200, blank=True)
    degree_institution = models.CharField(max_length=200, blank=True)
    degree_year = models.IntegerField(null=True, blank=True)

    # Employment
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES, default='full_time')
    hire_date = models.DateField()
    tenure_date = models.DateField(null=True, blank=True)
    is_tenured = models.BooleanField(default=False)

    # Current Rank
    current_rank = models.ForeignKey(FacultyRank, on_delete=models.PROTECT,
                                    related_name='faculty_members')

    # Office Location
    building = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)

    # Research & Teaching
    research_interests = models.TextField(blank=True)
    teaching_interests = models.TextField(blank=True)
    biography = models.TextField(blank=True)
    cv_file = models.FileField(upload_to='faculty/cv/', null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_faculty'
        ordering = ['last_name', 'first_name']
        verbose_name = 'Faculty Member'
        verbose_name_plural = 'Faculty Members'

    def __str__(self):
        return f"{self.get_full_name()} ({self.faculty_id})"

    def get_full_name(self):
        """Return full name"""
        if self.preferred_name:
            return f"{self.preferred_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return self.get_full_name()


class FacultyAppointment(models.Model):
    """Faculty appointments to departments"""
    APPOINTMENT_TYPES = [
        ('primary', 'Primary Appointment'),
        ('joint', 'Joint Appointment'),
        ('courtesy', 'Courtesy Appointment'),
        ('affiliate', 'Affiliate'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='appointments')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='faculty_appointments')

    appointment_type = models.CharField(max_length=20, choices=APPOINTMENT_TYPES)
    percentage = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage of time allocated to this department"
    )

    # Dates
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_faculty_appointment'
        ordering = ['faculty', '-percentage']
        unique_together = ['faculty', 'department', 'appointment_type']
        verbose_name = 'Faculty Appointment'
        verbose_name_plural = 'Faculty Appointments'

    def __str__(self):
        return f"{self.faculty.get_full_name()} - {self.department.code} ({self.appointment_type})"


class DepartmentLeadership(models.Model):
    """Department leadership positions"""
    POSITION_TYPES = [
        ('chair', 'Department Chair'),
        ('vice_chair', 'Vice Chair'),
        ('director', 'Director'),
        ('associate_chair', 'Associate Chair'),
        ('graduate_director', 'Graduate Program Director'),
        ('undergraduate_director', 'Undergraduate Program Director'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='leadership_positions')
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='leadership_positions')

    position = models.CharField(max_length=30, choices=POSITION_TYPES)

    # Term
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_department_leadership'
        ordering = ['department', 'position']
        verbose_name = 'Department Leadership'
        verbose_name_plural = 'Department Leadership'

    def __str__(self):
        return f"{self.faculty.get_full_name()} - {self.get_position_display()} of {self.department.code}"


class ResearchGroup(models.Model):
    """Research groups/labs within departments"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='research_groups')

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, blank=True)
    description = models.TextField(blank=True)

    # Leadership
    director = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True,
                                related_name='directed_research_groups')

    # Members
    members = models.ManyToManyField(Faculty, related_name='research_groups', blank=True)

    # Details
    research_areas = models.TextField(blank=True)
    website = models.URLField(blank=True)

    # Location
    building = models.CharField(max_length=100, blank=True)
    room_number = models.CharField(max_length=20, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    established_date = models.DateField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_research_group'
        ordering = ['department', 'name']
        verbose_name = 'Research Group'
        verbose_name_plural = 'Research Groups'

    def __str__(self):
        return f"{self.name} ({self.department.code})"


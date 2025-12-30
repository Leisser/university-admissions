"""
Degree Requirements Models - Phase 2
Handles degree requirements, categories, and validation rules
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


# =============================================================================
# 2.2 DEGREE REQUIREMENTS (6 Models)
# =============================================================================

class RequirementCategory(models.Model):
    """
    Categories for organizing degree requirements
    e.g., Core Requirements, Major Requirements, General Education, Electives
    """
    CATEGORY_TYPES = [
        ('core', 'Core Requirements'),
        ('major', 'Major Requirements'),
        ('minor', 'Minor Requirements'),
        ('general_ed', 'General Education'),
        ('elective', 'Electives'),
        ('concentration', 'Concentration Requirements'),
        ('capstone', 'Capstone/Thesis'),
        ('other', 'Other Requirements'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic Information
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    category_type = models.CharField(max_length=20, choices=CATEGORY_TYPES)
    description = models.TextField(blank=True)
    
    # Hierarchy
    parent_category = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subcategories')
    
    # Display
    display_order = models.IntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = "Requirement Category"
        verbose_name_plural = "Requirement Categories"
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class DegreeRequirement(models.Model):
    """
    Master requirement definition for a program version
    """
    REQUIREMENT_TYPES = [
        ('course', 'Course Requirement'),
        ('credit', 'Credit Requirement'),
        ('gpa', 'GPA Requirement'),
        ('special', 'Special Requirement'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_version = models.ForeignKey('ProgramVersion', on_delete=models.CASCADE, related_name='requirements')
    category = models.ForeignKey(RequirementCategory, on_delete=models.PROTECT, related_name='degree_requirements')
    
    # Requirement Information
    name = models.CharField(max_length=200)
    requirement_type = models.CharField(max_length=20, choices=REQUIREMENT_TYPES)
    description = models.TextField(blank=True)
    
    # Rules
    is_required = models.BooleanField(default=True)
    can_waive = models.BooleanField(default=False)
    waiver_conditions = models.TextField(blank=True)
    
    # Display
    display_order = models.IntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['program_version', 'category', 'display_order']
        verbose_name = "Degree Requirement"
        verbose_name_plural = "Degree Requirements"
    
    def __str__(self):
        return f"{self.program_version.program.name} - {self.name}"


class CourseRequirement(models.Model):
    """
    Specific course requirements within a degree requirement
    """
    SELECTION_TYPES = [
        ('all', 'All Courses Required'),
        ('choose_n', 'Choose N Courses'),
        ('choose_credits', 'Choose N Credits'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    degree_requirement = models.ForeignKey(DegreeRequirement, on_delete=models.CASCADE, related_name='course_requirements')
    
    # Selection Rules
    selection_type = models.CharField(max_length=20, choices=SELECTION_TYPES, default='all')
    courses_required = models.IntegerField(null=True, blank=True, help_text="Number of courses to choose (for choose_n)")
    credits_required = models.IntegerField(null=True, blank=True, help_text="Number of credits to choose (for choose_credits)")
    
    # Course Pool
    courses = models.ManyToManyField('Course', related_name='course_requirements', blank=True)
    
    # Alternative: Course Criteria
    course_level_min = models.CharField(max_length=10, blank=True, help_text="e.g., 300 for 300-level courses")
    course_level_max = models.CharField(max_length=10, blank=True)
    department = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='course_requirements')
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['degree_requirement']
        verbose_name = "Course Requirement"
        verbose_name_plural = "Course Requirements"
    
    def __str__(self):
        return f"{self.degree_requirement.name} - Course Requirement"


class CreditRequirement(models.Model):
    """
    Credit-based requirements (total credits, credits in category, etc.)
    """
    CREDIT_TYPES = [
        ('total', 'Total Credits'),
        ('category', 'Category Credits'),
        ('level', 'Level Credits'),
        ('residency', 'Residency Credits'),
        ('upper_division', 'Upper Division Credits'),
        ('lower_division', 'Lower Division Credits'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    degree_requirement = models.ForeignKey(DegreeRequirement, on_delete=models.CASCADE, related_name='credit_requirements')

    # Credit Information
    credit_type = models.CharField(max_length=20, choices=CREDIT_TYPES)
    minimum_credits = models.IntegerField(validators=[MinValueValidator(0)])
    maximum_credits = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])

    # Filters (for category/level types)
    category = models.ForeignKey(RequirementCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='credit_requirements')
    course_level_min = models.CharField(max_length=10, blank=True)
    course_level_max = models.CharField(max_length=10, blank=True)
    department = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='credit_requirements')

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['degree_requirement']
        verbose_name = "Credit Requirement"
        verbose_name_plural = "Credit Requirements"

    def __str__(self):
        return f"{self.degree_requirement.name} - {self.minimum_credits} credits ({self.credit_type})"


class GPARequirement(models.Model):
    """
    GPA requirements for graduation or continuation
    """
    GPA_TYPES = [
        ('overall', 'Overall GPA'),
        ('major', 'Major GPA'),
        ('minor', 'Minor GPA'),
        ('concentration', 'Concentration GPA'),
        ('upper_division', 'Upper Division GPA'),
        ('last_terms', 'Last N Terms GPA'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    degree_requirement = models.ForeignKey(DegreeRequirement, on_delete=models.CASCADE, related_name='gpa_requirements')

    # GPA Information
    gpa_type = models.CharField(max_length=20, choices=GPA_TYPES)
    minimum_gpa = models.DecimalField(max_digits=4, decimal_places=3, validators=[MinValueValidator(0), MaxValueValidator(4)])

    # Filters
    category = models.ForeignKey(RequirementCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='gpa_requirements')
    department = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='gpa_requirements')
    last_n_terms = models.IntegerField(null=True, blank=True, help_text="For 'last_terms' type")

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['degree_requirement']
        verbose_name = "GPA Requirement"
        verbose_name_plural = "GPA Requirements"

    def __str__(self):
        return f"{self.degree_requirement.name} - {self.minimum_gpa} GPA ({self.gpa_type})"


class SpecialRequirement(models.Model):
    """
    Non-course/credit/GPA requirements (exams, portfolios, internships, etc.)
    """
    REQUIREMENT_TYPES = [
        ('exam', 'Examination'),
        ('portfolio', 'Portfolio'),
        ('internship', 'Internship'),
        ('thesis', 'Thesis/Dissertation'),
        ('defense', 'Thesis Defense'),
        ('language', 'Language Proficiency'),
        ('certification', 'Certification'),
        ('project', 'Capstone Project'),
        ('service', 'Community Service'),
        ('other', 'Other'),
    ]

    STATUS_TYPES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('waived', 'Waived'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    degree_requirement = models.ForeignKey(DegreeRequirement, on_delete=models.CASCADE, related_name='special_requirements')

    # Requirement Information
    requirement_type = models.CharField(max_length=20, choices=REQUIREMENT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()

    # Completion Criteria
    completion_criteria = models.TextField(help_text="What constitutes completion?")
    minimum_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    minimum_hours = models.IntegerField(null=True, blank=True, help_text="For internships, service, etc.")

    # Deadlines
    deadline_term = models.IntegerField(null=True, blank=True, help_text="Must be completed by term N")
    deadline_description = models.CharField(max_length=200, blank=True)

    # Documentation
    documentation_required = models.TextField(blank=True, help_text="What documentation is needed?")

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['degree_requirement']
        verbose_name = "Special Requirement"
        verbose_name_plural = "Special Requirements"

    def __str__(self):
        return f"{self.degree_requirement.name} - {self.title}"


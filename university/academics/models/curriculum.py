"""
Curriculum Management Models - Phase 2
Handles program structure, versioning, concentrations, and academic plans
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid


# =============================================================================
# 2.1 PROGRAM STRUCTURE (6 Models)
# =============================================================================

class ProgramVersion(models.Model):
    """
    Versioning system for programs - allows curriculum changes over time
    while maintaining historical records for existing students
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program = models.ForeignKey('admissions.Program', on_delete=models.CASCADE, related_name='versions')
    
    # Version Information
    version_number = models.CharField(max_length=20, help_text="e.g., 2024.1, 2.0, etc.")
    version_name = models.CharField(max_length=200, blank=True, help_text="Optional descriptive name")
    
    # Validity Period
    effective_date = models.DateField(help_text="When this version becomes effective")
    end_date = models.DateField(null=True, blank=True, help_text="When this version expires")
    
    # Academic Requirements
    total_credits_required = models.IntegerField(validators=[MinValueValidator(1)])
    minimum_gpa = models.DecimalField(max_digits=4, decimal_places=3, validators=[MinValueValidator(0), MaxValueValidator(4)])
    maximum_years_to_complete = models.IntegerField(default=6, validators=[MinValueValidator(1)])
    
    # Catalog Information
    catalog_description = models.TextField(blank=True)
    learning_outcomes = models.TextField(blank=True, help_text="Program-level learning outcomes")
    accreditation_info = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_current = models.BooleanField(default=False, help_text="Is this the current version?")
    
    # Approval
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_program_versions')
    approved_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='created_program_versions')
    
    class Meta:
        ordering = ['-effective_date', '-version_number']
        unique_together = ['program', 'version_number']
        verbose_name = "Program Version"
        verbose_name_plural = "Program Versions"
    
    def __str__(self):
        return f"{self.program.name} v{self.version_number}"


class Concentration(models.Model):
    """
    Specializations/Tracks/Concentrations within a program
    e.g., Computer Science with AI concentration
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic Information
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    
    # Requirements
    minimum_credits = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    maximum_credits = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Concentration"
        verbose_name_plural = "Concentrations"
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class ProgramConcentration(models.Model):
    """
    Links concentrations to specific program versions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_version = models.ForeignKey(ProgramVersion, on_delete=models.CASCADE, related_name='concentrations')
    concentration = models.ForeignKey(Concentration, on_delete=models.CASCADE, related_name='program_versions')
    
    # Requirements
    is_required = models.BooleanField(default=False, help_text="Must students choose this concentration?")
    is_default = models.BooleanField(default=False, help_text="Is this the default concentration?")
    
    # Capacity
    max_students = models.IntegerField(null=True, blank=True, help_text="Maximum students allowed")
    current_enrollment = models.IntegerField(default=0)
    
    # Prerequisites
    prerequisite_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    prerequisite_credits = models.IntegerField(null=True, blank=True, help_text="Credits required before declaring")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['program_version', 'concentration']
        ordering = ['concentration__name']
        verbose_name = "Program Concentration"
        verbose_name_plural = "Program Concentrations"
    
    def __str__(self):
        return f"{self.program_version.program.name} - {self.concentration.name}"


class AcademicPlan(models.Model):
    """
    Recommended course sequence/roadmap for completing a program
    e.g., 4-year plan, accelerated 3-year plan, part-time plan
    """
    PLAN_TYPES = [
        ('standard', 'Standard Plan'),
        ('accelerated', 'Accelerated Plan'),
        ('extended', 'Extended Plan'),
        ('part_time', 'Part-Time Plan'),
        ('transfer', 'Transfer Student Plan'),
        ('custom', 'Custom Plan'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_version = models.ForeignKey(ProgramVersion, on_delete=models.CASCADE, related_name='academic_plans')
    concentration = models.ForeignKey(Concentration, on_delete=models.SET_NULL, null=True, blank=True, related_name='academic_plans')

    # Plan Information
    name = models.CharField(max_length=200)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPES, default='standard')
    description = models.TextField(blank=True)

    # Duration
    total_terms = models.IntegerField(validators=[MinValueValidator(1)])
    years_to_complete = models.DecimalField(max_digits=3, decimal_places=1, validators=[MinValueValidator(0.5)])

    # Requirements
    total_credits = models.IntegerField(validators=[MinValueValidator(1)])

    # Recommendations
    recommended_for = models.TextField(blank=True, help_text="Who is this plan recommended for?")

    # Status
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='created_academic_plans')

    class Meta:
        ordering = ['program_version', 'plan_type', 'name']
        verbose_name = "Academic Plan"
        verbose_name_plural = "Academic Plans"

    def __str__(self):
        return f"{self.program_version.program.name} - {self.name}"


class PlanCourse(models.Model):
    """
    Courses within an academic plan with term/year placement
    """
    COURSE_TYPES = [
        ('required', 'Required'),
        ('elective', 'Elective'),
        ('concentration', 'Concentration Required'),
        ('general_ed', 'General Education'),
        ('capstone', 'Capstone'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academic_plan = models.ForeignKey(AcademicPlan, on_delete=models.CASCADE, related_name='plan_courses')
    course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='plan_placements')

    # Placement in Plan
    term_number = models.IntegerField(validators=[MinValueValidator(1)], help_text="Which term in the plan")
    year_number = models.IntegerField(validators=[MinValueValidator(1)], help_text="Which year in the plan")

    # Course Type
    course_type = models.CharField(max_length=20, choices=COURSE_TYPES, default='required')

    # Requirements
    is_required = models.BooleanField(default=True)
    can_substitute = models.BooleanField(default=False, help_text="Can be substituted with equivalent course")

    # Notes
    notes = models.TextField(blank=True, help_text="Special notes about this course in the plan")

    # Ordering
    sequence_order = models.IntegerField(default=0, help_text="Order within the term")

    class Meta:
        ordering = ['academic_plan', 'year_number', 'term_number', 'sequence_order']
        unique_together = ['academic_plan', 'course', 'term_number']
        verbose_name = "Plan Course"
        verbose_name_plural = "Plan Courses"

    def __str__(self):
        return f"{self.academic_plan.name} - Year {self.year_number}, Term {self.term_number}: {self.course.code}"


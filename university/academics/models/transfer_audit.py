"""
Transfer Credit & Degree Audit Models - Phase 2
Handles transfer credits, course articulation, and degree audit functionality
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid


# =============================================================================
# 2.3 TRANSFER & EVALUATION (6 Models)
# =============================================================================

class TransferInstitution(models.Model):
    """
    External institutions from which transfer credits can be accepted
    """
    INSTITUTION_TYPES = [
        ('university', 'University'),
        ('college', 'College'),
        ('community_college', 'Community College'),
        ('technical', 'Technical School'),
        ('international', 'International Institution'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic Information
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    institution_type = models.CharField(max_length=30, choices=INSTITUTION_TYPES)
    
    # Location
    country = models.CharField(max_length=100)
    state_province = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Contact
    website = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    
    # Accreditation
    is_accredited = models.BooleanField(default=True)
    accreditation_body = models.CharField(max_length=200, blank=True)
    
    # Transfer Agreement
    has_articulation_agreement = models.BooleanField(default=False)
    agreement_start_date = models.DateField(null=True, blank=True)
    agreement_end_date = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Transfer Institution"
        verbose_name_plural = "Transfer Institutions"
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class CourseArticulation(models.Model):
    """
    Pre-approved course equivalencies between institutions
    Maps external courses to internal courses
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transfer_institution = models.ForeignKey(TransferInstitution, on_delete=models.CASCADE, related_name='articulations')
    
    # External Course
    external_course_code = models.CharField(max_length=50)
    external_course_name = models.CharField(max_length=200)
    external_credits = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Internal Course (what it maps to)
    internal_course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='articulations')
    
    # Equivalency Details
    is_exact_equivalent = models.BooleanField(default=True, help_text="Exact match vs partial credit")
    credit_percentage = models.IntegerField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)],
                                           help_text="Percentage of credit awarded")
    
    # Validity
    effective_date = models.DateField()
    expiration_date = models.DateField(null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='approved_articulations')
    approved_date = models.DateField(null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['transfer_institution', 'external_course_code']
        unique_together = ['transfer_institution', 'external_course_code', 'internal_course']
        verbose_name = "Course Articulation"
        verbose_name_plural = "Course Articulations"
    
    def __str__(self):
        return f"{self.transfer_institution.code} {self.external_course_code} → {self.internal_course.code}"


class TransferCredit(models.Model):
    """
    Individual transfer credit records for students
    """
    EVALUATION_STATUS = [
        ('pending', 'Pending Evaluation'),
        ('in_review', 'In Review'),
        ('approved', 'Approved'),
        ('partial', 'Partially Approved'),
        ('denied', 'Denied'),
        ('on_hold', 'On Hold'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('admissions.Student', on_delete=models.CASCADE, related_name='transfer_credits')
    transfer_institution = models.ForeignKey(TransferInstitution, on_delete=models.PROTECT, related_name='transfer_credits')

    # External Course Information
    external_course_code = models.CharField(max_length=50)
    external_course_name = models.CharField(max_length=200)
    external_credits = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    grade_received = models.CharField(max_length=5)
    term_taken = models.CharField(max_length=50, blank=True)
    year_taken = models.IntegerField(null=True, blank=True)

    # Articulation (if exists)
    articulation = models.ForeignKey(CourseArticulation, on_delete=models.SET_NULL, null=True, blank=True, related_name='transfer_credits')

    # Internal Equivalency
    equivalent_course = models.ForeignKey('Course', on_delete=models.SET_NULL, null=True, blank=True, related_name='transfer_equivalents')
    credits_awarded = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])

    # Evaluation
    evaluation_status = models.CharField(max_length=20, choices=EVALUATION_STATUS, default='pending')
    evaluated_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='evaluated_transfers')
    evaluated_date = models.DateField(null=True, blank=True)
    evaluation_notes = models.TextField(blank=True)

    # Documentation
    transcript_file = models.FileField(upload_to='transfer_transcripts/', null=True, blank=True)
    syllabus_file = models.FileField(upload_to='transfer_syllabi/', null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Transfer Credit"
        verbose_name_plural = "Transfer Credits"

    def __str__(self):
        return f"{self.student} - {self.external_course_code} ({self.evaluation_status})"


class DegreeAudit(models.Model):
    """
    Degree audit/progress tracking for students
    Shows what requirements have been met and what's remaining
    """
    AUDIT_STATUS = [
        ('in_progress', 'In Progress'),
        ('on_track', 'On Track'),
        ('at_risk', 'At Risk'),
        ('completed', 'Completed'),
        ('not_met', 'Requirements Not Met'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('admissions.Student', on_delete=models.CASCADE, related_name='degree_audits')
    program_version = models.ForeignKey('ProgramVersion', on_delete=models.PROTECT, related_name='degree_audits')
    concentration = models.ForeignKey('Concentration', on_delete=models.SET_NULL, null=True, blank=True, related_name='degree_audits')

    # Audit Information
    audit_date = models.DateField(auto_now_add=True)
    audit_status = models.CharField(max_length=20, choices=AUDIT_STATUS, default='in_progress')

    # Progress Summary
    total_credits_earned = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total_credits_required = models.IntegerField()
    credits_remaining = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    current_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    required_gpa = models.DecimalField(max_digits=4, decimal_places=3)

    # Completion Estimate
    estimated_completion_term = models.CharField(max_length=50, blank=True)
    estimated_completion_year = models.IntegerField(null=True, blank=True)

    # Generated Report
    audit_report = models.TextField(blank=True, help_text="Generated audit report")
    report_pdf = models.FileField(upload_to='degree_audits/', null=True, blank=True)

    # Auditor
    audited_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='conducted_audits')

    # Notes
    notes = models.TextField(blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-audit_date']
        verbose_name = "Degree Audit"
        verbose_name_plural = "Degree Audits"

    def __str__(self):
        return f"{self.student} - {self.program_version.program.name} Audit ({self.audit_date})"


class AuditRequirementStatus(models.Model):
    """
    Status of individual requirements within a degree audit
    """
    REQUIREMENT_STATUS = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('waived', 'Waived'),
        ('substituted', 'Substituted'),
        ('not_applicable', 'Not Applicable'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    degree_audit = models.ForeignKey(DegreeAudit, on_delete=models.CASCADE, related_name='requirement_statuses')
    degree_requirement = models.ForeignKey('DegreeRequirement', on_delete=models.PROTECT, related_name='audit_statuses')

    # Status
    status = models.CharField(max_length=20, choices=REQUIREMENT_STATUS, default='not_started')

    # Progress Details
    credits_completed = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    credits_required = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    credits_remaining = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    courses_completed = models.IntegerField(default=0)
    courses_required = models.IntegerField(default=0)
    courses_remaining = models.IntegerField(default=0)

    # GPA (if applicable)
    current_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    required_gpa = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)

    # Courses Applied
    courses_applied = models.ManyToManyField('Course', blank=True, related_name='applied_to_requirements')

    # Waiver/Substitution
    waiver_approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_requirement_waivers')
    waiver_date = models.DateField(null=True, blank=True)
    waiver_reason = models.TextField(blank=True)

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['degree_audit', 'degree_requirement']
        unique_together = ['degree_audit', 'degree_requirement']
        verbose_name = "Audit Requirement Status"
        verbose_name_plural = "Audit Requirement Statuses"

    def __str__(self):
        return f"{self.degree_audit.student} - {self.degree_requirement.name} ({self.status})"


class WhatIfAnalysis(models.Model):
    """
    What-if degree audit analysis
    Allows students to see how changing programs/concentrations would affect their progress
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('admissions.Student', on_delete=models.CASCADE, related_name='whatif_analyses')

    # Scenario Information
    scenario_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # What-If Program
    whatif_program_version = models.ForeignKey('ProgramVersion', on_delete=models.CASCADE, related_name='whatif_analyses')
    whatif_concentration = models.ForeignKey('Concentration', on_delete=models.SET_NULL, null=True, blank=True, related_name='whatif_analyses')

    # Analysis Results
    credits_that_apply = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    credits_still_needed = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    estimated_terms_to_complete = models.IntegerField(null=True, blank=True)

    # Generated Report
    analysis_report = models.TextField(blank=True)
    report_pdf = models.FileField(upload_to='whatif_analyses/', null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='created_whatif_analyses')

    class Meta:
        ordering = ['-created_at']
        verbose_name = "What-If Analysis"
        verbose_name_plural = "What-If Analyses"

    def __str__(self):
        return f"{self.student} - {self.scenario_name}"


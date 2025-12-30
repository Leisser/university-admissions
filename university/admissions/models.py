"""
Admission system models for the University Management System.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from core.models import User, University, Account, generate_uni_id
import uuid


class UniversitySeasonName(models.Model):
    """
    Global season names shared across all universities.
    Example: "2025/2026", "Semester 1", "Semester 2", "Trimester 1"
    """
    SEASON_TYPES = [
        ('year', 'Year'),
        ('semester', 'Semester'),
        ('trimester', 'Trimester'),
        ('quarter', 'Quarter'),
        ('term', 'Term'),
        ('session', 'Session'),
        ('cohort', 'Cohort'),
        ('batch', 'Batch'),
        ('class', 'Class'),
        ('phase', 'Phase'),
        ('level', 'Level'),
        ('stage', 'Stage'),
        ('cycle', 'Cycle'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, help_text="e.g., '2025/2026', 'Semester 1', 'Fall 2024'")
    season_type = models.CharField(max_length=20, choices=SEASON_TYPES, default='academic_year')
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-name']
        verbose_name = "University Season Name"
        verbose_name_plural = "University Season Names"

    def __str__(self):
        return self.name


class Intake(models.Model):
    """
    A specific university's intake (season timeline).
    Example: Makerere University, "2025/2026 Academic Year", 
             Start: Aug 2025, End: May 2026
    """
    INTAKE_STATUS = [
        ('planning', 'Planning'),
        ('open', 'Open for Applications'),
        ('closed', 'Applications Closed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated intake identifier (6 characters)")
    name = models.CharField(max_length=200, default='', help_text="Custom name for this intake (e.g., 'Fall 2025 Intake', 'January 2026 Admission')")
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name="intakes")
    season_name = models.ForeignKey(UniversitySeasonName, on_delete=models.CASCADE, related_name="intakes")
    
    # Timeline
    start_date = models.DateField(help_text="When the intake period begins")
    end_date = models.DateField(help_text="When the intake period ends")
    application_start_date = models.DateTimeField(help_text="When applications open")
    application_end_date = models.DateTimeField(help_text="When applications close")
    registration_start_date = models.DateField(null=True, blank=True, help_text="When registration begins")
    registration_end_date = models.DateField(null=True, blank=True, help_text="When registration ends")
    classes_start_date = models.DateField(null=True, blank=True, help_text="When classes begin")
    classes_end_date = models.DateField(null=True, blank=True, help_text="When classes end")
    
    # Capacity and Status
    max_capacity = models.IntegerField(null=True, blank=True, help_text="Maximum number of students")
    current_enrollment = models.IntegerField(default=0, help_text="Current number of enrolled students")
    status = models.CharField(max_length=20, choices=INTAKE_STATUS, default='planning')
    is_active = models.BooleanField(default=False, help_text="Currently active intake")
    
    # Additional Information
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True, help_text="Internal notes for administrators")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_intakes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("university", "season_name", "start_date")
        ordering = ['-start_date']
        verbose_name = "Intake"
        verbose_name_plural = "Intakes"

    def __str__(self):
        return f"{self.name} ({self.university.name})"

    def is_application_open(self):
        """Check if applications are currently open."""
        now = timezone.now()
        return self.application_start_date <= now <= self.application_end_date

    def is_registration_open(self):
        """Check if registration is currently open."""
        if not self.registration_start_date or not self.registration_end_date:
            return False
        now = timezone.now().date()
        return self.registration_start_date <= now <= self.registration_end_date

    def is_classes_active(self):
        """Check if classes are currently active."""
        if not self.classes_start_date or not self.classes_end_date:
            return False
        now = timezone.now().date()
        return self.classes_start_date <= now <= self.classes_end_date

    def get_enrollment_percentage(self):
        """Get enrollment as percentage of capacity."""
        if not self.max_capacity or self.max_capacity == 0:
            return 0
        return (self.current_enrollment / self.max_capacity) * 100

    def get_days_remaining(self):
        """Get days remaining until application deadline."""
        if not self.is_application_open():
            return 0
        now = timezone.now()
        remaining = self.application_end_date - now
        return max(0, remaining.days)

    def get_application_statistics(self):
        """Get application statistics for this intake."""
        from django.db.models import Count
        stats = self.applications.aggregate(
            total_applications=Count('id'),
            submitted=Count('id', filter=models.Q(status='submitted')),
            under_review=Count('id', filter=models.Q(status='under_review')),
            shortlisted=Count('id', filter=models.Q(status='shortlisted')),
            accepted=Count('id', filter=models.Q(status='accepted')),
            rejected=Count('id', filter=models.Q(status='rejected')),
            waitlisted=Count('id', filter=models.Q(status='waitlisted')),
            withdrawn=Count('id', filter=models.Q(status='withdrawn')),
        )
        return stats

    def get_capacity_utilization(self):
        """Get capacity utilization across all programs."""
        total_capacity = 0
        total_enrollment = 0
        
        for program_intake in self.program_intakes.all():
            if program_intake.max_capacity:
                total_capacity += program_intake.max_capacity
            total_enrollment += program_intake.current_enrollment
        
        if total_capacity == 0:
            return 0
        
        return (total_enrollment / total_capacity) * 100

    def get_program_statistics(self):
        """Get statistics by program."""
        program_stats = []
        for program_intake in self.program_intakes.all():
            stats = {
                'program': program_intake.program.name,
                'max_capacity': program_intake.max_capacity,
                'current_enrollment': program_intake.current_enrollment,
                'utilization_percentage': program_intake.get_enrollment_percentage(),
                'applications': program_intake.program.applications.filter(intake=self).count(),
            }
            program_stats.append(stats)
        
        return program_stats

    def get_deadline_summary(self):
        """Get summary of all deadlines for this intake."""
        deadlines = []
        for deadline in self.deadlines.filter(is_active=True):
            deadlines.append({
                'type': deadline.get_deadline_type_display(),
                'date': deadline.deadline_date,
                'days_remaining': deadline.get_days_remaining(),
                'is_passed': deadline.is_passed(),
            })
        
        return sorted(deadlines, key=lambda x: x['date'])

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.university.name} {self.season_name.name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(Intake, criteria_data)
        super().save(*args, **kwargs)


class Student(models.Model):
    """
    Student profile created when admission is confirmed and confirmation fee is paid.
    This is the main student entity used throughout the university system.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('graduated', 'Graduated'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated student identifier (6 characters)")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student_profiles')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='students')
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='student_profile', null=True, blank=True)
    
    # Student Information
    student_id = models.CharField(max_length=6, unique=True, blank=True,
                                 help_text="Auto-generated student ID (6 characters)")
    admission_number = models.CharField(max_length=20, unique=True, blank=True,
                                      help_text="Admission number for this student")
    
    # Academic Information
    program = models.ForeignKey('Program', on_delete=models.CASCADE, related_name='students')
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='students')
    admission_grade = models.CharField(max_length=10, blank=True, null=True, help_text="Admission grade/score")
    current_year = models.IntegerField(default=1, help_text="Current academic year")
    current_semester = models.IntegerField(default=1, help_text="Current semester")
    
    # Financial Information
    confirmation_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=50000.00,
                                                help_text="Confirmation fee amount in UGX")
    confirmation_fee_paid = models.BooleanField(default=False)
    confirmation_fee_payment_date = models.DateTimeField(null=True, blank=True)
    confirmation_fee_receipt_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Scholarship Information
    scholarship_awarded = models.BooleanField(default=False)
    scholarship_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    scholarship_type = models.CharField(max_length=100, blank=True, null=True)
    
    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    admission_date = models.DateTimeField(null=True, blank=True, help_text="When admission was granted")
    enrollment_date = models.DateTimeField(null=True, blank=True, help_text="When student enrolled")
    graduation_date = models.DateTimeField(null=True, blank=True, help_text="When student graduated")
    
    # Contact Information
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    emergency_contact_name = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_students')
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Student"
        verbose_name_plural = "Students"
        unique_together = ['university', 'student_id']
    
    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"
    
    def save(self, *args, **kwargs):
        if not self.uni_id:
            criteria_data = {
                'name': f"{self.user.get_full_name()}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(Student, criteria_data)
        
        if not self.student_id:
            self.student_id = self.generate_student_id()
        
        if not self.admission_number:
            self.admission_number = self.generate_admission_number()
        
        super().save(*args, **kwargs)
    
    def generate_student_id(self):
        """Generate a unique 6-character student ID."""
        import random
        import string
        
        while True:
            # Generate 6-character alphanumeric ID
            student_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not Student.objects.filter(student_id=student_id).exists():
                return student_id
    
    def generate_admission_number(self):
        """Generate a unique admission number."""
        year = timezone.now().year
        university_code = self.university.code[:3].upper()
        program_code = self.program.code[:3].upper() if hasattr(self.program, 'code') else 'GEN'
        
        # Find the next sequential number for this year/university/program
        last_admission = Student.objects.filter(
            admission_number__startswith=f"{year}{university_code}{program_code}"
        ).order_by('-admission_number').first()
        
        if last_admission:
            try:
                last_number = int(last_admission.admission_number[-4:])
                next_number = last_number + 1
            except (ValueError, IndexError):
                next_number = 1
        else:
            next_number = 1
        
        return f"{year}{university_code}{program_code}{next_number:04d}"


class IntakeReporting(models.Model):
    """
    Tracks students who have reported for a specific intake.
    """
    REPORTING_STATUS = [
        ('pending', 'Pending'),
        ('reported', 'Reported'),
        ('late', 'Late Report'),
        ('exempted', 'Exempted'),
        ('deferred', 'Deferred'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="intake_reports")
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name="reports")
    
    # Reporting Details
    reported_at = models.DateTimeField(auto_now_add=True)
    reporting_status = models.CharField(max_length=20, choices=REPORTING_STATUS, default='reported')
    reporting_venue = models.CharField(max_length=200, blank=True, null=True, help_text="Where the student reported")
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_reports')
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    documents_verified = models.BooleanField(default=False)
    fees_paid = models.BooleanField(default=False)
    accommodation_assigned = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "intake")
        ordering = ['-reported_at']
        verbose_name = "Intake Reporting"
        verbose_name_plural = "Intake Reports"

    def __str__(self):
        return f"{self.student.user.get_full_name()} reported for {self.intake}"

    def is_late_report(self):
        """Check if this is a late report."""
        if not self.intake.registration_end_date:
            return False
        return self.reported_at.date() > self.intake.registration_end_date

    def get_reporting_delay_days(self):
        """Get number of days late if reporting was delayed."""
        if not self.is_late_report():
            return 0
        return (self.reported_at.date() - self.intake.registration_end_date).days


class ProgramIntake(models.Model):
    """
    Links programs to specific intakes with capacity and requirements.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program = models.ForeignKey('Program', on_delete=models.CASCADE, related_name='program_intakes')
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='program_intakes')
    
    # Program-specific intake details
    max_capacity = models.IntegerField(null=True, blank=True, help_text="Max students for this program in this intake")
    current_enrollment = models.IntegerField(default=0, help_text="Current enrolled students")
    application_fee = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Program-specific application fee")
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Program-specific tuition fee")
    
    # Status
    is_active = models.BooleanField(default=True)
    is_accepting_applications = models.BooleanField(default=True)
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['program', 'intake']
        ordering = ['-created_at']
        verbose_name = "Program Intake"
        verbose_name_plural = "Program Intakes"

    def __str__(self):
        return f"{self.program.name} - {self.intake}"

    def get_enrollment_percentage(self):
        """Get enrollment as percentage of capacity."""
        if not self.max_capacity or self.max_capacity == 0:
            return 0
        return (self.current_enrollment / self.max_capacity) * 100

    def is_application_open(self):
        """Check if applications are open for this program intake."""
        return (self.is_active and 
                self.is_accepting_applications and 
                self.intake.is_application_open())
    
    def get_fee_structures(self, payment_timing=None, is_mandatory=None):
        """Get fee structures for this program intake."""
        fee_structures = self.fee_structures.filter(is_active=True)
        
        if payment_timing:
            fee_structures = fee_structures.filter(payment_timing=payment_timing)
        
        if is_mandatory is not None:
            fee_structures = fee_structures.filter(is_mandatory=is_mandatory)
        
        return fee_structures
    
    def get_total_fee_amount(self, payment_timing=None, is_mandatory=None):
        """Get total fee amount for this program intake."""
        fee_structures = self.get_fee_structures(payment_timing, is_mandatory)
        total = sum(fs.get_effective_amount() for fs in fee_structures)
        return total
    
    def add_fee_structure(self, fee_structure, payment_timing='after_acceptance', 
                         is_mandatory=True, amount_override=None, **kwargs):
        """Add a fee structure to this program intake."""
        return ProgramIntakeFeeStructure.objects.create(
            program_intake=self,
            fee_structure=fee_structure,
            payment_timing=payment_timing,
            is_mandatory=is_mandatory,
            amount_override=amount_override,
            **kwargs
        )
    
    def remove_fee_structure(self, fee_structure):
        """Remove a fee structure from this program intake."""
        try:
            assignment = self.fee_structures.get(fee_structure=fee_structure)
            assignment.delete()
            return True
        except ProgramIntakeFeeStructure.DoesNotExist:
            return False


# =============================================================================
# FEE STRUCTURE RELATIONSHIPS
# =============================================================================

class ProgramIntakeFeeStructure(models.Model):
    """
    Links FeeStructures to ProgramIntakes with additional metadata.
    """
    PAYMENT_TIMING = [
        ('before_application', 'Before Application'),
        ('after_acceptance', 'After Acceptance'),
        ('before_enrollment', 'Before Enrollment'),
        ('after_enrollment', 'After Enrollment'),
        ('per_semester', 'Per Semester'),
        ('per_year', 'Per Year'),
        ('on_demand', 'On Demand'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_intake = models.ForeignKey(ProgramIntake, on_delete=models.CASCADE, related_name='fee_structures')
    fee_structure = models.ForeignKey('finance.FeeStructure', on_delete=models.CASCADE, related_name='program_intake_assignments')
    
    # Payment Details
    payment_timing = models.CharField(max_length=20, choices=PAYMENT_TIMING, default='after_acceptance')
    is_mandatory = models.BooleanField(default=True, help_text="Is this fee mandatory for this program intake?")
    is_waivable = models.BooleanField(default=False, help_text="Can this fee be waived?")
    waiver_conditions = models.TextField(blank=True, null=True, help_text="Conditions under which fee can be waived")
    
    # Amount Overrides
    amount_override = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                        help_text="Override the default amount for this program intake")
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                            validators=[MinValueValidator(0), MaxValueValidator(100)],
                                            help_text="Discount percentage for this program intake")
    
    # Timing and Deadlines
    due_date_override = models.DateField(null=True, blank=True, help_text="Override due date for this program intake")
    grace_period_days = models.IntegerField(default=0, help_text="Grace period in days after due date")
    
    # Additional Information
    notes = models.TextField(blank=True, null=True, help_text="Additional notes for this fee assignment")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['program_intake', 'fee_structure']
        ordering = ['payment_timing', 'fee_structure__fee_type__name']
        verbose_name = "Program Intake Fee Structure"
        verbose_name_plural = "Program Intake Fee Structures"
    
    def __str__(self):
        return f"{self.program_intake} - {self.fee_structure.fee_name}"
    
    def get_effective_amount(self):
        """Get the effective amount after overrides and discounts."""
        amount = self.amount_override or self.fee_structure.amount
        
        if self.discount_percentage > 0:
            discount_amount = amount * (self.discount_percentage / 100)
            amount = amount - discount_amount
        
        return amount
    
    def get_effective_due_date(self):
        """Get the effective due date after overrides."""
        return self.due_date_override or self.fee_structure.due_date
    
    def is_due(self):
        """Check if this fee is due."""
        due_date = self.get_effective_due_date()
        if not due_date:
            return False
        
        from datetime import timedelta
        grace_date = due_date + timedelta(days=self.grace_period_days)
        return timezone.now().date() > grace_date


class MinimumReportingRequirementFeeStructure(models.Model):
    """
    Links FeeStructures to MinimumReportingRequirements.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporting_requirement = models.ForeignKey('MinimumReportingRequirement', on_delete=models.CASCADE, 
                                            related_name='fee_structures')
    fee_structure = models.ForeignKey('finance.FeeStructure', on_delete=models.CASCADE, 
                                    related_name='reporting_requirement_assignments')
    
    # Payment Details
    is_mandatory = models.BooleanField(default=True, help_text="Is this fee mandatory for this reporting requirement?")
    is_waivable = models.BooleanField(default=False, help_text="Can this fee be waived?")
    waiver_conditions = models.TextField(blank=True, null=True, help_text="Conditions under which fee can be waived")
    
    # Amount Overrides
    amount_override = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                        help_text="Override the default amount for this reporting requirement")
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                            validators=[MinValueValidator(0), MaxValueValidator(100)],
                                            help_text="Discount percentage for this reporting requirement")
    
    # Additional Information
    notes = models.TextField(blank=True, null=True, help_text="Additional notes for this fee assignment")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['reporting_requirement', 'fee_structure']
        ordering = ['fee_structure__fee_type__name']
        verbose_name = "Reporting Requirement Fee Structure"
        verbose_name_plural = "Reporting Requirement Fee Structures"
    
    def __str__(self):
        return f"{self.reporting_requirement} - {self.fee_structure.fee_name}"
    
    def get_effective_amount(self):
        """Get the effective amount after overrides and discounts."""
        amount = self.amount_override or self.fee_structure.amount
        
        if self.discount_percentage > 0:
            discount_amount = amount * (self.discount_percentage / 100)
            amount = amount - discount_amount
        
        return amount


class StudentReportingRequirementFeeStructure(models.Model):
    """
    Links FeeStructures to StudentReportingRequirements with payment tracking.
    """
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('partial', 'Partially Paid'),
        ('overdue', 'Overdue'),
        ('waived', 'Waived'),
        ('exempted', 'Exempted'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_reporting_requirement = models.ForeignKey('StudentReportingRequirement', on_delete=models.CASCADE,
                                                    related_name='fee_structures')
    fee_structure = models.ForeignKey('finance.FeeStructure', on_delete=models.CASCADE,
                                    related_name='student_reporting_requirement_assignments')
    
    # Payment Tracking
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    required_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Amount required for this student")
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Amount paid by student")
    balance_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Outstanding balance")
    
    # Payment Details
    payment_due_date = models.DateField(null=True, blank=True, help_text="Due date for this student")
    payment_date = models.DateTimeField(null=True, blank=True, help_text="Date when payment was completed")
    payment_reference = models.CharField(max_length=100, blank=True, null=True, help_text="Payment reference number")
    
    # Waiver and Exemption
    is_waived = models.BooleanField(default=False)
    waiver_reason = models.TextField(blank=True, null=True)
    waived_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='waived_fee_structures')
    waived_date = models.DateTimeField(null=True, blank=True)
    
    is_exempted = models.BooleanField(default=False)
    exemption_reason = models.TextField(blank=True, null=True)
    exempted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='exempted_fee_structures')
    exempted_date = models.DateTimeField(null=True, blank=True)
    
    # Additional Information
    notes = models.TextField(blank=True, null=True, help_text="Additional notes for this fee assignment")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['student_reporting_requirement', 'fee_structure']
        ordering = ['payment_due_date', 'fee_structure__fee_type__name']
        verbose_name = "Student Reporting Requirement Fee Structure"
        verbose_name_plural = "Student Reporting Requirement Fee Structures"
    
    def __str__(self):
        return f"{self.student_reporting_requirement} - {self.fee_structure.fee_name}"
    
    def save(self, *args, **kwargs):
        # Calculate balance
        self.balance_amount = self.required_amount - self.paid_amount
        
        # Update payment status
        if self.is_waived or self.is_exempted:
            self.payment_status = 'waived' if self.is_waived else 'exempted'
        elif self.paid_amount >= self.required_amount:
            self.payment_status = 'paid'
        elif self.paid_amount > 0:
            self.payment_status = 'partial'
        elif self.payment_due_date and timezone.now().date() > self.payment_due_date:
            self.payment_status = 'overdue'
        else:
            self.payment_status = 'pending'
        
        super().save(*args, **kwargs)
    
    def is_paid(self):
        """Check if this fee is fully paid."""
        return self.payment_status == 'paid'
    
    def is_overdue(self):
        """Check if this fee is overdue."""
        return self.payment_status == 'overdue'
    
    def can_report(self):
        """Check if student can report with this fee status."""
        return self.payment_status in ['paid', 'waived', 'exempted']
    
    def add_payment(self, amount, reference=None):
        """Add a payment to this fee structure."""
        self.paid_amount += amount
        if reference:
            self.payment_reference = reference
        if self.paid_amount >= self.required_amount:
            self.payment_date = timezone.now()
        self.save()
    
    def waive_fee(self, reason, waived_by_user):
        """Waive this fee."""
        self.is_waived = True
        self.waiver_reason = reason
        self.waived_by = waived_by_user
        self.waived_date = timezone.now()
        self.save()
    
    def exempt_fee(self, reason, exempted_by_user):
        """Exempt this fee."""
        self.is_exempted = True
        self.exemption_reason = reason
        self.exempted_by = exempted_by_user
        self.exempted_date = timezone.now()
        self.save()


class ProgramRequirement(models.Model):
    """
    General requirements for programs in specific intakes.
    """
    REQUIREMENT_TYPES = [
        ('academic', 'Academic Requirements'),
        ('document', 'Document Requirements'),
        ('age', 'Age Requirements'),
        ('language', 'Language Requirements'),
        ('medical', 'Medical Requirements'),
        ('financial', 'Financial Requirements'),
        ('other', 'Other Requirements'),
    ]
    
    PRIORITY_LEVELS = [
        ('mandatory', 'Mandatory'),
        ('recommended', 'Recommended'),
        ('optional', 'Optional'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_intake = models.ForeignKey(ProgramIntake, on_delete=models.CASCADE, related_name='requirements')
    
    # Requirement Details
    title = models.CharField(max_length=200, help_text="Requirement title")
    description = models.TextField(help_text="Detailed description of the requirement")
    requirement_type = models.CharField(max_length=20, choices=REQUIREMENT_TYPES)
    priority_level = models.CharField(max_length=20, choices=PRIORITY_LEVELS, default='mandatory')
    
    # Specific Requirements
    minimum_age = models.IntegerField(null=True, blank=True, help_text="Minimum age requirement")
    maximum_age = models.IntegerField(null=True, blank=True, help_text="Maximum age requirement")
    minimum_gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, 
                                    validators=[MinValueValidator(0), MaxValueValidator(4)],
                                    help_text="Minimum GPA requirement")
    minimum_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                           validators=[MinValueValidator(0), MaxValueValidator(100)],
                                           help_text="Minimum percentage requirement")
    
    # Document Requirements
    required_documents = models.JSONField(default=list, blank=True, 
                                        help_text="List of required document types")
    document_deadline = models.DateField(null=True, blank=True, 
                                       help_text="Deadline for document submission")
    
    # Language Requirements
    language_requirements = models.JSONField(default=dict, blank=True,
                                           help_text="Language proficiency requirements")
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['priority_level', 'requirement_type', 'title']
        verbose_name = "Program Requirement"
        verbose_name_plural = "Program Requirements"

    def __str__(self):
        return f"{self.program_intake} - {self.title}"

    def is_mandatory(self):
        return self.priority_level == 'mandatory'

    def is_age_requirement_met(self, age):
        """Check if age requirement is met."""
        if self.minimum_age and age < self.minimum_age:
            return False
        if self.maximum_age and age > self.maximum_age:
            return False
        return True

    def is_gpa_requirement_met(self, gpa):
        """Check if GPA requirement is met."""
        if not self.minimum_gpa:
            return True
        return gpa >= self.minimum_gpa

    def is_percentage_requirement_met(self, percentage):
        """Check if percentage requirement is met."""
        if not self.minimum_percentage:
            return True
        return percentage >= self.minimum_percentage


class MinimumReportingRequirement(models.Model):
    """
    Minimum requirements that must be met for students to report for an intake.
    """
    REQUIREMENT_CATEGORIES = [
        ('documents', 'Document Requirements'),
        ('fees', 'Fee Requirements'),
        ('medical', 'Medical Requirements'),
        ('accommodation', 'Accommodation Requirements'),
        ('orientation', 'Orientation Requirements'),
        ('registration', 'Registration Requirements'),
        ('other', 'Other Requirements'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('exempted', 'Exempted'),
        ('waived', 'Waived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_intake = models.ForeignKey(ProgramIntake, on_delete=models.CASCADE, related_name='reporting_requirements')
    
    # Requirement Details
    title = models.CharField(max_length=200, help_text="Reporting requirement title")
    description = models.TextField(help_text="Detailed description of the requirement")
    category = models.CharField(max_length=20, choices=REQUIREMENT_CATEGORIES)
    
    # Requirements
    required_documents = models.JSONField(default=list, blank=True,
                                        help_text="List of required documents for reporting")
    required_fees = models.JSONField(default=list, blank=True,
                                   help_text="List of required fees for reporting")
    required_actions = models.JSONField(default=list, blank=True,
                                      help_text="List of required actions for reporting")
    
    # Deadlines and Timing
    deadline_date = models.DateField(null=True, blank=True,
                                   help_text="Deadline for completing this requirement")
    can_report_without = models.BooleanField(default=False,
                                           help_text="Can student report without completing this requirement")
    auto_approve = models.BooleanField(default=False,
                                     help_text="Automatically approve when documents are uploaded")
    
    # Verification
    requires_manual_verification = models.BooleanField(default=True,
                                                     help_text="Requires manual verification by staff")
    verified_by_role = models.CharField(max_length=50, blank=True, null=True,
                                      help_text="Role required to verify this requirement")
    
    # Additional Information
    instructions = models.TextField(blank=True, null=True,
                                  help_text="Instructions for students")
    notes = models.TextField(blank=True, null=True,
                           help_text="Internal notes for staff")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'title']
        verbose_name = "Minimum Reporting Requirement"
        verbose_name_plural = "Minimum Reporting Requirements"

    def __str__(self):
        return f"{self.program_intake} - {self.title}"

    def is_deadline_passed(self):
        """Check if deadline has passed."""
        if not self.deadline_date:
            return False
        return timezone.now().date() > self.deadline_date

    def get_required_document_types(self):
        """Get list of required document types."""
        return self.required_documents or []

    def get_required_fee_types(self):
        """Get list of required fee types."""
        return self.required_fees or []

    def get_required_actions_list(self):
        """Get list of required actions."""
        return self.required_actions or []
    
    def get_fee_structures(self, is_mandatory=None):
        """Get fee structures for this reporting requirement."""
        fee_structures = self.fee_structures.filter(is_active=True)
        
        if is_mandatory is not None:
            fee_structures = fee_structures.filter(is_mandatory=is_mandatory)
        
        return fee_structures
    
    def get_total_fee_amount(self, is_mandatory=None):
        """Get total fee amount for this reporting requirement."""
        fee_structures = self.get_fee_structures(is_mandatory)
        total = sum(fs.get_effective_amount() for fs in fee_structures)
        return total
    
    def add_fee_structure(self, fee_structure, is_mandatory=True, amount_override=None, **kwargs):
        """Add a fee structure to this reporting requirement."""
        return MinimumReportingRequirementFeeStructure.objects.create(
            reporting_requirement=self,
            fee_structure=fee_structure,
            is_mandatory=is_mandatory,
            amount_override=amount_override,
            **kwargs
        )
    
    def remove_fee_structure(self, fee_structure):
        """Remove a fee structure from this reporting requirement."""
        try:
            assignment = self.fee_structures.get(fee_structure=fee_structure)
            assignment.delete()
            return True
        except MinimumReportingRequirementFeeStructure.DoesNotExist:
            return False


class StudentReportingRequirement(models.Model):
    """
    Tracks individual student's progress on reporting requirements.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
        ('exempted', 'Exempted'),
        ('waived', 'Waived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='reporting_requirements')
    reporting_requirement = models.ForeignKey('MinimumReportingRequirement', on_delete=models.CASCADE, 
                                            related_name='student_progress')
    
    # Progress Tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    completion_date = models.DateTimeField(null=True, blank=True)
    verification_date = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='verified_reporting_requirements')
    
    # Submitted Information
    submitted_documents = models.JSONField(default=list, blank=True,
                                         help_text="List of submitted document IDs")
    submitted_fees = models.JSONField(default=list, blank=True,
                                    help_text="List of submitted fee payment IDs")
    completed_actions = models.JSONField(default=list, blank=True,
                                       help_text="List of completed actions")
    
    # Verification Details
    verification_notes = models.TextField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    exemption_reason = models.TextField(blank=True, null=True)
    
    # Additional Information
    student_notes = models.TextField(blank=True, null=True,
                                   help_text="Notes from student")
    staff_notes = models.TextField(blank=True, null=True,
                                 help_text="Internal staff notes")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'reporting_requirement')
        ordering = ['-created_at']
        verbose_name = "Student Reporting Requirement"
        verbose_name_plural = "Student Reporting Requirements"

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.reporting_requirement.title}"

    def is_completed(self):
        """Check if requirement is completed."""
        return self.status in ['completed', 'verified']

    def is_verified(self):
        """Check if requirement is verified."""
        return self.status == 'verified'

    def can_report(self):
        """Check if student can report based on this requirement."""
        if self.reporting_requirement.can_report_without:
            return True
        return self.is_verified()

    def get_completion_percentage(self):
        """Get completion percentage based on submitted items."""
        total_items = (len(self.reporting_requirement.get_required_document_types()) +
                      len(self.reporting_requirement.get_required_fee_types()) +
                      len(self.reporting_requirement.get_required_actions_list()))
        
        if total_items == 0:
            return 100 if self.is_completed() else 0
        
        completed_items = (len(self.submitted_documents) +
                          len(self.submitted_fees) +
                          len(self.completed_actions))
        
        return min(100, (completed_items / total_items) * 100)

    def get_missing_items(self):
        """Get list of missing items for this requirement."""
        missing = []
        
        required_docs = self.reporting_requirement.get_required_document_types()
        submitted_docs = self.submitted_documents or []
        missing.extend([doc for doc in required_docs if doc not in submitted_docs])
        
        required_fees = self.reporting_requirement.get_required_fee_types()
        submitted_fees = self.submitted_fees or []
        missing.extend([fee for fee in required_fees if fee not in submitted_fees])
        
        required_actions = self.reporting_requirement.get_required_actions_list()
        completed_actions = self.completed_actions or []
        missing.extend([action for action in required_actions if action not in completed_actions])
        
        return missing
    
    def get_fee_structures(self, payment_status=None):
        """Get fee structures for this student reporting requirement."""
        fee_structures = self.fee_structures.all()
        
        if payment_status:
            fee_structures = fee_structures.filter(payment_status=payment_status)
        
        return fee_structures
    
    def get_total_fee_amount(self, payment_status=None):
        """Get total fee amount for this student reporting requirement."""
        fee_structures = self.get_fee_structures(payment_status)
        total = sum(fs.required_amount for fs in fee_structures)
        return total
    
    def get_total_paid_amount(self):
        """Get total amount paid for this student reporting requirement."""
        fee_structures = self.fee_structures.all()
        total = sum(fs.paid_amount for fs in fee_structures)
        return total
    
    def get_total_balance_amount(self):
        """Get total outstanding balance for this student reporting requirement."""
        fee_structures = self.fee_structures.all()
        total = sum(fs.balance_amount for fs in fee_structures)
        return total
    
    def can_report_with_fees(self):
        """Check if student can report based on fee payment status."""
        mandatory_fees = self.fee_structures.filter(
            fee_structure__is_mandatory=True
        )
        
        for fee_structure in mandatory_fees:
            if not fee_structure.can_report():
                return False
        
        return True
    
    def add_fee_structure(self, fee_structure, required_amount=None, payment_due_date=None, **kwargs):
        """Add a fee structure to this student reporting requirement."""
        if required_amount is None:
            # Get effective amount from the fee structure assignment
            try:
                assignment = self.reporting_requirement.fee_structures.get(fee_structure=fee_structure)
                required_amount = assignment.get_effective_amount()
            except MinimumReportingRequirementFeeStructure.DoesNotExist:
                required_amount = fee_structure.amount
        
        return StudentReportingRequirementFeeStructure.objects.create(
            student_reporting_requirement=self,
            fee_structure=fee_structure,
            required_amount=required_amount,
            payment_due_date=payment_due_date,
            **kwargs
        )
    
    def remove_fee_structure(self, fee_structure):
        """Remove a fee structure from this student reporting requirement."""
        try:
            assignment = self.fee_structures.get(fee_structure=fee_structure)
            assignment.delete()
            return True
        except StudentReportingRequirementFeeStructure.DoesNotExist:
            return False
    
    def create_fee_structures_from_requirement(self):
        """Create fee structures based on the reporting requirement's fee structures."""
        created_count = 0
        
        for req_fee_structure in self.reporting_requirement.fee_structures.filter(is_active=True):
            # Check if already exists
            if not self.fee_structures.filter(fee_structure=req_fee_structure.fee_structure).exists():
                self.add_fee_structure(
                    fee_structure=req_fee_structure.fee_structure,
                    required_amount=req_fee_structure.get_effective_amount()
                )
                created_count += 1
        
        return created_count


class IntakeAdmission(models.Model):
    """
    Represents a student's admission to a specific program intake.
    Created when an application is accepted and confirmation fee is paid.
    Links to the Student model for ongoing university operations.
    """
    ADMISSION_STATUS = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('confirmed', 'Confirmed (Fee Paid)'),
        ('enrolled', 'Enrolled'),
        ('deferred', 'Deferred'),
        ('withdrawn', 'Withdrawn'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated admission identifier (6 characters)")
    program_intake = models.ForeignKey(ProgramIntake, on_delete=models.CASCADE, related_name='admissions')
    application = models.ForeignKey('Application', on_delete=models.CASCADE, related_name='admissions', null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='intake_admissions')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='admissions', null=True, blank=True)
    
    # Admission Details
    admission_status = models.CharField(max_length=20, choices=ADMISSION_STATUS, default='pending')
    admission_date = models.DateTimeField(null=True, blank=True, help_text="When admission was granted")
    confirmation_date = models.DateTimeField(null=True, blank=True, help_text="When confirmation fee was paid")
    enrollment_date = models.DateTimeField(null=True, blank=True, help_text="When student enrolled")
    
    # Financial Information
    confirmation_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=50000.00,
                                                help_text="Confirmation fee amount in UGX")
    confirmation_fee_paid = models.BooleanField(default=False)
    confirmation_fee_payment_date = models.DateTimeField(null=True, blank=True)
    confirmation_fee_receipt_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Academic Information
    admission_grade = models.CharField(max_length=10, blank=True, null=True, help_text="Admission grade/score")
    scholarship_awarded = models.BooleanField(default=False)
    scholarship_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    special_conditions = models.TextField(blank=True, null=True, help_text="Special admission conditions")
    
    # Processing Information
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='processed_admissions')
    admission_notes = models.TextField(blank=True, null=True, help_text="Internal admission notes")
    student_notes = models.TextField(blank=True, null=True, help_text="Notes for student")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('program_intake', 'user')
        ordering = ['-created_at']
        verbose_name = "Intake Admission"
        verbose_name_plural = "Intake Admissions"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.program_intake} ({self.admission_status})"

    def save(self, *args, **kwargs):
        # Generate uni_id if not set
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.user.first_name} {self.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.program_intake.intake.university.code
            }
            self.uni_id = generate_uni_id(IntakeAdmission, criteria_data)
        
        super().save(*args, **kwargs)

    def is_confirmed(self):
        """Check if admission is confirmed (fee paid)."""
        return self.admission_status == 'confirmed' and self.confirmation_fee_paid

    def can_enroll(self):
        """Check if student can enroll."""
        return self.is_confirmed() and self.admission_status in ['confirmed', 'enrolled']

    def get_remaining_fee(self):
        """Get remaining confirmation fee."""
        if self.confirmation_fee_paid:
            return 0
        return self.confirmation_fee_amount

    def confirm_admission(self, receipt_number=None, payment_date=None):
        """Confirm admission by marking fee as paid and creating Student profile."""
        self.confirmation_fee_paid = True
        self.confirmation_fee_payment_date = payment_date or timezone.now()
        self.confirmation_fee_receipt_number = receipt_number
        self.admission_status = 'confirmed'
        self.confirmation_date = timezone.now()
        
        # Create Student profile if not exists
        if not self.student:
            student = Student.objects.create(
                user=self.user,
                university=self.program_intake.intake.university,
                program=self.program_intake.program,
                intake=self.program_intake.intake,
                admission_grade=self.admission_grade,
                confirmation_fee_amount=self.confirmation_fee_amount,
                confirmation_fee_paid=True,
                confirmation_fee_payment_date=self.confirmation_fee_payment_date,
                confirmation_fee_receipt_number=self.confirmation_fee_receipt_number,
                scholarship_awarded=self.scholarship_awarded,
                scholarship_amount=self.scholarship_amount,
                special_conditions=self.special_conditions,
                admission_date=self.admission_date,
                confirmation_date=self.confirmation_date,
                processed_by=self.processed_by,
                status='active'
            )
            self.student = student
        
        self.save()

    def enroll_student(self):
        """Enroll the student."""
        if self.can_enroll() and self.student:
            self.admission_status = 'enrolled'
            self.enrollment_date = timezone.now()
            self.student.enroll_student()
            self.save()
            return True
        return False


class Program(models.Model):
    DEGREE_TYPES = [
        ('certificate', 'Certificate'),
        ('diploma', 'Diploma'),
        ('bachelor', 'Bachelor'),
        ('master', 'Master'),
        ('phd', 'PhD'),
        ('postgraduate', 'Postgraduate'),
    ]

    STUDY_MODES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('online', 'Online'),
        ('hybrid', 'Hybrid'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='programs')
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    degree_type = models.CharField(max_length=20, choices=DEGREE_TYPES)
    study_mode = models.CharField(max_length=20, choices=STUDY_MODES)
    duration_years = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    description = models.TextField()
    requirements = models.TextField(help_text="Admission requirements")
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    application_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['university', 'code']
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.university.name}"


class Guardian(models.Model):
    """Represents guardian/parent information for applicants."""
    RELATIONSHIP_CHOICES = [
        ('father', 'Father'),
        ('mother', 'Mother'),
        ('guardian', 'Guardian'),
        ('spouse', 'Spouse'),
        ('sibling', 'Sibling'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guardian_info')
    full_name = models.CharField(max_length=200)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)
    address = models.TextField()
    occupation = models.CharField(max_length=100, blank=True)
    employer = models.CharField(max_length=100, blank=True)
    annual_income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return f"{self.full_name} ({self.relationship})"


class AcademicRecord(models.Model):
    """Represents academic records and qualifications."""
    CERTIFICATE_TYPES = [
        ('high_school', 'High School'),
        ('a_level', 'A-Level'),
        ('o_level', 'O-Level'),
        ('diploma', 'Diploma'),
        ('bachelor', 'Bachelor'),
        ('master', 'Master'),
        ('phd', 'PhD'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='academic_records')
    institution_name = models.CharField(max_length=200)
    certificate_type = models.CharField(max_length=20, choices=CERTIFICATE_TYPES)
    year_of_completion = models.IntegerField()
    gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, 
                             validators=[MinValueValidator(0), MaxValueValidator(4)])
    total_marks = models.IntegerField(null=True, blank=True)
    obtained_marks = models.IntegerField(null=True, blank=True)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                   validators=[MinValueValidator(0), MaxValueValidator(100)])
    transcript_file = models.FileField(upload_to='transcripts/', blank=True, null=True)
    certificate_file = models.FileField(upload_to='certificates/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                  related_name='verified_records')
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-year_of_completion']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.institution_name} ({self.year_of_completion})"


class Application(models.Model):
    """Main application model for university admissions."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('waitlisted', 'Waitlisted'),
        ('withdrawn', 'Withdrawn'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application_number = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='applications')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='applications')
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='applications')
    
    # Personal Information
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ])
    nationality = models.CharField(max_length=100)
    national_id = models.CharField(max_length=50)
    passport_number = models.CharField(max_length=50, blank=True)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    profile_photo = models.ImageField(upload_to='application_photos/', blank=True, null=True)
    
    # Guardian Information
    guardian = models.ForeignKey(Guardian, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Program Preferences
    preferred_program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='preferred_applications')
    alternative_program_1 = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, 
                                            related_name='alternative1_applications')
    alternative_program_2 = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True,
                                            related_name='alternative2_applications')
    
    # Application Details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    submission_date = models.DateTimeField(null=True, blank=True)
    review_date = models.DateTimeField(null=True, blank=True)
    decision_date = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                  related_name='reviewed_applications')
    notes = models.TextField(blank=True)
    
    # Payment Information
    application_fee_paid = models.BooleanField(default=False)
    payment_reference = models.CharField(max_length=100, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    payment_method = models.CharField(max_length=50, blank=True)
    
    # System Fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application_number} - {self.get_full_name()}"

    def get_full_name(self):
        return f"{self.first_name} {self.middle_name} {self.last_name}".strip()

    def save(self, *args, **kwargs):
        if not self.application_number and hasattr(self, 'university') and self.university:
            # Generate application number
            year = timezone.now().year
            count = Application.objects.filter(
                university=self.university,
                created_at__year=year
            ).count() + 1
            self.application_number = f"{self.university.code}{year}{count:06d}"
        super().save(*args, **kwargs)

    def can_advance_to_status(self, new_status):
        """Check if application can advance to new status."""
        valid_transitions = {
            'draft': ['submitted', 'withdrawn'],
            'submitted': ['under_review', 'withdrawn'],
            'under_review': ['shortlisted', 'accepted', 'rejected', 'waitlisted'],
            'shortlisted': ['accepted', 'rejected', 'waitlisted'],
            'accepted': ['confirmed', 'rejected'],
            'waitlisted': ['accepted', 'rejected'],
            'rejected': [],
            'withdrawn': []
        }
        return new_status in valid_transitions.get(self.status, [])

    def get_required_documents(self):
        """Get list of required documents for current status."""
        # Get program requirements
        program_requirements = ProgramRequirement.objects.filter(
            program_intake__program=self.program,
            program_intake__intake=self.intake,
            requirement_type='document',
            is_active=True
        )
        
        required_docs = []
        for req in program_requirements:
            if req.required_documents:
                required_docs.extend(req.required_documents)
        
        return list(set(required_docs))  # Remove duplicates

    def get_uploaded_documents(self):
        """Get list of uploaded document types."""
        return list(self.documents.values_list('document_type', flat=True))

    def get_missing_documents(self):
        """Get list of missing required documents."""
        required = self.get_required_documents()
        uploaded = self.get_uploaded_documents()
        return [doc for doc in required if doc not in uploaded]

    def calculate_completion_percentage(self):
        """Calculate application completion percentage."""
        total_fields = 0
        completed_fields = 0
        
        # Personal information fields
        personal_fields = [
            'first_name', 'last_name', 'date_of_birth', 'gender',
            'nationality', 'national_id', 'phone_number', 'email',
            'address', 'city', 'state', 'country', 'postal_code'
        ]
        
        for field in personal_fields:
            total_fields += 1
            if getattr(self, field):
                completed_fields += 1
        
        # Guardian information
        total_fields += 1
        if self.guardian:
            completed_fields += 1
        
        # Program preferences
        total_fields += 1
        if self.preferred_program:
            completed_fields += 1
        
        # Documents
        required_docs = len(self.get_required_documents())
        uploaded_docs = len(self.get_uploaded_documents())
        if required_docs > 0:
            total_fields += 1
            if uploaded_docs >= required_docs:
                completed_fields += 1
        
        # Payment
        total_fields += 1
        if self.application_fee_paid:
            completed_fields += 1
        
        if total_fields == 0:
            return 100
        
        return (completed_fields / total_fields) * 100

    def get_application_statistics(self):
        """Get application statistics."""
        return {
            'completion_percentage': self.calculate_completion_percentage(),
            'required_documents': len(self.get_required_documents()),
            'uploaded_documents': len(self.get_uploaded_documents()),
            'missing_documents': len(self.get_missing_documents()),
            'days_since_submission': (timezone.now() - self.submission_date).days if self.submission_date else None,
            'is_complete': self.calculate_completion_percentage() >= 100,
        }

    def can_be_submitted(self):
        """Check if application can be submitted."""
        return (
            self.status == 'draft' and
            self.calculate_completion_percentage() >= 80 and  # At least 80% complete
            self.application_fee_paid and
            len(self.get_missing_documents()) == 0
        )

    def submit_application(self):
        """Submit the application."""
        if self.can_be_submitted():
            self.status = 'submitted'
            self.submission_date = timezone.now()
            self.save()
            return True
        return False

    def get_processing_time(self):
        """Get processing time in days."""
        if not self.submission_date:
            return None
        
        end_date = self.decision_date or timezone.now()
        return (end_date - self.submission_date).days


class ApplicationDocument(models.Model):
    """Documents attached to applications."""
    DOCUMENT_TYPES = [
        ('transcript', 'Academic Transcript'),
        ('certificate', 'Academic Certificate'),
        ('passport', 'Passport Copy'),
        ('photo', 'Passport Photo'),
        ('recommendation', 'Recommendation Letter'),
        ('personal_statement', 'Personal Statement'),
        ('medical_report', 'Medical Report'),
        ('financial_statement', 'Financial Statement'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='application_documents/')
    description = models.CharField(max_length=200, blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['document_type']

    def __str__(self):
        return f"{self.application.application_number} - {self.get_document_type_display()}"


class ApplicationReview(models.Model):
    """Review records for applications."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='application_reviews')
    review_date = models.DateTimeField(auto_now_add=True)
    academic_score = models.IntegerField(null=True, blank=True, 
                                       validators=[MinValueValidator(0), MaxValueValidator(100)])
    interview_score = models.IntegerField(null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)])
    overall_score = models.IntegerField(null=True, blank=True,
                                      validators=[MinValueValidator(0), MaxValueValidator(100)])
    recommendation = models.CharField(max_length=20, choices=[
        ('accept', 'Accept'),
        ('reject', 'Reject'),
        ('waitlist', 'Waitlist'),
        ('conditional', 'Conditional Acceptance'),
    ])
    comments = models.TextField()
    is_final_review = models.BooleanField(default=False)

    class Meta:
        ordering = ['-review_date']

    def __str__(self):
        return f"{self.application.application_number} - {self.reviewer.get_full_name()}"


class Scholarship(models.Model):
    """Scholarship information for applications."""
    SCHOLARSHIP_TYPES = [
        ('merit', 'Merit-based'),
        ('need', 'Need-based'),
        ('athletic', 'Athletic'),
        ('academic', 'Academic Excellence'),
        ('minority', 'Minority'),
        ('international', 'International Student'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='scholarships')
    scholarship_type = models.CharField(max_length=20, choices=SCHOLARSHIP_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                   validators=[MinValueValidator(0), MaxValueValidator(100)])
    description = models.TextField()
    requirements = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application.application_number} - {self.get_scholarship_type_display()}"


# =============================================================================
# COMMUNICATION & NOTIFICATION SYSTEM
# =============================================================================

class ApplicationEmailTemplate(models.Model):
    """Email templates for different application stages."""
    TEMPLATE_TYPES = [
        ('application_submitted', 'Application Submitted'),
        ('status_change', 'Status Change'),
        ('deadline_reminder', 'Deadline Reminder'),
        ('document_request', 'Document Request'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('acceptance', 'Acceptance'),
        ('rejection', 'Rejection'),
        ('waitlist', 'Waitlist'),
        ('payment_reminder', 'Payment Reminder'),
        ('enrollment', 'Enrollment'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Template name")
    template_type = models.CharField(max_length=50, choices=TEMPLATE_TYPES)
    subject_template = models.CharField(max_length=200, help_text="Email subject template")
    body_template = models.TextField(help_text="Email body template (HTML supported)")
    variables = models.JSONField(default=list, help_text="Available template variables")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['template_type', 'name']
        verbose_name = "Application Email Template"
        verbose_name_plural = "Application Email Templates"
    
    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()})"


class ApplicationNotification(models.Model):
    """Automated notifications for application events."""
    NOTIFICATION_TYPES = [
        ('status_change', 'Status Change'),
        ('deadline_reminder', 'Deadline Reminder'),
        ('document_request', 'Document Request'),
        ('payment_reminder', 'Payment Reminder'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('acceptance', 'Acceptance'),
        ('rejection', 'Rejection'),
        ('waitlist', 'Waitlist'),
        ('enrollment', 'Enrollment'),
        ('custom', 'Custom Message'),
    ]
    
    DELIVERY_METHODS = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('both', 'Email & SMS'),
    ]
    
    DELIVERY_STATUS = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    recipient_email = models.EmailField()
    recipient_phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    delivery_method = models.CharField(max_length=20, choices=DELIVERY_METHODS, default='email')
    delivery_status = models.CharField(max_length=20, choices=DELIVERY_STATUS, default='pending')
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    failure_reason = models.TextField(blank=True, null=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Application Notification"
        verbose_name_plural = "Application Notifications"
    
    def __str__(self):
        return f"{self.application.application_number} - {self.get_notification_type_display()}"
    
    def can_retry(self):
        """Check if notification can be retried."""
        return self.retry_count < self.max_retries and self.delivery_status in ['failed', 'bounced']
    
    def mark_sent(self):
        """Mark notification as sent."""
        self.delivery_status = 'sent'
        self.sent_at = timezone.now()
        self.save()
    
    def mark_delivered(self):
        """Mark notification as delivered."""
        self.delivery_status = 'delivered'
        self.delivered_at = timezone.now()
        self.save()
    
    def mark_failed(self, reason=None):
        """Mark notification as failed."""
        self.delivery_status = 'failed'
        self.failure_reason = reason
        self.retry_count += 1
        self.save()


# =============================================================================
# DEADLINE MANAGEMENT SYSTEM
# =============================================================================

class ApplicationDeadline(models.Model):
    """Manage various application deadlines."""
    DEADLINE_TYPES = [
        ('application', 'Application Deadline'),
        ('document', 'Document Submission'),
        ('payment', 'Payment Deadline'),
        ('interview', 'Interview Scheduling'),
        ('enrollment', 'Enrollment Deadline'),
        ('registration', 'Registration Deadline'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='deadlines')
    deadline_type = models.CharField(max_length=50, choices=DEADLINE_TYPES)
    deadline_date = models.DateTimeField(help_text="Deadline date and time")
    reminder_days = models.JSONField(default=list, help_text="Days before deadline to send reminders [7, 3, 1]")
    is_active = models.BooleanField(default=True)
    description = models.TextField(help_text="Description of the deadline")
    instructions = models.TextField(blank=True, null=True, help_text="Instructions for applicants")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['deadline_date']
        verbose_name = "Application Deadline"
        verbose_name_plural = "Application Deadlines"
    
    def __str__(self):
        return f"{self.intake} - {self.get_deadline_type_display()}"
    
    def is_passed(self):
        """Check if deadline has passed."""
        return timezone.now() > self.deadline_date
    
    def get_days_remaining(self):
        """Get days remaining until deadline."""
        if self.is_passed():
            return 0
        remaining = self.deadline_date - timezone.now()
        return max(0, remaining.days)
    
    def should_send_reminder(self):
        """Check if reminder should be sent."""
        days_remaining = self.get_days_remaining()
        return days_remaining in self.reminder_days


class ApplicationExtension(models.Model):
    """Handle deadline extensions."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='extensions')
    deadline = models.ForeignKey(ApplicationDeadline, on_delete=models.CASCADE, related_name='extensions')
    original_deadline = models.DateTimeField(help_text="Original deadline date")
    new_deadline = models.DateTimeField(help_text="Requested new deadline date")
    reason = models.TextField(help_text="Reason for extension request")
    supporting_documents = models.JSONField(default=list, blank=True, help_text="Supporting document IDs")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requested_extensions')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_extensions')
    approval_notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Application Extension"
        verbose_name_plural = "Application Extensions"
    
    def __str__(self):
        return f"{self.application.application_number} - {self.deadline.get_deadline_type_display()}"
    
    def can_be_approved(self):
        """Check if extension can be approved."""
        return self.status == 'pending' and not self.deadline.is_passed()
    
    def approve(self, approved_by, notes=None):
        """Approve the extension."""
        if self.can_be_approved():
            self.status = 'approved'
            self.approved_by = approved_by
            self.approval_notes = notes
            self.save()
            return True
        return False
    
    def reject(self, approved_by, notes=None):
        """Reject the extension."""
        if self.status == 'pending':
            self.status = 'rejected'
            self.approved_by = approved_by
            self.approval_notes = notes
            self.save()
            return True
        return False


# =============================================================================
# ANALYTICS & REPORTING SYSTEM
# =============================================================================

class ApplicationAnalytics(models.Model):
    """Track application metrics and trends."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='analytics')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField(help_text="Date for these metrics")
    
    # Application counts
    total_applications = models.IntegerField(default=0)
    submitted_applications = models.IntegerField(default=0)
    under_review = models.IntegerField(default=0)
    shortlisted = models.IntegerField(default=0)
    accepted = models.IntegerField(default=0)
    rejected = models.IntegerField(default=0)
    waitlisted = models.IntegerField(default=0)
    withdrawn = models.IntegerField(default=0)
    
    # Conversion metrics
    conversion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Acceptance rate percentage")
    average_processing_time = models.IntegerField(default=0, help_text="Average processing time in days")
    
    # Financial metrics
    total_application_fees = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_confirmation_fees = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Demographics (optional)
    male_applications = models.IntegerField(default=0)
    female_applications = models.IntegerField(default=0)
    international_applications = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['intake', 'program', 'date']
        ordering = ['-date']
        verbose_name = "Application Analytics"
        verbose_name_plural = "Application Analytics"
    
    def __str__(self):
        return f"{self.program.name} - {self.date}"
    
    def calculate_conversion_rate(self):
        """Calculate conversion rate."""
        if self.total_applications == 0:
            return 0
        return (self.accepted / self.total_applications) * 100


class ApplicationDashboard(models.Model):
    """Dashboard configuration for admission staff."""
    DASHBOARD_TYPES = [
        ('staff', 'Staff Dashboard'),
        ('manager', 'Manager Dashboard'),
        ('director', 'Director Dashboard'),
        ('custom', 'Custom Dashboard'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dashboards')
    dashboard_type = models.CharField(max_length=50, choices=DASHBOARD_TYPES)
    name = models.CharField(max_length=100, help_text="Dashboard name")
    widgets = models.JSONField(default=list, help_text="List of widget configurations")
    filters = models.JSONField(default=dict, help_text="Default filters for the dashboard")
    is_default = models.BooleanField(default=False, help_text="Is this the default dashboard for this user type")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_default', 'name']
        verbose_name = "Application Dashboard"
        verbose_name_plural = "Application Dashboards"
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.name}"


# =============================================================================
# BATCH PROCESSING & AUTOMATION
# =============================================================================

class ApplicationBatch(models.Model):
    """Process multiple applications together."""
    BATCH_TYPES = [
        ('status_update', 'Status Update'),
        ('communication', 'Communication'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('review_assignment', 'Review Assignment'),
        ('deadline_extension', 'Deadline Extension'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Batch name")
    description = models.TextField(blank=True, help_text="Batch description")
    batch_type = models.CharField(max_length=50, choices=BATCH_TYPES)
    applications = models.ManyToManyField(Application, related_name='batches')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_batches')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_batches')
    processed_at = models.DateTimeField(null=True, blank=True)
    results = models.JSONField(default=dict, help_text="Batch processing results")
    error_log = models.TextField(blank=True, null=True, help_text="Error log if batch failed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Application Batch"
        verbose_name_plural = "Application Batches"
    
    def __str__(self):
        return f"{self.name} ({self.get_batch_type_display()})"
    
    def get_application_count(self):
        """Get number of applications in this batch."""
        return self.applications.count()
    
    def can_be_processed(self):
        """Check if batch can be processed."""
        return self.status == 'pending' and self.applications.exists()
    
    def mark_processing(self):
        """Mark batch as processing."""
        self.status = 'processing'
        self.save()
    
    def mark_completed(self, results=None):
        """Mark batch as completed."""
        self.status = 'completed'
        self.processed_at = timezone.now()
        if results:
            self.results = results
        self.save()
    
    def mark_failed(self, error_log=None):
        """Mark batch as failed."""
        self.status = 'failed'
        self.processed_at = timezone.now()
        if error_log:
            self.error_log = error_log
        self.save()


class ApplicationAutomation(models.Model):
    """Automated actions for applications."""
    AUTOMATION_TYPES = [
        ('status_change', 'Status Change'),
        ('notification', 'Notification'),
        ('document_request', 'Document Request'),
        ('deadline_reminder', 'Deadline Reminder'),
        ('review_assignment', 'Review Assignment'),
        ('data_validation', 'Data Validation'),
        ('other', 'Other'),
    ]
    
    TRIGGER_TYPES = [
        ('status_change', 'Status Change'),
        ('document_upload', 'Document Upload'),
        ('payment_received', 'Payment Received'),
        ('deadline_approaching', 'Deadline Approaching'),
        ('time_based', 'Time Based'),
        ('manual', 'Manual Trigger'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Automation name")
    description = models.TextField(blank=True, help_text="Automation description")
    automation_type = models.CharField(max_length=50, choices=AUTOMATION_TYPES)
    trigger_condition = models.JSONField(help_text="When to trigger this automation")
    action_type = models.CharField(max_length=50, help_text="What action to perform")
    action_config = models.JSONField(help_text="Configuration for the action")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_automations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Application Automation"
        verbose_name_plural = "Application Automations"
    
    def __str__(self):
        return f"{self.name} ({self.get_automation_type_display()})"
    
    def can_trigger(self, application, trigger_data):
        """Check if automation can be triggered for given application and data."""
        # Implementation would depend on trigger_condition structure
        return True  # Placeholder


# =============================================================================
# INTEGRATION FEATURES
# =============================================================================

class ApplicationIntegration(models.Model):
    """Integration with external systems."""
    INTEGRATION_TYPES = [
        ('webhook', 'Webhook'),
        ('api', 'API Integration'),
        ('file_import', 'File Import'),
        ('file_export', 'File Export'),
        ('database_sync', 'Database Sync'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('error', 'Error'),
        ('testing', 'Testing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Integration name")
    integration_type = models.CharField(max_length=50, choices=INTEGRATION_TYPES)
    description = models.TextField(blank=True, help_text="Integration description")
    config = models.JSONField(help_text="Integration configuration")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    is_active = models.BooleanField(default=True)
    last_sync = models.DateTimeField(null=True, blank=True)
    sync_status = models.CharField(max_length=20, default='idle')
    error_log = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_integrations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Application Integration"
        verbose_name_plural = "Application Integrations"
    
    def __str__(self):
        return f"{self.name} ({self.get_integration_type_display()})"
    
    def can_sync(self):
        """Check if integration can perform sync."""
        return self.is_active and self.status == 'active'


class ApplicationWebhook(models.Model):
    """Webhook events for application changes."""
    EVENT_TYPES = [
        ('application_created', 'Application Created'),
        ('application_updated', 'Application Updated'),
        ('status_changed', 'Status Changed'),
        ('document_uploaded', 'Document Uploaded'),
        ('payment_received', 'Payment Received'),
        ('review_completed', 'Review Completed'),
        ('admission_confirmed', 'Admission Confirmed'),
        ('student_enrolled', 'Student Enrolled'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('retrying', 'Retrying'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='webhooks')
    integration = models.ForeignKey(ApplicationIntegration, on_delete=models.CASCADE, related_name='webhooks')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    payload = models.JSONField(help_text="Webhook payload data")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    sent_at = models.DateTimeField(null=True, blank=True)
    response_status = models.IntegerField(null=True, blank=True, help_text="HTTP response status")
    response_body = models.TextField(blank=True, help_text="Response body from webhook endpoint")
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Application Webhook"
        verbose_name_plural = "Application Webhooks"
    
    def __str__(self):
        return f"{self.application.application_number} - {self.get_event_type_display()}"
    
    def can_retry(self):
        """Check if webhook can be retried."""
        return self.retry_count < self.max_retries and self.status in ['failed', 'retrying']
    
    def mark_sent(self, response_status=None, response_body=None):
        """Mark webhook as sent."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        if response_status:
            self.response_status = response_status
        if response_body:
            self.response_body = response_body
        self.save()
    
    def mark_failed(self):
        """Mark webhook as failed."""
        self.status = 'failed'
        self.retry_count += 1
        self.save()


# =============================================================================
# PROGRAM ENROLLMENT SYSTEM (Post-Admission Management)
# =============================================================================

class ProgramEnrollment(models.Model):
    """
    Manages student enrollment in programs after admission acceptance.
    This is the bridge between admission acceptance and ongoing student management.
    """
    ENROLLMENT_STATUS = [
        ('pending', 'Pending Enrollment'),
        ('enrolled', 'Enrolled'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('graduated', 'Graduated'),
        ('withdrawn', 'Withdrawn'),
        ('transferred', 'Transferred'),
        ('deferred', 'Deferred'),
    ]
    
    ENROLLMENT_TYPES = [
        ('regular', 'Regular Enrollment'),
        ('conditional', 'Conditional Enrollment'),
        ('provisional', 'Provisional Enrollment'),
        ('audit', 'Audit Enrollment'),
        ('part_time', 'Part-time Enrollment'),
        ('full_time', 'Full-time Enrollment'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated enrollment identifier (6 characters)")
    
    # Core Relationships
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='program_enrollments')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='enrollments')
    intake = models.ForeignKey(Intake, on_delete=models.CASCADE, related_name='enrollments')
    admission = models.ForeignKey(IntakeAdmission, on_delete=models.CASCADE, related_name='enrollments')
    
    # Enrollment Details
    enrollment_status = models.CharField(max_length=20, choices=ENROLLMENT_STATUS, default='pending')
    enrollment_type = models.CharField(max_length=20, choices=ENROLLMENT_TYPES, default='regular')
    enrollment_date = models.DateTimeField(null=True, blank=True, help_text="When enrollment was completed")
    effective_date = models.DateField(help_text="When enrollment becomes effective")
    expected_graduation_date = models.DateField(null=True, blank=True)
    actual_graduation_date = models.DateField(null=True, blank=True)
    
    # Academic Information
    current_year = models.IntegerField(default=1, help_text="Current academic year")
    current_semester = models.IntegerField(default=1, help_text="Current semester")
    total_credits_required = models.IntegerField(default=120, help_text="Total credits required for graduation")
    credits_completed = models.IntegerField(default=0, help_text="Credits completed so far")
    current_gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True,
                                    validators=[MinValueValidator(0), MaxValueValidator(4)])
    cumulative_gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True,
                                       validators=[MinValueValidator(0), MaxValueValidator(4)])
    
    # Financial Information
    tuition_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    scholarship_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    financial_aid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_plan_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Academic Standing
    academic_standing = models.CharField(max_length=20, choices=[
        ('good', 'Good Standing'),
        ('probation', 'Academic Probation'),
        ('warning', 'Academic Warning'),
        ('suspended', 'Academic Suspension'),
        ('dismissed', 'Academic Dismissal'),
    ], default='good')
    
    # Special Conditions
    special_conditions = models.TextField(blank=True, null=True, help_text="Special enrollment conditions")
    academic_advisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='advised_enrollments')
    notes = models.TextField(blank=True, null=True, help_text="Internal notes")
    
    # Processing Information
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='processed_enrollments')
    enrollment_verified = models.BooleanField(default=False)
    verification_date = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='verified_enrollments')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['student', 'program', 'intake']
        ordering = ['-created_at']
        verbose_name = "Program Enrollment"
        verbose_name_plural = "Program Enrollments"
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.program.name} ({self.enrollment_status})"
    
    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.student.user.first_name} {self.student.user.last_name} {self.program.name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.student.university.code
            }
            self.uni_id = generate_uni_id(ProgramEnrollment, criteria_data)
        
        super().save(*args, **kwargs)
    
    def is_active(self):
        """Check if enrollment is active."""
        return self.enrollment_status in ['enrolled', 'active']
    
    def can_graduate(self):
        """Check if student can graduate."""
        return (self.credits_completed >= self.total_credits_required and 
                self.academic_standing == 'good' and
                self.enrollment_status == 'active')
    
    def get_progress_percentage(self):
        """Get enrollment progress percentage."""
        if self.total_credits_required == 0:
            return 0
        return min(100, (self.credits_completed / self.total_credits_required) * 100)
    
    def get_remaining_credits(self):
        """Get remaining credits for graduation."""
        return max(0, self.total_credits_required - self.credits_completed)
    
    def get_expected_graduation_date(self):
        """Calculate expected graduation date based on current progress."""
        if self.expected_graduation_date:
            return self.expected_graduation_date
        
        # Calculate based on credits completed and program duration
        remaining_credits = self.get_remaining_credits()
        credits_per_semester = 15  # Default assumption
        semesters_remaining = remaining_credits / credits_per_semester
        
        from datetime import timedelta
        return self.effective_date + timedelta(days=int(semesters_remaining * 180))  # 6 months per semester
    
    def enroll_student(self, processed_by_user=None):
        """Enroll the student in the program."""
        if self.enrollment_status == 'pending':
            self.enrollment_status = 'enrolled'
            self.enrollment_date = timezone.now()
            self.processed_by = processed_by_user
            self.save()
            
            # Trigger background tasks
            from .tasks import (
                create_student_financial_account,
                setup_student_academic_records,
                send_enrollment_confirmation,
                create_student_portal_access
            )
            
            # Queue background tasks
            create_student_financial_account.delay(str(self.id))
            setup_student_academic_records.delay(str(self.id))
            send_enrollment_confirmation.delay(str(self.id))
            create_student_portal_access.delay(str(self.id))
            
            return True
        return False
    
    def activate_enrollment(self):
        """Activate the enrollment."""
        if self.enrollment_status == 'enrolled':
            self.enrollment_status = 'active'
            self.save()
            return True
        return False
    
    def suspend_enrollment(self, reason=None):
        """Suspend the enrollment."""
        self.enrollment_status = 'suspended'
        if reason:
            self.notes = f"{self.notes}\nSuspended: {reason}" if self.notes else f"Suspended: {reason}"
        self.save()
        return True
    
    def withdraw_enrollment(self, reason=None):
        """Withdraw from the program."""
        self.enrollment_status = 'withdrawn'
        if reason:
            self.notes = f"{self.notes}\nWithdrawn: {reason}" if self.notes else f"Withdrawn: {reason}"
        self.save()
        return True
    
    def graduate_student(self, graduation_date=None):
        """Mark student as graduated."""
        if self.can_graduate():
            self.enrollment_status = 'graduated'
            self.actual_graduation_date = graduation_date or timezone.now().date()
            self.save()
            
            # Trigger graduation tasks
            from .tasks import (
                generate_graduation_certificate,
                update_alumni_records,
                send_graduation_notification
            )
            
            generate_graduation_certificate.delay(str(self.id))
            update_alumni_records.delay(str(self.id))
            send_graduation_notification.delay(str(self.id))
            
            return True
        return False


class EnrollmentDocument(models.Model):
    """
    Documents required for enrollment verification.
    """
    DOCUMENT_TYPES = [
        ('acceptance_letter', 'Acceptance Letter'),
        ('confirmation_fee_receipt', 'Confirmation Fee Receipt'),
        ('medical_certificate', 'Medical Certificate'),
        ('passport_photo', 'Passport Photo'),
        ('academic_transcript', 'Academic Transcript'),
        ('birth_certificate', 'Birth Certificate'),
        ('national_id', 'National ID Copy'),
        ('passport', 'Passport Copy'),
        ('visa', 'Visa Copy'),
        ('insurance', 'Insurance Certificate'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(ProgramEnrollment, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='enrollment_documents/')
    description = models.CharField(max_length=200, blank=True)
    is_required = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['document_type']
        verbose_name = "Enrollment Document"
        verbose_name_plural = "Enrollment Documents"
    
    def __str__(self):
        return f"{self.enrollment} - {self.get_document_type_display()}"
    
    def verify_document(self, verified_by_user):
        """Verify the document."""
        self.is_verified = True
        self.verified_by = verified_by_user
        self.verified_at = timezone.now()
        self.save()
        
        # Check if all required documents are verified
        required_docs = self.enrollment.documents.filter(is_required=True)
        if required_docs.count() == required_docs.filter(is_verified=True).count():
            # All required documents verified, trigger enrollment completion
            from .tasks import check_enrollment_completion
            check_enrollment_completion.delay(str(self.enrollment.id))


class EnrollmentRequirement(models.Model):
    """
    Requirements that must be met for enrollment completion.
    """
    REQUIREMENT_TYPES = [
        ('document', 'Document Requirement'),
        ('fee', 'Fee Requirement'),
        ('medical', 'Medical Requirement'),
        ('academic', 'Academic Requirement'),
        ('language', 'Language Requirement'),
        ('orientation', 'Orientation Requirement'),
        ('other', 'Other Requirement'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='enrollment_requirements')
    requirement_type = models.CharField(max_length=20, choices=REQUIREMENT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_mandatory = models.BooleanField(default=True)
    deadline_days = models.IntegerField(null=True, blank=True, help_text="Days after enrollment to complete")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['requirement_type', 'title']
        verbose_name = "Enrollment Requirement"
        verbose_name_plural = "Enrollment Requirements"
    
    def __str__(self):
        return f"{self.program.name} - {self.title}"


class EnrollmentRequirementStatus(models.Model):
    """
    Tracks completion status of enrollment requirements for each student.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('verified', 'Verified'),
        ('exempted', 'Exempted'),
        ('waived', 'Waived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(ProgramEnrollment, on_delete=models.CASCADE, related_name='requirement_statuses')
    requirement = models.ForeignKey(EnrollmentRequirement, on_delete=models.CASCADE, related_name='statuses')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    completion_date = models.DateTimeField(null=True, blank=True)
    verification_date = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['enrollment', 'requirement']
        ordering = ['requirement__requirement_type', 'requirement__title']
        verbose_name = "Enrollment Requirement Status"
        verbose_name_plural = "Enrollment Requirement Statuses"
    
    def __str__(self):
        return f"{self.enrollment} - {self.requirement.title} ({self.status})"
    
    def mark_completed(self, verified_by_user=None):
        """Mark requirement as completed."""
        self.status = 'completed'
        self.completion_date = timezone.now()
        if verified_by_user:
            self.status = 'verified'
            self.verified_by = verified_by_user
            self.verification_date = timezone.now()
        self.save()
        
        # Check if all requirements are completed
        from .tasks import check_enrollment_completion
        check_enrollment_completion.delay(str(self.enrollment.id))


class EnrollmentNotification(models.Model):
    """
    Notifications related to enrollment process.
    """
    NOTIFICATION_TYPES = [
        ('enrollment_created', 'Enrollment Created'),
        ('document_required', 'Document Required'),
        ('requirement_pending', 'Requirement Pending'),
        ('enrollment_completed', 'Enrollment Completed'),
        ('enrollment_activated', 'Enrollment Activated'),
        ('academic_standing_change', 'Academic Standing Change'),
        ('graduation_eligible', 'Graduation Eligible'),
        ('enrollment_suspended', 'Enrollment Suspended'),
        ('enrollment_withdrawn', 'Enrollment Withdrawn'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(ProgramEnrollment, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Enrollment Notification"
        verbose_name_plural = "Enrollment Notifications"
    
    def __str__(self):
        return f"{self.enrollment} - {self.title}"
    
    def send_notification(self):
        """Send the notification."""
        # This would integrate with the notification system
        self.is_sent = True
        self.sent_at = timezone.now()
        self.save()

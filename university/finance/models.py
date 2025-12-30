"""
Financial Management System models.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from core.models import User, University, Account
from admissions.models import Program, Student
import uuid
from decimal import Decimal


class FeeType(models.Model):
    """
    Customizable fee types that can be created by universities.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='fee_types')
    code = models.CharField(max_length=50, help_text="Short code for the fee type (e.g., 'TUITION', 'REG')")
    name = models.CharField(max_length=200, help_text="Full name of the fee type")
    description = models.TextField(blank=True, null=True, help_text="Description of what this fee covers")
    is_mandatory = models.BooleanField(default=True, help_text="Is this fee type mandatory by default?")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['university', 'code']
        ordering = ['university', 'name']
        verbose_name = "Fee Type"
        verbose_name_plural = "Fee Types"
    
    def __str__(self):
        return f"{self.university.name} - {self.name}"
    
    @classmethod
    def get_default_fee_types(cls, university):
        """Create default fee types for a university if they don't exist."""
        default_types = [
            ('TUITION', 'Tuition Fee', 'Main academic program fee', True),
            ('REG', 'Registration Fee', 'Student registration and enrollment fee', True),
            ('LIB', 'Library Fee', 'Library access and resources fee', True),
            ('LAB', 'Laboratory Fee', 'Laboratory equipment and materials fee', False),
            ('EXAM', 'Examination Fee', 'Examination and assessment fee', True),
            ('UNION', 'Student Union Fee', 'Student union and activities fee', True),
            ('MED', 'Medical Fee', 'Medical services and health insurance fee', True),
            ('SPORTS', 'Sports Fee', 'Sports facilities and activities fee', False),
            ('ACCOM', 'Accommodation Fee', 'Student housing and accommodation fee', False),
            ('MEAL', 'Meal Plan Fee', 'Dining and meal plan fee', False),
            ('TRANS', 'Transport Fee', 'Transportation and shuttle service fee', False),
            ('OTHER', 'Other Fee', 'Miscellaneous and other fees', False),
        ]
        
        created_count = 0
        for code, name, description, is_mandatory in default_types:
            fee_type, created = cls.objects.get_or_create(
                university=university,
                code=code,
                defaults={
                    'name': name,
                    'description': description,
                    'is_mandatory': is_mandatory,
                    'is_active': True
                }
            )
            if created:
                created_count += 1
        
        return created_count


class FeeStructure(models.Model):
    """
    Fee breakdowns by program and academic year.
    """
    
    PAYMENT_FREQUENCY = [
        ('one_time', 'One Time'),
        ('per_semester', 'Per Semester'),
        ('per_year', 'Per Year'),
        ('per_month', 'Per Month'),
        ('per_course', 'Per Course'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated fee structure identifier (6 characters)")
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='fee_structures')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='fee_structures')
    academic_year = models.CharField(max_length=20, help_text="e.g., '2024/2025'")
    
    # Fee Details
    fee_type = models.ForeignKey(FeeType, on_delete=models.CASCADE, related_name='fee_structures')
    fee_name = models.CharField(max_length=200, help_text="Custom name for this fee")
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='UGX', help_text="Currency code (UGX, USD, etc.)")
    payment_frequency = models.CharField(max_length=20, choices=PAYMENT_FREQUENCY, default='per_semester')
    
    # Timing
    due_date = models.DateField(null=True, blank=True, help_text="Due date for this fee")
    late_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00,
                                        validators=[MinValueValidator(0)])
    late_fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                            validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Status and Information
    is_mandatory = models.BooleanField(default=True, help_text="Is this fee mandatory?")
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True, help_text="Internal notes")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['university', 'program', 'academic_year', 'fee_type']
        ordering = ['university', 'program', 'fee_type__name']
        verbose_name = "Fee Structure"
        verbose_name_plural = "Fee Structures"

    def __str__(self):
        return f"{self.university.name} - {self.program.name} - {self.fee_name} ({self.academic_year})"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.university.name} {self.program.name} {self.fee_type.name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(FeeStructure, criteria_data)
        super().save(*args, **kwargs)

    def get_total_amount(self):
        """Get total amount including late fees if applicable."""
        return self.amount

    def calculate_late_fee(self, days_late):
        """Calculate late fee based on days late."""
        if days_late <= 0:
            return Decimal('0.00')
        
        if self.late_fee_percentage > 0:
            return (self.amount * self.late_fee_percentage / 100)
        else:
            return self.late_fee_amount


class Invoice(models.Model):
    """
    Student invoices for fee payments.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated invoice identifier (6 characters)")
    invoice_number = models.CharField(max_length=50, unique=True, blank=True,
                                    help_text="Human-readable invoice number")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='invoices')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='invoices')
    
    # Invoice Details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    academic_year = models.CharField(max_length=20)
    semester = models.CharField(max_length=20, blank=True, null=True)
    
    # Financial Information
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    late_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    balance_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Dates
    invoice_date = models.DateTimeField(default=timezone.now)
    due_date = models.DateField()
    paid_date = models.DateTimeField(null=True, blank=True)
    
    # Additional Information
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='created_invoices')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.student.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"Invoice {self.student.user.first_name} {self.student.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(Invoice, criteria_data)
        
        if not self.invoice_number:
            self.invoice_number = self.generate_invoice_number()
        
        # Calculate totals
        self.balance_amount = self.total_amount - self.paid_amount
        
        super().save(*args, **kwargs)

    def generate_invoice_number(self):
        """Generate a unique invoice number."""
        year = timezone.now().year
        month = timezone.now().month
        prefix = f"INV-{self.university.code}-{year}{month:02d}"
        
        # Count existing invoices with same prefix
        existing_count = Invoice.objects.filter(
            invoice_number__startswith=prefix
        ).count()
        
        invoice_number = f"{prefix}-{existing_count + 1:04d}"
        
        # Ensure uniqueness
        counter = 1
        original_number = invoice_number
        while Invoice.objects.filter(invoice_number=invoice_number).exists():
            invoice_number = f"{original_number[:-4]}{counter:04d}"
            counter += 1
        
        return invoice_number

    def is_overdue(self):
        """Check if invoice is overdue."""
        return self.due_date < timezone.now().date() and self.status not in ['paid', 'cancelled']

    def get_days_overdue(self):
        """Get number of days overdue."""
        if not self.is_overdue():
            return 0
        return (timezone.now().date() - self.due_date).days

    def calculate_late_fee(self):
        """Calculate late fee for overdue invoices."""
        if not self.is_overdue():
            return Decimal('0.00')
        
        days_overdue = self.get_days_overdue()
        # Simple late fee calculation - can be customized
        return Decimal(str(days_overdue * 1000))  # 1000 UGX per day


class InvoiceItem(models.Model):
    """
    Individual items on an invoice.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE, related_name='invoice_items')
    
    # Item Details
    description = models.CharField(max_length=200)
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = "Invoice Item"
        verbose_name_plural = "Invoice Items"

    def __str__(self):
        return f"{self.invoice.invoice_number} - {self.description}"

    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class Payment(models.Model):
    """
    Payment transactions.
    """
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('mobile_money', 'Mobile Money'),
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('check', 'Check'),
        ('scholarship', 'Scholarship'),
        ('loan', 'Loan'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated payment identifier (6 characters)")
    payment_number = models.CharField(max_length=50, unique=True, blank=True,
                                    help_text="Human-readable payment number")
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    
    # Payment Details
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Transaction Information
    transaction_id = models.CharField(max_length=100, blank=True, null=True,
                                    help_text="External transaction ID")
    reference_number = models.CharField(max_length=100, blank=True, null=True,
                                      help_text="Payment reference number")
    receipt_number = models.CharField(max_length=100, blank=True, null=True,
                                    help_text="Receipt number")
    
    # Dates
    payment_date = models.DateTimeField(default=timezone.now)
    processed_date = models.DateTimeField(null=True, blank=True)
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='processed_payments')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"Payment {self.payment_number} - {self.student.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"Payment {self.student.user.first_name} {self.student.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.student.university.code
            }
            self.uni_id = generate_uni_id(Payment, criteria_data)
        
        if not self.payment_number:
            self.payment_number = self.generate_payment_number()
        
        super().save(*args, **kwargs)

    def generate_payment_number(self):
        """Generate a unique payment number."""
        year = timezone.now().year
        month = timezone.now().month
        prefix = f"PAY-{self.student.university.code}-{year}{month:02d}"
        
        # Count existing payments with same prefix
        existing_count = Payment.objects.filter(
            payment_number__startswith=prefix
        ).count()
        
        payment_number = f"{prefix}-{existing_count + 1:04d}"
        
        # Ensure uniqueness
        counter = 1
        original_number = payment_number
        while Payment.objects.filter(payment_number=payment_number).exists():
            payment_number = f"{original_number[:-4]}{counter:04d}"
            counter += 1
        
        return payment_number

    def mark_completed(self):
        """Mark payment as completed and update invoice."""
        self.status = 'completed'
        self.processed_date = timezone.now()
        self.save()
        
        # Update invoice paid amount
        self.invoice.paid_amount += self.amount
        self.invoice.balance_amount = self.invoice.total_amount - self.invoice.paid_amount
        
        # Update invoice status
        if self.invoice.balance_amount <= 0:
            self.invoice.status = 'paid'
            self.invoice.paid_date = timezone.now()
        
        self.invoice.save()


class FinancialAid(models.Model):
    """
    Scholarships and loans for students.
    """
    AID_TYPES = [
        ('scholarship', 'Scholarship'),
        ('loan', 'Loan'),
        ('grant', 'Grant'),
        ('bursary', 'Bursary'),
        ('work_study', 'Work Study'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated financial aid identifier (6 characters)")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='financial_aids')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='financial_aids')
    
    # Aid Details
    aid_type = models.CharField(max_length=20, choices=AID_TYPES)
    aid_name = models.CharField(max_length=200, help_text="Name of the scholarship/loan")
    description = models.TextField(blank=True, null=True)
    
    # Financial Information
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    disbursed_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    remaining_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Terms and Conditions
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                      validators=[MinValueValidator(0), MaxValueValidator(100)])
    repayment_period = models.IntegerField(null=True, blank=True, help_text="Repayment period in months")
    grace_period = models.IntegerField(default=0, help_text="Grace period in months")
    
    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    application_date = models.DateTimeField(default=timezone.now)
    approval_date = models.DateTimeField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Additional Information
    terms_conditions = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='approved_financial_aids')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Financial Aid"
        verbose_name_plural = "Financial Aids"

    def __str__(self):
        return f"{self.aid_name} - {self.student.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.aid_name} {self.student.user.first_name} {self.student.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(FinancialAid, criteria_data)
        
        # Calculate remaining amount
        self.remaining_amount = self.total_amount - self.disbursed_amount
        
        super().save(*args, **kwargs)

    def approve(self, approved_by_user):
        """Approve the financial aid."""
        self.status = 'approved'
        self.approval_date = timezone.now()
        self.approved_by = approved_by_user
        self.save()

    def disburse_amount(self, amount):
        """Disburse a portion of the financial aid."""
        if amount <= self.remaining_amount:
            self.disbursed_amount += amount
            self.remaining_amount -= amount
            self.save()
            return True
        return False


class PaymentPlan(models.Model):
    """
    Installment payment plans for students.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('defaulted', 'Defaulted'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated payment plan identifier (6 characters)")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payment_plans')
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payment_plans')
    
    # Plan Details
    plan_name = models.CharField(max_length=200, help_text="Name of the payment plan")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    number_of_installments = models.IntegerField(validators=[MinValueValidator(1)])
    installment_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Additional Information
    description = models.TextField(blank=True, null=True)
    terms_conditions = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='created_payment_plans')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Payment Plan"
        verbose_name_plural = "Payment Plans"

    def __str__(self):
        return f"{self.plan_name} - {self.student.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.plan_name} {self.student.user.first_name} {self.student.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.student.university.code
            }
            self.uni_id = generate_uni_id(PaymentPlan, criteria_data)
        
        super().save(*args, **kwargs)

    def get_installments(self):
        """Get all installments for this payment plan."""
        return self.installments.all()

    def get_paid_installments(self):
        """Get paid installments."""
        return self.installments.filter(status='paid')

    def get_pending_installments(self):
        """Get pending installments."""
        return self.installments.filter(status='pending')

    def get_overdue_installments(self):
        """Get overdue installments."""
        return self.installments.filter(status='overdue')

    def calculate_progress(self):
        """Calculate payment plan progress percentage."""
        total_installments = self.installments.count()
        if total_installments == 0:
            return 0
        paid_installments = self.get_paid_installments().count()
        return (paid_installments / total_installments) * 100


class PaymentPlanInstallment(models.Model):
    """
    Individual installments in a payment plan.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('waived', 'Waived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_plan = models.ForeignKey(PaymentPlan, on_delete=models.CASCADE, related_name='installments')
    
    # Installment Details
    installment_number = models.IntegerField(validators=[MinValueValidator(1)])
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Payment Information
    paid_date = models.DateTimeField(null=True, blank=True)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='installment_payments')
    
    # Additional Information
    notes = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['installment_number']
        unique_together = ['payment_plan', 'installment_number']
        verbose_name = "Payment Plan Installment"
        verbose_name_plural = "Payment Plan Installments"

    def __str__(self):
        return f"Installment {self.installment_number} - {self.payment_plan.plan_name}"

    def is_overdue(self):
        """Check if installment is overdue."""
        return self.due_date < timezone.now().date() and self.status == 'pending'

    def get_days_overdue(self):
        """Get number of days overdue."""
        if not self.is_overdue():
            return 0
        return (timezone.now().date() - self.due_date).days

    def mark_paid(self, payment):
        """Mark installment as paid."""
        self.status = 'paid'
        self.paid_date = timezone.now()
        self.paid_amount = self.amount
        self.payment = payment
        self.save()


class Refund(models.Model):
    """
    Refund processing for payments.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('processed', 'Processed'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    
    REFUND_TYPES = [
        ('full', 'Full Refund'),
        ('partial', 'Partial Refund'),
        ('fee_adjustment', 'Fee Adjustment'),
        ('overpayment', 'Overpayment'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated refund identifier (6 characters)")
    refund_number = models.CharField(max_length=50, unique=True, blank=True,
                                   help_text="Human-readable refund number")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='refunds')
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    
    # Refund Details
    refund_type = models.CharField(max_length=20, choices=REFUND_TYPES)
    requested_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    processed_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Reasons and Information
    reason = models.TextField(help_text="Reason for refund request")
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    # Processing Information
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='requested_refunds')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='approved_refunds')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='processed_refunds')
    
    # Dates
    request_date = models.DateTimeField(default=timezone.now)
    approval_date = models.DateTimeField(null=True, blank=True)
    processing_date = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Refund"
        verbose_name_plural = "Refunds"

    def __str__(self):
        return f"Refund {self.refund_number} - {self.student.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"Refund {self.student.user.first_name} {self.student.user.last_name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.student.university.code
            }
            self.uni_id = generate_uni_id(Refund, criteria_data)
        
        if not self.refund_number:
            self.refund_number = self.generate_refund_number()
        
        super().save(*args, **kwargs)

    def generate_refund_number(self):
        """Generate a unique refund number."""
        year = timezone.now().year
        month = timezone.now().month
        prefix = f"REF-{self.student.university.code}-{year}{month:02d}"
        
        # Count existing refunds with same prefix
        existing_count = Refund.objects.filter(
            refund_number__startswith=prefix
        ).count()
        
        refund_number = f"{prefix}-{existing_count + 1:04d}"
        
        # Ensure uniqueness
        counter = 1
        original_number = refund_number
        while Refund.objects.filter(refund_number=refund_number).exists():
            refund_number = f"{original_number[:-4]}{counter:04d}"
            counter += 1
        
        return refund_number

    def approve(self, approved_by_user, approved_amount=None):
        """Approve the refund request."""
        self.status = 'approved'
        self.approval_date = timezone.now()
        self.approved_by = approved_by_user
        if approved_amount:
            self.approved_amount = approved_amount
        else:
            self.approved_amount = self.requested_amount
        self.save()

    def process(self, processed_by_user):
        """Process the refund."""
        self.status = 'processed'
        self.processing_date = timezone.now()
        self.processed_by = processed_by_user
        self.processed_amount = self.approved_amount
        self.save()

    def complete(self):
        """Mark refund as completed."""
        self.status = 'completed'
        self.completion_date = timezone.now()
        self.save()


class FinancialReport(models.Model):
    """
    Financial reporting and analytics.
    """
    REPORT_TYPES = [
        ('revenue', 'Revenue Report'),
        ('expenses', 'Expenses Report'),
        ('student_fees', 'Student Fees Report'),
        ('payment_summary', 'Payment Summary Report'),
        ('outstanding_fees', 'Outstanding Fees Report'),
        ('financial_aid', 'Financial Aid Report'),
        ('refund_summary', 'Refund Summary Report'),
        ('custom', 'Custom Report'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uni_id = models.CharField(max_length=6, unique=True, blank=True,
                             help_text="Auto-generated report identifier (6 characters)")
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='financial_reports')
    
    # Report Details
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    report_name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    
    # Date Range
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Report Data (JSON field for flexibility)
    report_data = models.JSONField(default=dict, blank=True)
    
    # File Information
    file_path = models.CharField(max_length=500, blank=True, null=True)
    file_size = models.IntegerField(null=True, blank=True)
    
    # Status and Information
    is_generated = models.BooleanField(default=False)
    generated_at = models.DateTimeField(null=True, blank=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='generated_reports')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Financial Report"
        verbose_name_plural = "Financial Reports"

    def __str__(self):
        return f"{self.report_name} - {self.university.name}"

    def save(self, *args, **kwargs):
        if not self.uni_id:
            from core.models import generate_uni_id
            criteria_data = {
                'name': f"{self.report_name} {self.university.name}",
                'date_joined': self.created_at or timezone.now(),
                'university_code': self.university.code
            }
            self.uni_id = generate_uni_id(FinancialReport, criteria_data)
        super().save(*args, **kwargs)

    def generate_report(self, generated_by_user):
        """Generate the financial report."""
        # This would contain the actual report generation logic
        # For now, we'll just mark it as generated
        self.is_generated = True
        self.generated_at = timezone.now()
        self.generated_by = generated_by_user
        self.save()

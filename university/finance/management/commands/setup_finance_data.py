"""
Management command to set up sample financial data.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from core.models import University, User
from admissions.models import Program, Student
from finance.models import (
    FeeStructure, Invoice, InvoiceItem, Payment, FinancialAid,
    PaymentPlan, PaymentPlanInstallment, Refund
)


class Command(BaseCommand):
    help = 'Set up sample financial data for the system'

    def handle(self, *args, **options):
        self.stdout.write('Setting up financial data...')
        
        # Get or create sample data
        university = University.objects.first()
        if not university:
            self.stdout.write(self.style.ERROR('No university found. Please run setup_system first.'))
            return
        
        # Create fee structures
        self.create_fee_structures(university)
        
        # Create sample invoices and payments
        self.create_sample_invoices_and_payments(university)
        
        # Create financial aid
        self.create_financial_aid(university)
        
        # Create payment plans
        self.create_payment_plans(university)
        
        self.stdout.write(self.style.SUCCESS('Financial data setup completed successfully!'))

    def create_fee_structures(self, university):
        """Create sample fee structures."""
        self.stdout.write('Creating fee structures...')
        
        programs = Program.objects.filter(university=university)
        if not programs.exists():
            self.stdout.write(self.style.WARNING('No programs found. Skipping fee structures.'))
            return
        
        academic_year = '2024/2025'
        
        for program in programs:
            # Tuition fee
            FeeStructure.objects.get_or_create(
                university=university,
                program=program,
                academic_year=academic_year,
                fee_type='tuition',
                defaults={
                    'fee_name': f'{program.name} Tuition Fee',
                    'amount': Decimal('2500000.00'),  # 2.5M UGX
                    'currency': 'UGX',
                    'payment_frequency': 'per_semester',
                    'due_date': timezone.now().date() + timezone.timedelta(days=30),
                    'late_fee_percentage': Decimal('5.00'),
                    'is_mandatory': True,
                    'description': f'Tuition fee for {program.name} program'
                }
            )
            
            # Registration fee
            FeeStructure.objects.get_or_create(
                university=university,
                program=program,
                academic_year=academic_year,
                fee_type='registration',
                defaults={
                    'fee_name': f'{program.name} Registration Fee',
                    'amount': Decimal('150000.00'),  # 150K UGX
                    'currency': 'UGX',
                    'payment_frequency': 'per_year',
                    'due_date': timezone.now().date() + timezone.timedelta(days=15),
                    'late_fee_amount': Decimal('10000.00'),
                    'is_mandatory': True,
                    'description': f'Registration fee for {program.name} program'
                }
            )
            
            # Library fee
            FeeStructure.objects.get_or_create(
                university=university,
                program=program,
                academic_year=academic_year,
                fee_type='library',
                defaults={
                    'fee_name': f'{program.name} Library Fee',
                    'amount': Decimal('50000.00'),  # 50K UGX
                    'currency': 'UGX',
                    'payment_frequency': 'per_semester',
                    'due_date': timezone.now().date() + timezone.timedelta(days=20),
                    'is_mandatory': True,
                    'description': f'Library access fee for {program.name} program'
                }
            )
            
            # Laboratory fee (for science programs)
            if 'science' in program.name.lower() or 'engineering' in program.name.lower():
                FeeStructure.objects.get_or_create(
                    university=university,
                    program=program,
                    academic_year=academic_year,
                    fee_type='laboratory',
                    defaults={
                        'fee_name': f'{program.name} Laboratory Fee',
                        'amount': Decimal('200000.00'),  # 200K UGX
                        'currency': 'UGX',
                        'payment_frequency': 'per_semester',
                        'due_date': timezone.now().date() + timezone.timedelta(days=25),
                        'is_mandatory': True,
                        'description': f'Laboratory fee for {program.name} program'
                    }
                )

    def create_sample_invoices_and_payments(self, university):
        """Create sample invoices and payments."""
        self.stdout.write('Creating sample invoices and payments...')
        
        students = Student.objects.filter(university=university)
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found. Skipping invoices.'))
            return
        
        for student in students[:3]:  # Create for first 3 students
            # Create invoice
            invoice = Invoice.objects.create(
                student=student,
                university=university,
                academic_year='2024/2025',
                semester='Semester 1',
                due_date=timezone.now().date() + timezone.timedelta(days=30),
                description=f'Tuition and fees for {student.program.name} - Semester 1',
                status='sent'
            )
            
            # Add invoice items
            fee_structures = FeeStructure.objects.filter(
                university=university,
                program=student.program,
                academic_year='2024/2025'
            )
            
            for fee_structure in fee_structures:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    fee_structure=fee_structure,
                    description=fee_structure.fee_name,
                    quantity=1,
                    unit_price=fee_structure.amount,
                    total_price=fee_structure.amount
                )
            
            # Calculate totals
            total_amount = sum(item.total_price for item in invoice.items.all())
            invoice.subtotal = total_amount
            invoice.total_amount = total_amount
            invoice.balance_amount = total_amount
            invoice.save()
            
            # Create payment for some invoices
            if student.id % 2 == 0:  # Every other student
                payment = Payment.objects.create(
                    invoice=invoice,
                    student=student,
                    amount=total_amount,
                    payment_method='bank_transfer',
                    status='completed',
                    transaction_id=f'TXN{student.student_id}001',
                    reference_number=f'REF{student.student_id}001',
                    receipt_number=f'RCP{student.student_id}001',
                    processed_by=User.objects.filter(is_staff=True).first()
                )
                
                # Update invoice
                invoice.paid_amount = total_amount
                invoice.balance_amount = 0
                invoice.status = 'paid'
                invoice.paid_date = timezone.now()
                invoice.save()

    def create_financial_aid(self, university):
        """Create sample financial aid."""
        self.stdout.write('Creating financial aid...')
        
        students = Student.objects.filter(university=university)
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found. Skipping financial aid.'))
            return
        
        # Create scholarships for some students
        for student in students[:2]:  # First 2 students
            FinancialAid.objects.create(
                student=student,
                university=university,
                aid_type='scholarship',
                aid_name=f'Merit Scholarship - {student.program.name}',
                description=f'Merit-based scholarship for outstanding academic performance',
                total_amount=Decimal('500000.00'),  # 500K UGX
                interest_rate=Decimal('0.00'),
                status='approved',
                application_date=timezone.now() - timezone.timedelta(days=30),
                approval_date=timezone.now() - timezone.timedelta(days=15),
                start_date=timezone.now().date(),
                end_date=timezone.now().date() + timezone.timedelta(days=365),
                terms_conditions='Scholarship covers 20% of tuition fees for one academic year',
                approved_by=User.objects.filter(is_staff=True).first()
            )
        
        # Create loan for one student
        if students.count() >= 3:
            student = students[2]
            FinancialAid.objects.create(
                student=student,
                university=university,
                aid_type='loan',
                aid_name=f'Student Loan - {student.program.name}',
                description=f'Low-interest student loan for tuition fees',
                total_amount=Decimal('1000000.00'),  # 1M UGX
                interest_rate=Decimal('8.00'),
                repayment_period=24,  # 24 months
                grace_period=6,  # 6 months grace period
                status='approved',
                application_date=timezone.now() - timezone.timedelta(days=20),
                approval_date=timezone.now() - timezone.timedelta(days=10),
                start_date=timezone.now().date(),
                end_date=timezone.now().date() + timezone.timedelta(days=730),
                terms_conditions='Loan must be repaid within 24 months after graduation',
                approved_by=User.objects.filter(is_staff=True).first()
            )

    def create_payment_plans(self, university):
        """Create sample payment plans."""
        self.stdout.write('Creating payment plans...')
        
        students = Student.objects.filter(university=university)
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found. Skipping payment plans.'))
            return
        
        # Create payment plan for one student
        student = students[0]
        invoice = Invoice.objects.filter(student=student, status='sent').first()
        
        if invoice:
            payment_plan = PaymentPlan.objects.create(
                student=student,
                invoice=invoice,
                plan_name=f'Installment Plan - {student.program.name}',
                total_amount=invoice.total_amount,
                number_of_installments=4,
                installment_amount=invoice.total_amount / 4,
                start_date=timezone.now().date(),
                end_date=timezone.now().date() + timezone.timedelta(days=120),
                description='Quarterly installment plan for tuition fees',
                terms_conditions='Payments due every 30 days',
                created_by=User.objects.filter(is_staff=True).first()
            )
            
            # Create installments
            for i in range(4):
                due_date = timezone.now().date() + timezone.timedelta(days=30 * (i + 1))
                PaymentPlanInstallment.objects.create(
                    payment_plan=payment_plan,
                    installment_number=i + 1,
                    amount=payment_plan.installment_amount,
                    due_date=due_date,
                    status='pending'
                )
            
            # Mark first installment as paid
            first_installment = payment_plan.installments.first()
            if first_installment:
                payment = Payment.objects.create(
                    invoice=invoice,
                    student=student,
                    amount=first_installment.amount,
                    payment_method='mobile_money',
                    status='completed',
                    transaction_id=f'TXN{student.student_id}002',
                    reference_number=f'REF{student.student_id}002',
                    receipt_number=f'RCP{student.student_id}002',
                    processed_by=User.objects.filter(is_staff=True).first()
                )
                
                first_installment.mark_paid(payment)

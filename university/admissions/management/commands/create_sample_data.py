"""
Simple management command to create sample data for dashboard testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random

from core.models import University, Account
from admissions.models import Application, Student, Program, Intake, ProgramIntake, IntakeAdmission
from finance.models import Invoice, Payment

User = get_user_model()


class Command(BaseCommand):
    help = 'Create simple sample data for dashboard testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating simple sample data...')
        
        # Get university
        university = University.objects.first()
        if not university:
            self.stdout.write(self.style.ERROR('No university found. Please create a university first.'))
            return
        
        # Get programs and intakes
        programs = list(Program.objects.filter(university=university))
        intakes = list(Intake.objects.filter(university=university))
        
        if not programs or not intakes:
            self.stdout.write(self.style.ERROR('No programs or intakes found.'))
            return
        
        # Create program intakes if they don't exist
        program_intakes = []
        for program in programs:
            for intake in intakes:
                prog_intake, created = ProgramIntake.objects.get_or_create(
                    program=program,
                    intake=intake,
                    defaults={
                        'max_capacity': 100,
                        'current_enrollment': 0,
                        'application_fee': 50000,
                        'tuition_fee': 1000000,
                        'is_active': True,
                        'is_accepting_applications': True
                    }
                )
                program_intakes.append(prog_intake)
        
        # Create 50 applications
        applications = []
        for i in range(50):
            first_name = f"Student{i+1}"
            last_name = "Test"
            program = random.choice(programs)
            intake = random.choice(intakes)
            
            # Create user
            user = User.objects.create_user(
                email=f"student{i+1}@example.com",
                first_name=first_name,
                last_name=last_name,
                uni_id=f"S{i+1:04d}",
                password='password123'
            )
            
            # Create application
            application = Application.objects.create(
                application_number=f"APP{i+1:05d}",
                user=user,
                university=university,
                program=program,
                intake=intake,
                first_name=first_name,
                last_name=last_name,
                email=f"student{i+1}@example.com",
                phone_number=f"+256{700000000 + i}",
                date_of_birth=timezone.now().date() - timedelta(days=random.randint(6570, 10950)),
                gender=random.choice(['male', 'female']),
                nationality='Ugandan',
                national_id=f"{random.randint(100000000, 999999999)}",
                address="Test Address",
                city='Kampala',
                country='Uganda',
                preferred_program=program,
                status=random.choice(['submitted', 'under_review', 'accepted', 'rejected']),
                application_fee_paid=True,
                created_at=timezone.now() - timedelta(days=random.randint(0, 90))
            )
            applications.append(application)
        
        # Create 20 students from accepted applications
        accepted_applications = [app for app in applications if app.status == 'accepted']
        students = []
        
        for i, application in enumerate(accepted_applications[:20]):
            # Create account
            account, created = Account.objects.get_or_create(
                user=application.user,
                university=university,
                defaults={
                    'uni_id': f"A{i+1:04d}",
                    'account_type': 'student',
                    'status': 'active'
                }
            )
            
            # Create student
            student = Student.objects.create(
                user=application.user,
                university=university,
                student_id=f"STU{i+1:04d}",
                status='active',
                enrollment_date=application.created_at + timedelta(days=30)
            )
            students.append(student)
            
            # Create intake admission
            program_intake = next((pi for pi in program_intakes 
                                 if pi.program == application.program and pi.intake == application.intake), None)
            if program_intake:
                IntakeAdmission.objects.create(
                    user=application.user,
                    program_intake=program_intake,
                    admission_status='enrolled',
                    admission_date=application.created_at + timedelta(days=30),
                    enrollment_date=application.created_at + timedelta(days=30)
                )
        
        # Create some invoices and payments
        invoices = []
        for i, student in enumerate(students[:10]):
            invoice = Invoice.objects.create(
                student=student,
                university=university,
                invoice_number=f"INV{i+1:05d}",
                total_amount=random.randint(100000, 500000),
                status=random.choice(['paid', 'pending']),
                due_date=timezone.now() + timedelta(days=30),
                created_date=timezone.now() - timedelta(days=random.randint(1, 30))
            )
            invoices.append(invoice)
            
            # Create payment if invoice is paid
            if invoice.status == 'paid':
                Payment.objects.create(
                    invoice=invoice,
                    student=student,
                    amount=invoice.total_amount,
                    payment_method='bank_transfer',
                    payment_date=invoice.created_date + timedelta(days=random.randint(1, 10)),
                    reference_number=f"PAY{i+1:05d}"
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created:\n'
                f'- {len(applications)} applications\n'
                f'- {len(students)} students\n'
                f'- {len(invoices)} invoices\n'
                f'- {len(Payment.objects.all())} payments'
            )
        )

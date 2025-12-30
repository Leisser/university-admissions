"""
Management command to populate sample data for dashboard testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta, datetime
import random

from core.models import University, Account
from admissions.models import (
    Application, Student, Program, Intake, ProgramIntake,
    IntakeAdmission, ApplicationDocument, ApplicationReview
)
from finance.models import Invoice, Payment, FeeType, FeeStructure

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate sample data for dashboard testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data for dashboard...')
        
        # Get or create university
        university, created = University.objects.get_or_create(
            name="Uganda Technology And Management University(Bugolobi Campus)",
            defaults={
                'code': 'UTAMU',
                'address': 'Bugolobi, Kampala',
                'phone': '+256 123 456 789',
                'email': 'info@utamu.ac.ug',
                'website': 'https://utamu.ac.ug'
            }
        )
        
        # Get existing programs or create new ones
        programs = list(Program.objects.filter(university=university))
        
        if not programs:
            # Create programs only if none exist
            programs_data = [
                {'name': 'Bachelor of Computer Science', 'code': 'BCS', 'degree_type': 'bachelor'},
                {'name': 'Bachelor of Business Administration', 'code': 'BBA', 'degree_type': 'bachelor'},
                {'name': 'Master of Information Technology', 'code': 'MIT', 'degree_type': 'master'},
                {'name': 'Bachelor of Engineering', 'code': 'BEng', 'degree_type': 'bachelor'},
                {'name': 'Master of Business Administration', 'code': 'MBA', 'degree_type': 'master'},
            ]
            
            for prog_data in programs_data:
                program = Program.objects.create(
                    name=prog_data['name'],
                    university=university,
                    code=prog_data['code'],
                    degree_type=prog_data['degree_type'],
                    duration_years=3 if prog_data['degree_type'] == 'bachelor' else 2,
                    is_active=True
                )
                programs.append(program)
        
        # Get existing intakes or create new ones
        intakes = list(Intake.objects.filter(university=university))
        
        if not intakes:
            # Create intakes only if none exist
            intakes_data = [
                {'name': 'January 2024', 'year': 2024, 'semester': 'january'},
                {'name': 'September 2024', 'year': 2024, 'semester': 'september'},
                {'name': 'January 2025', 'year': 2025, 'semester': 'january'},
            ]
            
            for intake_data in intakes_data:
                intake = Intake.objects.create(
                    name=intake_data['name'],
                    university=university,
                    year=intake_data['year'],
                    semester=intake_data['semester'],
                    start_date=datetime(intake_data['year'], 1 if intake_data['semester'] == 'january' else 9, 1),
                    end_date=datetime(intake_data['year'], 12, 31),
                    is_active=True
                )
                intakes.append(intake)
        
        # Create program intakes
        program_intakes = []
        for program in programs:
            for intake in intakes:
                prog_intake, created = ProgramIntake.objects.get_or_create(
                    program=program,
                    intake=intake,
                    defaults={
                        'max_capacity': random.randint(50, 200),
                        'current_enrollment': 0,
                        'application_fee': random.randint(50000, 150000),
                        'tuition_fee': random.randint(500000, 2000000),
                        'is_active': True,
                        'is_accepting_applications': True
                    }
                )
                program_intakes.append(prog_intake)
        
        # Create sample applications
        application_statuses = ['draft', 'submitted', 'under_review', 'accepted', 'rejected']
        first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Mary', 'James', 'Emily', 'Robert', 'Lisa']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
        
        applications = []
        for i in range(150):  # Create 150 applications
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            program = random.choice(programs)
            intake = random.choice(intakes)
            
            # Create user for application
            user = User.objects.create_user(
                email=f"{first_name.lower()}.{last_name.lower()}.{i+1}@example.com",
                first_name=first_name,
                last_name=last_name,
                uni_id=f"APP{i+1:03d}",
                password='password123'
            )
            
            # Create dates over the last 6 months
            created_date = timezone.now() - timedelta(days=random.randint(0, 180))
            
            application = Application.objects.create(
                application_number=f"APP{10000 + i}",
                user=user,
                university=university,
                program=program,
                intake=intake,
                first_name=first_name,
                last_name=last_name,
                email=f"{first_name.lower()}.{last_name.lower()}.{i+1}@example.com",
                phone_number=f"+256{random.randint(700000000, 799999999)}",
                date_of_birth=timezone.now().date() - timedelta(days=random.randint(6570, 10950)),  # 18-30 years old
                gender=random.choice(['male', 'female']),
                nationality='Ugandan',
                national_id=f"{random.randint(100000000, 999999999)}",
                address=f"{random.randint(1, 999)} Main Street",
                city='Kampala',
                state='Central Region',
                country='Uganda',
                postal_code=f"{random.randint(10000, 99999)}",
                preferred_program=program,
                status=random.choice(application_statuses),
                submission_date=created_date if random.choice(application_statuses) != 'draft' else None,
                application_fee_paid=random.choice([True, False]),
                created_at=created_date,
                updated_at=created_date
            )
            applications.append(application)
        
        # Create sample students from accepted applications
        accepted_applications = [app for app in applications if app.status == 'accepted']
        students = []
        
        for i, application in enumerate(accepted_applications[:50]):  # Create 50 students
            # Use the existing user from the application
            user = application.user
            
            # Create account for student if it doesn't exist
            account, created = Account.objects.get_or_create(
                user=user,
                university=university,
                defaults={'is_active': True}
            )
            
            # Create student record
            student = Student.objects.create(
                user=user,
                university=university,
                student_id=f"STU{1000 + i}",
                status='active',
                enrollment_date=application.created_at + timedelta(days=30)
            )
            students.append(student)
            
            # Find the corresponding program intake
            program_intake = None
            for pi in program_intakes:
                if pi.program == application.program and pi.intake == application.intake:
                    program_intake = pi
                    break
            
            if program_intake:
                # Create intake admission
                IntakeAdmission.objects.create(
                    user=user,
                    program_intake=program_intake,
                    admission_status='enrolled',
                    admission_date=application.created_at + timedelta(days=30),
                    enrollment_date=application.created_at + timedelta(days=30)
                )
        
        # Create sample invoices and payments
        fee_types = []
        fee_type_names = ['Tuition', 'Registration', 'Library', 'Laboratory', 'Examination']
        
        for name in fee_type_names:
            fee_type, created = FeeType.objects.get_or_create(
                name=name,
                university=university,
                defaults={'description': f'{name} fee'}
            )
            fee_types.append(fee_type)
        
        # Create fee structures
        for program in programs:
            for fee_type in fee_types:
                FeeStructure.objects.get_or_create(
                    program=program,
                    fee_type=fee_type,
                    university=university,
                    defaults={
                        'amount': random.randint(100000, 500000),  # UGX
                        'is_active': True
                    }
                )
        
        # Create sample invoices
        invoices = []
        for student in students[:30]:  # Create invoices for first 30 students
            for fee_type in fee_types[:3]:  # Create 3 invoices per student
                invoice = Invoice.objects.create(
                    student=student,
                    university=university,
                    invoice_number=f"INV{random.randint(10000, 99999)}",
                    total_amount=random.randint(100000, 500000),
                    status='paid' if random.choice([True, False]) else 'pending',
                    due_date=timezone.now() + timedelta(days=30),
                    created_date=timezone.now() - timedelta(days=random.randint(1, 90))
                )
                invoices.append(invoice)
                
                # Create payment if invoice is paid
                if invoice.status == 'paid':
                    Payment.objects.create(
                        invoice=invoice,
                        student=student,
                        amount=invoice.total_amount,
                        payment_method='bank_transfer',
                        payment_date=invoice.created_date + timedelta(days=random.randint(1, 30)),
                        reference_number=f"PAY{random.randint(10000, 99999)}"
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created:\n'
                f'- {len(programs)} programs\n'
                f'- {len(intakes)} intakes\n'
                f'- {len(program_intakes)} program intakes\n'
                f'- {len(applications)} applications\n'
                f'- {len(students)} students\n'
                f'- {len(invoices)} invoices\n'
                f'- {len(fee_types)} fee types\n'
                f'- {len(FeeStructure.objects.filter(university=university))} fee structures'
            )
        )

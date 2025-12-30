"""
Simple management command to create basic sample data for dashboard testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random

from core.models import University
from admissions.models import Application, Student, Program, Intake
from finance.models import Invoice

User = get_user_model()


class Command(BaseCommand):
    help = 'Create basic sample data for dashboard testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating basic sample data...')
        
        # Get university
        university = University.objects.first()
        if not university:
            self.stdout.write(self.style.ERROR('No university found.'))
            return
        
        # Get programs and intakes
        programs = list(Program.objects.filter(university=university))
        intakes = list(Intake.objects.filter(university=university))
        
        if not programs or not intakes:
            self.stdout.write(self.style.ERROR('No programs or intakes found.'))
            return
        
        # Create 30 applications
        applications = []
        for i in range(30):
            program = random.choice(programs)
            intake = random.choice(intakes)
            
            # Create user
            user = User.objects.create_user(
                email=f"app{i+1}@example.com",
                first_name=f"Student{i+1}",
                last_name="Test",
                uni_id=f"A{i+1:04d}",
                password='password123'
            )
            
            # Create application
            application = Application.objects.create(
                application_number=f"APP{i+1:05d}",
                user=user,
                university=university,
                program=program,
                intake=intake,
                first_name=f"Student{i+1}",
                last_name="Test",
                email=f"app{i+1}@example.com",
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
        
        # Create 15 students (simplified)
        students = []
        accepted_applications = [app for app in applications if app.status == 'accepted'][:15]
        
        for i, application in enumerate(accepted_applications):
            # Create student with minimal fields
            student = Student.objects.create(
                user=application.user,
                university=university,
                uni_id=f"S{i+1:03d}",
                student_id=f"STU{i+1:04d}",
                admission_number=f"ADM{i+1:04d}",
                program=application.program,
                intake=application.intake,
                status='active',
                admission_date=application.created_at + timedelta(days=30),
                enrollment_date=application.created_at + timedelta(days=30),
                created_at=application.created_at + timedelta(days=30)
            )
            students.append(student)
        
        # Create 10 invoices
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
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created:\n'
                f'- {len(applications)} applications\n'
                f'- {len(students)} students\n'
                f'- {len(invoices)} invoices'
            )
        )

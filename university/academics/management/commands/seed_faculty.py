"""
Management command to seed faculty ranks and sample faculty members
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from academics.models import Faculty, FacultyRank, FacultyAppointment, Department, School
from core.models import University
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed faculty ranks and sample faculty members'

    def handle(self, *args, **options):
        # Get or use first university
        university = University.objects.first()
        if not university:
            self.stdout.write(self.style.ERROR('No university found. Please create a university first.'))
            return

        # Create faculty ranks if they don't exist
        self.stdout.write('Creating faculty ranks...')
        rank_data = [
            {'name': 'Instructor', 'rank_type': 'instructor', 'level': 10, 'requires_phd': False},
            {'name': 'Lecturer', 'rank_type': 'lecturer', 'level': 9, 'requires_phd': False},
            {'name': 'Assistant Professor', 'rank_type': 'assistant_professor', 'level': 8, 'requires_phd': True, 'is_tenure_track': True},
            {'name': 'Associate Professor', 'rank_type': 'associate_professor', 'level': 7, 'requires_phd': True, 'is_tenure_track': True},
            {'name': 'Professor', 'rank_type': 'professor', 'level': 6, 'requires_phd': True, 'requires_tenure': True},
            {'name': 'Distinguished Professor', 'rank_type': 'distinguished_professor', 'level': 5, 'requires_phd': True, 'requires_tenure': True},
            {'name': 'Professor Emeritus', 'rank_type': 'emeritus', 'level': 4, 'requires_phd': True},
            {'name': 'Adjunct Faculty', 'rank_type': 'adjunct', 'level': 11, 'requires_phd': False},
            {'name': 'Visiting Faculty', 'rank_type': 'visiting', 'level': 12, 'requires_phd': False},
        ]

        ranks = {}
        for rank_info in rank_data:
            rank, created = FacultyRank.objects.get_or_create(
                university=university,
                name=rank_info['name'],
                defaults=rank_info
            )
            ranks[rank_info['rank_type']] = rank
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created rank: {rank.name}'))

        # Get schools and departments
        schools = School.objects.filter(university=university, is_active=True)
        if not schools.exists():
            self.stdout.write(self.style.WARNING('No schools found. Please create schools and departments first.'))
            return

        departments = Department.objects.filter(school__in=schools, is_active=True)
        if not departments.exists():
            self.stdout.write(self.style.WARNING('No departments found. Please create departments first.'))
            return

        # Create sample faculty members
        self.stdout.write('Creating sample faculty members...')
        faculty_names = [
            {'first': 'John', 'last': 'Smith', 'email': 'john.smith@university.edu', 'rank': 'professor', 'degree': 'Ph.D.'},
            {'first': 'Jane', 'last': 'Doe', 'email': 'jane.doe@university.edu', 'rank': 'associate_professor', 'degree': 'Ph.D.'},
            {'first': 'Robert', 'last': 'Johnson', 'email': 'robert.johnson@university.edu', 'rank': 'assistant_professor', 'degree': 'Ph.D.'},
            {'first': 'Mary', 'last': 'Williams', 'email': 'mary.williams@university.edu', 'rank': 'lecturer', 'degree': 'M.Sc.'},
            {'first': 'David', 'last': 'Brown', 'email': 'david.brown@university.edu', 'rank': 'professor', 'degree': 'Ph.D.'},
            {'first': 'Sarah', 'last': 'Davis', 'email': 'sarah.davis@university.edu', 'rank': 'associate_professor', 'degree': 'Ph.D.'},
            {'first': 'Michael', 'last': 'Wilson', 'email': 'michael.wilson@university.edu', 'rank': 'assistant_professor', 'degree': 'Ph.D.'},
            {'first': 'Emily', 'last': 'Moore', 'email': 'emily.moore@university.edu', 'rank': 'instructor', 'degree': 'M.A.'},
        ]

        created_count = 0
        for fac_data in faculty_names:
            # Get or create user
            user, user_created = User.objects.get_or_create(
                email=fac_data['email'],
                defaults={
                    'first_name': fac_data['first'],
                    'last_name': fac_data['last'],
                }
            )
            
            if user_created:
                user.set_password('faculty123')
                user.save()

            # Check if faculty already exists
            if Faculty.objects.filter(user=user).exists():
                continue

            # Get a random department
            department = random.choice(list(departments))
            rank = ranks.get(fac_data['rank'], ranks['lecturer'])

            # Generate faculty ID
            existing_ids = set(Faculty.objects.values_list('faculty_id', flat=True))
            while True:
                faculty_id = f"FAC{random.randint(1000, 9999)}"
                if faculty_id not in existing_ids:
                    break

            # Create faculty member
            faculty = Faculty.objects.create(
                user=user,
                faculty_id=faculty_id,
                first_name=fac_data['first'],
                last_name=fac_data['last'],
                email=fac_data['email'],
                current_rank=rank,
                highest_degree=fac_data['degree'],
                employment_type='full_time',
                hire_date=date.today() - timedelta(days=random.randint(365, 3650)),
                is_tenured=rank.rank_type in ['professor', 'distinguished_professor', 'emeritus'],
                status='active',
                is_active=True
            )

            # Create appointment to department
            FacultyAppointment.objects.create(
                faculty=faculty,
                department=department,
                appointment_type='primary',
                percentage=100,
                start_date=faculty.hire_date,
                is_active=True
            )

            created_count += 1
            self.stdout.write(self.style.SUCCESS(f'Created faculty: {faculty.get_full_name()} ({faculty.faculty_id})'))

        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully created {created_count} faculty members!'))
        self.stdout.write(f'Total faculty in database: {Faculty.objects.count()}')



"""
Management command to set up automated application processing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta
from core.models import University
from admissions.models import (
    UniversitySeasonName, Intake, Program, ProgramIntake, ProgramRequirement
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Set up automated application processing with sample requirements'

    def handle(self, *args, **options):
        self.stdout.write('Setting up automated application processing...')
        
        # Create sample program requirements
        self.create_sample_requirements()
        
        # Create automation rules
        self.create_automation_rules()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully set up automated application processing!')
        )

    def create_sample_requirements(self):
        """Create sample program requirements for auto-processing."""
        self.stdout.write('Creating sample program requirements...')
        
        try:
            # Get or create sample data
            university = University.objects.first()
            season = UniversitySeasonName.objects.first()
            
            if not university or not season:
                self.stdout.write(
                    self.style.WARNING('No university or season found. Please run setup_admissions_data first.')
                )
                return
            
            # Get or create intake
            intake, created = Intake.objects.get_or_create(
                university=university,
                season_name=season,
                defaults={
                    'start_date': timezone.now().date() + timedelta(days=30),
                    'end_date': timezone.now().date() + timedelta(days=365),
                    'application_start_date': timezone.now(),
                    'application_end_date': timezone.now() + timedelta(days=60),
                    'status': 'open',
                    'is_active': True
                }
            )
            
            # Get or create programs
            programs_data = [
                {
                    'name': 'Bachelor of Computer Science',
                    'code': 'BCS',
                    'degree_type': 'bachelor',
                    'study_mode': 'full_time',
                    'duration_years': 3,
                    'description': 'A comprehensive computer science program',
                    'requirements': 'High school diploma with good grades in mathematics and science',
                    'tuition_fee': 2000000.00,
                    'application_fee': 50000.00
                },
                {
                    'name': 'Master of Business Administration',
                    'code': 'MBA',
                    'degree_type': 'master',
                    'study_mode': 'full_time',
                    'duration_years': 2,
                    'description': 'Advanced business administration program',
                    'requirements': 'Bachelor degree with minimum 2.5 GPA',
                    'tuition_fee': 3000000.00,
                    'application_fee': 75000.00
                },
                {
                    'name': 'Diploma in Information Technology',
                    'code': 'DIT',
                    'degree_type': 'diploma',
                    'study_mode': 'full_time',
                    'duration_years': 2,
                    'description': 'Practical IT skills program',
                    'requirements': 'O-Level certificate with passes in English and Mathematics',
                    'tuition_fee': 1500000.00,
                    'application_fee': 30000.00
                }
            ]
            
            for program_data in programs_data:
                program, created = Program.objects.get_or_create(
                    university=university,
                    code=program_data['code'],
                    defaults=program_data
                )
                
                if created:
                    self.stdout.write(f'  Created program: {program.name}')
                
                # Create program intake
                program_intake, created = ProgramIntake.objects.get_or_create(
                    program=program,
                    intake=intake,
                    defaults={
                        'max_capacity': 100,
                        'current_enrollment': 0,
                        'application_fee': program.application_fee,
                        'tuition_fee': program.tuition_fee,
                        'is_active': True,
                        'is_accepting_applications': True
                    }
                )
                
                if created:
                    self.stdout.write(f'  Created program intake: {program.name} - {intake}')
                
                # Create requirements for each program
                self.create_program_requirements(program_intake, program_data['code'])
        
        except Exception as e:
            self.stdout.write(f'  Error creating sample requirements: {str(e)}')

    def create_program_requirements(self, program_intake, program_code):
        """Create specific requirements for a program."""
        requirements_data = []
        
        if program_code == 'BCS':  # Bachelor of Computer Science
            requirements_data = [
                {
                    'title': 'Academic Qualification - High School',
                    'description': 'Must have completed high school with good grades in Mathematics and Science subjects',
                    'requirement_type': 'academic',
                    'priority_level': 'mandatory',
                    'minimum_percentage': 60.0,
                    'required_documents': ['transcript', 'certificate']
                },
                {
                    'title': 'Age Requirement',
                    'description': 'Must be between 17 and 25 years old at the time of application',
                    'requirement_type': 'age',
                    'priority_level': 'mandatory',
                    'minimum_age': 17,
                    'maximum_age': 25
                },
                {
                    'title': 'Document Requirements',
                    'description': 'Must submit all required academic documents',
                    'requirement_type': 'document',
                    'priority_level': 'mandatory',
                    'required_documents': ['transcript', 'certificate', 'passport', 'photo']
                }
            ]
        elif program_code == 'MBA':  # Master of Business Administration
            requirements_data = [
                {
                    'title': 'Academic Qualification - Bachelor Degree',
                    'description': 'Must have a bachelor degree with minimum 2.5 GPA',
                    'requirement_type': 'academic',
                    'priority_level': 'mandatory',
                    'minimum_gpa': 2.5,
                    'required_documents': ['transcript', 'certificate']
                },
                {
                    'title': 'Work Experience',
                    'description': 'Minimum 2 years of professional work experience',
                    'requirement_type': 'document',
                    'priority_level': 'mandatory',
                    'required_documents': ['transcript', 'certificate', 'passport', 'photo', 'recommendation']
                },
                {
                    'title': 'Age Requirement',
                    'description': 'Must be at least 22 years old',
                    'requirement_type': 'age',
                    'priority_level': 'mandatory',
                    'minimum_age': 22
                }
            ]
        elif program_code == 'DIT':  # Diploma in Information Technology
            requirements_data = [
                {
                    'title': 'Academic Qualification - O-Level',
                    'description': 'Must have O-Level certificate with passes in English and Mathematics',
                    'requirement_type': 'academic',
                    'priority_level': 'mandatory',
                    'minimum_percentage': 50.0,
                    'required_documents': ['transcript', 'certificate']
                },
                {
                    'title': 'Age Requirement',
                    'description': 'Must be at least 16 years old',
                    'requirement_type': 'age',
                    'priority_level': 'mandatory',
                    'minimum_age': 16
                },
                {
                    'title': 'Document Requirements',
                    'description': 'Must submit all required academic documents',
                    'requirement_type': 'document',
                    'priority_level': 'mandatory',
                    'required_documents': ['transcript', 'certificate', 'passport', 'photo']
                }
            ]
        
        for req_data in requirements_data:
            requirement, created = ProgramRequirement.objects.get_or_create(
                program_intake=program_intake,
                title=req_data['title'],
                defaults=req_data
            )
            
            if created:
                self.stdout.write(f'    Created requirement: {requirement.title}')

    def create_automation_rules(self):
        """Create automation rules for application processing."""
        self.stdout.write('Creating automation rules...')
        
        try:
            from admissions.models import ApplicationAutomation
            
            user = User.objects.first()
            if not user:
                self.stdout.write(
                    self.style.WARNING('No user found. Please create a user first.')
                )
                return
            
            automation_rules = [
                {
                    'name': 'Auto-accept qualified applications',
                    'description': 'Automatically accept applications that meet all program requirements',
                    'automation_type': 'status_change',
                    'trigger_condition': {
                        'event': 'application_submitted',
                        'conditions': {
                            'application_fee_paid': True,
                            'all_documents_uploaded': True,
                            'meets_academic_requirements': True,
                            'meets_age_requirements': True
                        }
                    },
                    'action_type': 'auto_accept',
                    'action_config': {
                        'status': 'accepted',
                        'send_notification': True,
                        'create_review_record': True
                    }
                },
                {
                    'name': 'Move incomplete applications to review',
                    'description': 'Move applications that do not meet auto-acceptance criteria to manual review',
                    'automation_type': 'status_change',
                    'trigger_condition': {
                        'event': 'application_submitted',
                        'conditions': {
                            'application_fee_paid': True,
                            'auto_acceptance_failed': True
                        }
                    },
                    'action_type': 'move_to_review',
                    'action_config': {
                        'status': 'under_review',
                        'send_notification': False
                    }
                }
            ]
            
            for rule_data in automation_rules:
                automation, created = ApplicationAutomation.objects.get_or_create(
                    name=rule_data['name'],
                    defaults={
                        **rule_data,
                        'created_by': user
                    }
                )
                
                if created:
                    self.stdout.write(f'  Created automation rule: {automation.name}')
        
        except Exception as e:
            self.stdout.write(f'  Error creating automation rules: {str(e)}')

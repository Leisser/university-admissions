"""
Management command to set up sample data for the admissions system.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta
from core.models import University
from .models import (
    UniversitySeasonName, Intake, Program, ProgramIntake,
    ApplicationEmailTemplate, ApplicationDeadline, ApplicationAnalytics,
    ApplicationDashboard, ApplicationAutomation, ApplicationIntegration
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Set up sample data for the admissions system'

    def handle(self, *args, **options):
        self.stdout.write('Setting up admissions sample data...')
        
        # Create sample email templates
        self.create_email_templates()
        
        # Create sample deadlines
        self.create_deadlines()
        
        # Create sample analytics data
        self.create_analytics_data()
        
        # Create sample dashboards
        self.create_dashboards()
        
        # Create sample automations
        self.create_automations()
        
        # Create sample integrations
        self.create_integrations()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully set up admissions sample data!')
        )

    def create_email_templates(self):
        """Create sample email templates."""
        self.stdout.write('Creating email templates...')
        
        templates = [
            {
                'name': 'Application Submitted Confirmation',
                'template_type': 'application_submitted',
                'subject_template': 'Application Submitted - {application_number}',
                'body_template': '''
                Dear {student_name},
                
                Your application {application_number} for {program_name} at {university_name} has been successfully submitted.
                
                We will review your application and notify you of the decision within 2-3 weeks.
                
                Best regards,
                Admissions Office
                ''',
                'variables': ['application_number', 'student_name', 'program_name', 'university_name']
            },
            {
                'name': 'Status Change Notification',
                'template_type': 'status_change',
                'subject_template': 'Application Status Update - {application_number}',
                'body_template': '''
                Dear {student_name},
                
                Your application {application_number} status has been updated from {old_status} to {new_status}.
                
                Program: {program_name}
                University: {university_name}
                
                Best regards,
                Admissions Office
                ''',
                'variables': ['application_number', 'student_name', 'old_status', 'new_status', 'program_name', 'university_name']
            },
            {
                'name': 'Deadline Reminder',
                'template_type': 'deadline_reminder',
                'subject_template': 'Deadline Reminder - {days_remaining} days remaining',
                'body_template': '''
                Dear {student_name},
                
                This is a reminder that you have {days_remaining} days remaining to complete your {deadline_type} for application {application_number}.
                
                Program: {program_name}
                
                Please ensure you submit all required documents before the deadline.
                
                Best regards,
                Admissions Office
                ''',
                'variables': ['student_name', 'days_remaining', 'deadline_type', 'application_number', 'program_name']
            },
            {
                'name': 'Document Request',
                'template_type': 'document_request',
                'subject_template': 'Additional Documents Required - {application_number}',
                'body_template': '''
                Dear {student_name},
                
                We require additional documents for your application {application_number}:
                
                Required Documents: {required_documents}
                
                Program: {program_name}
                
                Please upload these documents as soon as possible to avoid delays in processing.
                
                Best regards,
                Admissions Office
                ''',
                'variables': ['student_name', 'application_number', 'required_documents', 'program_name']
            },
            {
                'name': 'Acceptance Letter',
                'template_type': 'acceptance',
                'subject_template': 'Congratulations! You have been accepted - {application_number}',
                'body_template': '''
                Dear {student_name},
                
                Congratulations! We are pleased to inform you that your application {application_number} has been accepted for {program_name} at {university_name}.
                
                Next Steps:
                1. Pay the confirmation fee of 50,000 UGX
                2. Submit any remaining documents
                3. Complete the enrollment process
                
                We look forward to welcoming you to our university.
                
                Best regards,
                Admissions Office
                ''',
                'variables': ['student_name', 'application_number', 'program_name', 'university_name']
            }
        ]
        
        for template_data in templates:
            template, created = ApplicationEmailTemplate.objects.get_or_create(
                name=template_data['name'],
                defaults=template_data
            )
            if created:
                self.stdout.write(f'  Created template: {template.name}')

    def create_deadlines(self):
        """Create sample deadlines."""
        self.stdout.write('Creating deadlines...')
        
        # Get or create a sample intake
        try:
            season = UniversitySeasonName.objects.first()
            university = University.objects.first()
            
            if season and university:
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
                
                if created:
                    self.stdout.write(f'  Created intake: {intake}')
                
                # Create deadlines for this intake
                deadlines = [
                    {
                        'deadline_type': 'application',
                        'deadline_date': timezone.now() + timedelta(days=60),
                        'reminder_days': [7, 3, 1],
                        'description': 'Application submission deadline',
                        'instructions': 'Submit your complete application with all required documents'
                    },
                    {
                        'deadline_type': 'document',
                        'deadline_date': timezone.now() + timedelta(days=75),
                        'reminder_days': [7, 3],
                        'description': 'Document submission deadline',
                        'instructions': 'Submit all required supporting documents'
                    },
                    {
                        'deadline_type': 'payment',
                        'deadline_date': timezone.now() + timedelta(days=90),
                        'reminder_days': [14, 7, 3],
                        'description': 'Confirmation fee payment deadline',
                        'instructions': 'Pay the confirmation fee to secure your admission'
                    }
                ]
                
                for deadline_data in deadlines:
                    deadline, created = ApplicationDeadline.objects.get_or_create(
                        intake=intake,
                        deadline_type=deadline_data['deadline_type'],
                        defaults=deadline_data
                    )
                    if created:
                        self.stdout.write(f'  Created deadline: {deadline.get_deadline_type_display()}')
        
        except Exception as e:
            self.stdout.write(f'  Could not create deadlines: {str(e)}')

    def create_analytics_data(self):
        """Create sample analytics data."""
        self.stdout.write('Creating analytics data...')
        
        try:
            # Get sample intake and program
            intake = Intake.objects.first()
            program = Program.objects.first()
            
            if intake and program:
                # Create analytics for the last 30 days
                for i in range(30):
                    date = timezone.now().date() - timedelta(days=i)
                    
                    analytics, created = ApplicationAnalytics.objects.get_or_create(
                        intake=intake,
                        program=program,
                        date=date,
                        defaults={
                            'total_applications': 50 + i,
                            'submitted_applications': 45 + i,
                            'under_review': 20 + i,
                            'accepted': 15 + i,
                            'rejected': 10 + i,
                            'conversion_rate': 30.0,
                            'average_processing_time': 14,
                            'total_application_fees': 50000.00 * (45 + i),
                            'male_applications': 25 + i,
                            'female_applications': 20 + i,
                            'international_applications': 5
                        }
                    )
                    
                    if created and i < 5:  # Only show first 5
                        self.stdout.write(f'  Created analytics for {date}')
        
        except Exception as e:
            self.stdout.write(f'  Could not create analytics: {str(e)}')

    def create_dashboards(self):
        """Create sample dashboards."""
        self.stdout.write('Creating dashboards...')
        
        try:
            # Get a sample user
            user = User.objects.first()
            
            if user:
                dashboards = [
                    {
                        'dashboard_type': 'staff',
                        'name': 'Admissions Staff Dashboard',
                        'widgets': [
                            {'type': 'application_stats', 'position': {'x': 0, 'y': 0}},
                            {'type': 'recent_applications', 'position': {'x': 0, 'y': 1}},
                            {'type': 'deadline_alerts', 'position': {'x': 1, 'y': 0}}
                        ],
                        'filters': {'university': 'all', 'intake': 'current'},
                        'is_default': True
                    },
                    {
                        'dashboard_type': 'manager',
                        'name': 'Admissions Manager Dashboard',
                        'widgets': [
                            {'type': 'overview_stats', 'position': {'x': 0, 'y': 0}},
                            {'type': 'conversion_rates', 'position': {'x': 0, 'y': 1}},
                            {'type': 'program_breakdown', 'position': {'x': 1, 'y': 0}},
                            {'type': 'financial_summary', 'position': {'x': 1, 'y': 1}}
                        ],
                        'filters': {'university': 'all', 'intake': 'current'},
                        'is_default': True
                    }
                ]
                
                for dashboard_data in dashboards:
                    dashboard, created = ApplicationDashboard.objects.get_or_create(
                        user=user,
                        dashboard_type=dashboard_data['dashboard_type'],
                        defaults=dashboard_data
                    )
                    if created:
                        self.stdout.write(f'  Created dashboard: {dashboard.name}')
        
        except Exception as e:
            self.stdout.write(f'  Could not create dashboards: {str(e)}')

    def create_automations(self):
        """Create sample automations."""
        self.stdout.write('Creating automations...')
        
        try:
            user = User.objects.first()
            
            if user:
                automations = [
                    {
                        'name': 'Auto-send status change notifications',
                        'description': 'Automatically send email notifications when application status changes',
                        'automation_type': 'notification',
                        'trigger_condition': {'event': 'status_change', 'statuses': ['accepted', 'rejected', 'waitlisted']},
                        'action_type': 'send_email',
                        'action_config': {'template_type': 'status_change', 'delivery_method': 'email'}
                    },
                    {
                        'name': 'Deadline reminder automation',
                        'description': 'Send reminder emails before deadlines',
                        'automation_type': 'deadline_reminder',
                        'trigger_condition': {'event': 'deadline_approaching', 'days_before': [7, 3, 1]},
                        'action_type': 'send_reminder',
                        'action_config': {'template_type': 'deadline_reminder', 'delivery_method': 'email'}
                    },
                    {
                        'name': 'Document request automation',
                        'description': 'Request missing documents from applicants',
                        'automation_type': 'document_request',
                        'trigger_condition': {'event': 'document_missing', 'days_after_submission': 7},
                        'action_type': 'request_documents',
                        'action_config': {'template_type': 'document_request', 'delivery_method': 'email'}
                    }
                ]
                
                for automation_data in automations:
                    automation, created = ApplicationAutomation.objects.get_or_create(
                        name=automation_data['name'],
                        defaults={
                            **automation_data,
                            'created_by': user
                        }
                    )
                    if created:
                        self.stdout.write(f'  Created automation: {automation.name}')
        
        except Exception as e:
            self.stdout.write(f'  Could not create automations: {str(e)}')

    def create_integrations(self):
        """Create sample integrations."""
        self.stdout.write('Creating integrations...')
        
        try:
            user = User.objects.first()
            
            if user:
                integrations = [
                    {
                        'name': 'Student Information System Webhook',
                        'description': 'Send application data to student information system',
                        'integration_type': 'webhook',
                        'config': {
                            'url': 'https://sis.example.com/webhook/applications',
                            'secret': 'webhook_secret_key',
                            'events': ['application_created', 'status_changed', 'admission_confirmed']
                        },
                        'status': 'active'
                    },
                    {
                        'name': 'Email Service Integration',
                        'description': 'Integration with external email service provider',
                        'integration_type': 'api',
                        'config': {
                            'api_key': 'email_api_key',
                            'base_url': 'https://api.emailservice.com',
                            'templates': ['status_change', 'deadline_reminder', 'acceptance']
                        },
                        'status': 'active'
                    },
                    {
                        'name': 'Payment Gateway Integration',
                        'description': 'Integration with payment processing system',
                        'integration_type': 'api',
                        'config': {
                            'merchant_id': 'payment_merchant_id',
                            'api_key': 'payment_api_key',
                            'webhook_url': 'https://university.com/webhooks/payments'
                        },
                        'status': 'active'
                    }
                ]
                
                for integration_data in integrations:
                    integration, created = ApplicationIntegration.objects.get_or_create(
                        name=integration_data['name'],
                        defaults={
                            **integration_data,
                            'created_by': user
                        }
                    )
                    if created:
                        self.stdout.write(f'  Created integration: {integration.name}')
        
        except Exception as e:
            self.stdout.write(f'  Could not create integrations: {str(e)}')

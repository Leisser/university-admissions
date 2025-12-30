"""
Seed data for Phase 7: Data Migration & Integration
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from academics.models import (
    DataMigration,
    MigrationLog,
    DataValidation,
    IntegrationMapping,
    DataImport,
    ExternalSystem,
    SyncOperation,
)
from core.models import User


class Command(BaseCommand):
    help = 'Seed Phase 7: Data Migration & Integration data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 7 data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing Phase 7 data...')
            # Delete in reverse dependency order
            SyncOperation.objects.all().delete()
            MigrationLog.objects.all().delete()
            DataValidation.objects.all().delete()
            IntegrationMapping.objects.all().delete()
            DataImport.objects.all().delete()
            ExternalSystem.objects.all().delete()
            DataMigration.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Cleared existing data'))

        # Get users
        users = User.objects.all()[:3]
        if not users.exists():
            self.stdout.write(self.style.ERROR('No users found.'))
            return

        self.stdout.write('Creating Phase 7 data...')

        # 1. External Systems
        self.stdout.write('Creating external systems...')
        
        sis_system, created = ExternalSystem.objects.get_or_create(
            name='Legacy SIS',
            defaults={
                'system_type': 'sis',
                'description': 'Legacy Student Information System',
                'vendor': 'Campus Solutions Inc.',
                'version': '3.2.1',
                'base_url': 'https://legacy-sis.university.edu',
                'api_endpoint': '/api/v1',
                'auth_type': 'API Key',
                'is_active': True,
                'is_connected': True,
                'last_connection_test': timezone.now() - timedelta(hours=2),
                'auto_sync_enabled': True,
                'sync_frequency_minutes': 60,
                'last_sync_at': timezone.now() - timedelta(hours=1),
                'created_by': users[0],
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created external system: {sis_system}')

        lms_system, created = ExternalSystem.objects.get_or_create(
            name='Canvas LMS',
            defaults={
                'system_type': 'lms',
                'description': 'Canvas Learning Management System',
                'vendor': 'Instructure',
                'version': '2024.1',
                'base_url': 'https://canvas.university.edu',
                'api_endpoint': '/api/v1',
                'auth_type': 'OAuth2',
                'is_active': True,
                'is_connected': True,
                'last_connection_test': timezone.now() - timedelta(hours=1),
                'auto_sync_enabled': False,
                'sync_frequency_minutes': 120,
                'created_by': users[0],
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created external system: {lms_system}')

        # 2. Data Migrations
        self.stdout.write('Creating data migrations...')
        
        migration1, created = DataMigration.objects.get_or_create(
            name='Initial Student Data Migration',
            defaults={
                'migration_type': 'initial',
                'description': 'Migrate student data from legacy SIS',
                'source_system': 'Legacy SIS',
                'target_model': 'User',
                'status': 'completed',
                'started_at': timezone.now() - timedelta(days=7),
                'completed_at': timezone.now() - timedelta(days=7, hours=-2),
                'started_by': users[0],
                'total_records': 1500,
                'processed_records': 1500,
                'successful_records': 1485,
                'failed_records': 15,
                'skipped_records': 0,
                'can_rollback': True,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created migration: {migration1}')
            
            # Add migration logs
            MigrationLog.objects.create(
                migration=migration1,
                level='info',
                message='Migration started successfully',
            )
            MigrationLog.objects.create(
                migration=migration1,
                level='warning',
                message='15 records had missing email addresses',
                record_type='User',
            )
            MigrationLog.objects.create(
                migration=migration1,
                level='info',
                message='Migration completed successfully',
            )

        migration2, created = DataMigration.objects.get_or_create(
            name='Course Catalog Migration',
            defaults={
                'migration_type': 'initial',
                'description': 'Migrate course catalog from legacy system',
                'source_system': 'Legacy SIS',
                'target_model': 'Course',
                'status': 'completed',
                'started_at': timezone.now() - timedelta(days=5),
                'completed_at': timezone.now() - timedelta(days=5, hours=-1),
                'started_by': users[0],
                'total_records': 850,
                'processed_records': 850,
                'successful_records': 845,
                'failed_records': 5,
                'skipped_records': 0,
                'can_rollback': True,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created migration: {migration2}')

        # 3. Data Validations
        self.stdout.write('Creating data validations...')
        
        validation1, created = DataValidation.objects.get_or_create(
            migration=migration1,
            model_name='User',
            field_name='email',
            defaults={
                'validation_type': 'completeness',
                'severity': 'warning',
                'issue_description': 'Email address is missing',
                'is_resolved': False,
                'can_auto_fix': False,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created validation issue')

        validation2, created = DataValidation.objects.get_or_create(
            migration=migration2,
            model_name='Course',
            field_name='code',
            defaults={
                'validation_type': 'uniqueness',
                'severity': 'error',
                'issue_description': 'Duplicate course code found',
                'expected_value': 'Unique',
                'actual_value': 'CS101 (2 occurrences)',
                'is_resolved': True,
                'resolved_by': users[0],
                'resolved_at': timezone.now() - timedelta(days=4),
                'resolution_notes': 'Merged duplicate courses',
                'can_auto_fix': False,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created validation issue')

        # 4. Integration Mappings
        self.stdout.write('Creating integration mappings...')
        
        for i in range(10):
            mapping, created = IntegrationMapping.objects.get_or_create(
                external_system='Legacy SIS',
                external_id=f'STU{1000+i}',
                external_type='student',
                defaults={
                    'internal_model': 'User',
                    'internal_id': users[i % len(users)].id,
                    'is_active': True,
                    'is_verified': True,
                    'last_synced_at': timezone.now() - timedelta(hours=1),
                    'sync_status': 'success',
                    'created_by': users[0],
                }
            )
            if created and i == 0:
                self.stdout.write(f'  ✓ Created integration mappings')

        # 5. Data Imports
        self.stdout.write('Creating data imports...')
        
        import1, created = DataImport.objects.get_or_create(
            name='Student Enrollment Import',
            defaults={
                'description': 'Import student enrollments from CSV',
                'import_format': 'csv',
                'target_model': 'SectionEnrollment',
                'status': 'completed',
                'started_at': timezone.now() - timedelta(days=3),
                'completed_at': timezone.now() - timedelta(days=3, hours=-1),
                'started_by': users[0],
                'total_rows': 500,
                'processed_rows': 500,
                'successful_rows': 495,
                'failed_rows': 5,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created data import: {import1}')

        # 6. Sync Operations
        self.stdout.write('Creating sync operations...')
        
        sync1, created = SyncOperation.objects.get_or_create(
            external_system=sis_system,
            entity_type='students',
            started_at=timezone.now() - timedelta(hours=1),
            defaults={
                'sync_type': 'import',
                'sync_mode': 'incremental',
                'status': 'completed',
                'completed_at': timezone.now() - timedelta(minutes=50),
                'triggered_by': users[0],
                'is_automatic': True,
                'total_records': 50,
                'processed_records': 50,
                'successful_records': 48,
                'failed_records': 2,
                'updated_records': 45,
                'created_records': 3,
                'deleted_records': 0,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created sync operation: {sync1}')

        sync2, created = SyncOperation.objects.get_or_create(
            external_system=lms_system,
            entity_type='courses',
            started_at=timezone.now() - timedelta(days=1),
            defaults={
                'sync_type': 'export',
                'sync_mode': 'full',
                'status': 'completed',
                'completed_at': timezone.now() - timedelta(days=1, hours=-1),
                'triggered_by': users[0],
                'is_automatic': False,
                'total_records': 200,
                'processed_records': 200,
                'successful_records': 200,
                'failed_records': 0,
                'updated_records': 150,
                'created_records': 50,
                'deleted_records': 0,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created sync operation: {sync2}')

        # Summary
        self.stdout.write(self.style.SUCCESS('\n=== Phase 7 Seeding Complete ==='))
        self.stdout.write(f'External Systems: {ExternalSystem.objects.count()}')
        self.stdout.write(f'Data Migrations: {DataMigration.objects.count()}')
        self.stdout.write(f'Migration Logs: {MigrationLog.objects.count()}')
        self.stdout.write(f'Data Validations: {DataValidation.objects.count()}')
        self.stdout.write(f'Integration Mappings: {IntegrationMapping.objects.count()}')
        self.stdout.write(f'Data Imports: {DataImport.objects.count()}')
        self.stdout.write(f'Sync Operations: {SyncOperation.objects.count()}')


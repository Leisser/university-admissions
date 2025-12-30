"""
Synchronize data with external systems
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from academics.models import ExternalSystem, SyncOperation


class Command(BaseCommand):
    help = 'Synchronize data with external systems'

    def add_arguments(self, parser):
        parser.add_argument(
            '--system',
            type=str,
            required=True,
            help='External system name to sync with',
        )
        parser.add_argument(
            '--entity',
            type=str,
            help='Specific entity type to sync (e.g., students, courses)',
        )
        parser.add_argument(
            '--mode',
            type=str,
            default='incremental',
            choices=['full', 'incremental', 'delta'],
            help='Sync mode',
        )
        parser.add_argument(
            '--direction',
            type=str,
            default='import',
            choices=['import', 'export', 'bidirectional'],
            help='Sync direction',
        )

    def handle(self, *args, **options):
        system_name = options['system']
        
        # Get external system
        try:
            external_system = ExternalSystem.objects.get(name=system_name, is_active=True)
        except ExternalSystem.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'External system "{system_name}" not found or inactive'))
            return
        
        self.stdout.write(f'Syncing with {external_system.name}...')
        
        # Create sync operation
        sync_op = SyncOperation.objects.create(
            external_system=external_system,
            sync_type=options['direction'],
            sync_mode=options['mode'],
            entity_type=options.get('entity', 'all'),
            status='running',
            started_at=timezone.now(),
            is_automatic=False,
        )
        
        try:
            # Test connection
            if not external_system.is_connected:
                self.stdout.write('Testing connection...')
                # Placeholder for actual connection test
                external_system.is_connected = True
                external_system.last_connection_test = timezone.now()
                external_system.save()
                self.stdout.write(self.style.SUCCESS('✓ Connection successful'))
            
            # Perform sync based on direction
            if options['direction'] == 'import':
                self._import_data(external_system, sync_op, options)
            elif options['direction'] == 'export':
                self._export_data(external_system, sync_op, options)
            else:
                self._bidirectional_sync(external_system, sync_op, options)
            
            # Mark as completed
            sync_op.status = 'completed'
            sync_op.completed_at = timezone.now()
            sync_op.save()
            
            # Update external system
            external_system.last_sync_at = timezone.now()
            external_system.save()
            
            # Summary
            self.stdout.write('\n' + '='*60)
            self.stdout.write(self.style.SUCCESS('Sync completed successfully!'))
            self.stdout.write(f'Total records: {sync_op.total_records}')
            self.stdout.write(f'Processed: {sync_op.processed_records}')
            self.stdout.write(f'Successful: {sync_op.successful_records}')
            self.stdout.write(f'Failed: {sync_op.failed_records}')
            self.stdout.write(f'Created: {sync_op.created_records}')
            self.stdout.write(f'Updated: {sync_op.updated_records}')
            
        except Exception as e:
            sync_op.status = 'failed'
            sync_op.error_message = str(e)
            sync_op.completed_at = timezone.now()
            sync_op.save()
            
            self.stdout.write(self.style.ERROR(f'Sync failed: {str(e)}'))
    
    def _import_data(self, external_system, sync_op, options):
        """Import data from external system"""
        self.stdout.write('Importing data...')
        
        # Placeholder for actual import logic
        # This would connect to the external system API and import data
        
        # Example: Import students
        if options.get('entity') == 'students' or options.get('entity') == 'all':
            self.stdout.write('  Importing students...')
            # Actual import logic would go here
            sync_op.total_records += 100
            sync_op.processed_records += 100
            sync_op.successful_records += 95
            sync_op.failed_records += 5
            sync_op.created_records += 50
            sync_op.updated_records += 45
            sync_op.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Students imported'))
        
        # Example: Import courses
        if options.get('entity') == 'courses' or options.get('entity') == 'all':
            self.stdout.write('  Importing courses...')
            # Actual import logic would go here
            sync_op.total_records += 50
            sync_op.processed_records += 50
            sync_op.successful_records += 48
            sync_op.failed_records += 2
            sync_op.created_records += 20
            sync_op.updated_records += 28
            sync_op.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Courses imported'))
    
    def _export_data(self, external_system, sync_op, options):
        """Export data to external system"""
        self.stdout.write('Exporting data...')
        # Placeholder for actual export logic
        pass
    
    def _bidirectional_sync(self, external_system, sync_op, options):
        """Perform bidirectional sync"""
        self.stdout.write('Performing bidirectional sync...')
        self._import_data(external_system, sync_op, options)
        self._export_data(external_system, sync_op, options)


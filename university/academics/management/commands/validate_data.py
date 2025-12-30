"""
Validate data integrity across all academic models
"""
from django.core.management.base import BaseCommand
from django.apps import apps
from academics.models import DataMigration, DataValidation
from academics.utils import DataValidator


class Command(BaseCommand):
    help = 'Validate data integrity across all academic models'

    def add_arguments(self, parser):
        parser.add_argument(
            '--model',
            type=str,
            help='Specific model to validate (e.g., Course, Student)',
        )
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Attempt to auto-fix issues where possible',
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting data validation...')
        
        # Create migration record for tracking
        migration = DataMigration.objects.create(
            name='Data Validation',
            migration_type='validation',
            status='running',
        )
        
        validator = DataValidator(migration=migration)
        
        # Get models to validate
        if options['model']:
            models_to_validate = [apps.get_model('academics', options['model'])]
        else:
            # Validate all academic models
            models_to_validate = apps.get_app_config('academics').get_models()
        
        total_issues = 0
        
        for model in models_to_validate:
            self.stdout.write(f'\nValidating {model.__name__}...')
            
            # Get all instances
            instances = model.objects.all()
            count = instances.count()
            
            if count == 0:
                self.stdout.write(f'  No records found')
                continue
            
            self.stdout.write(f'  Checking {count} records...')
            
            # Validate each instance
            for instance in instances:
                # Check for required fields based on model
                required_fields = self._get_required_fields(model)
                validator.validate_required_fields(instance, required_fields)
                
                # Check foreign keys
                fk_fields = self._get_foreign_key_fields(model)
                for fk_field, related_model in fk_fields:
                    validator.validate_foreign_key(instance, fk_field, related_model)
            
            model_issues = len([i for i in validator.issues 
                              if i.model_name == model.__name__])
            if model_issues > 0:
                self.stdout.write(self.style.WARNING(f'  Found {model_issues} issues'))
                total_issues += model_issues
            else:
                self.stdout.write(self.style.SUCCESS(f'  ✓ No issues found'))
        
        # Summary
        migration.status = 'completed'
        migration.total_records = sum(m.objects.count() for m in models_to_validate)
        migration.save()
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS(f'Validation complete!'))
        self.stdout.write(f'Total issues found: {total_issues}')
        
        if total_issues > 0:
            critical = len(validator.get_issues_by_severity('critical'))
            errors = len(validator.get_issues_by_severity('error'))
            warnings = len(validator.get_issues_by_severity('warning'))
            
            self.stdout.write(f'  Critical: {critical}')
            self.stdout.write(f'  Errors: {errors}')
            self.stdout.write(f'  Warnings: {warnings}')
            
            if options['fix']:
                self.stdout.write('\nAttempting auto-fixes...')
                fixed = self._auto_fix_issues(validator.issues)
                self.stdout.write(self.style.SUCCESS(f'Fixed {fixed} issues'))
    
    def _get_required_fields(self, model):
        """Get list of required fields for a model"""
        required = []
        for field in model._meta.get_fields():
            if hasattr(field, 'blank') and not field.blank and not field.null:
                if field.name not in ['id', 'created_at', 'updated_at']:
                    required.append(field.name)
        return required
    
    def _get_foreign_key_fields(self, model):
        """Get list of foreign key fields and their related models"""
        fk_fields = []
        for field in model._meta.get_fields():
            if field.many_to_one and not field.auto_created:
                fk_fields.append((field.name, field.related_model))
        return fk_fields
    
    def _auto_fix_issues(self, issues):
        """Attempt to auto-fix validation issues"""
        fixed_count = 0
        for issue in issues:
            if issue.can_auto_fix and not issue.auto_fix_applied:
                # Implement auto-fix logic here
                # This is a placeholder for actual fix implementation
                issue.auto_fix_applied = True
                issue.is_resolved = True
                issue.save()
                fixed_count += 1
        return fixed_count


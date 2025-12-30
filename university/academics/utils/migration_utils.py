"""
Migration utilities for data transformation and validation
"""
import logging
from typing import Any, Dict, List, Optional
from django.db import transaction
from django.utils import timezone
from academics.models import (
    DataMigration,
    MigrationLog,
    DataValidation,
    IntegrationMapping,
)

logger = logging.getLogger(__name__)


class MigrationExecutor:
    """Base class for executing data migrations"""
    
    def __init__(self, migration_name: str, migration_type: str = 'initial'):
        self.migration_name = migration_name
        self.migration_type = migration_type
        self.migration = None
        self.errors = []
        
    def create_migration_record(self, **kwargs) -> DataMigration:
        """Create a migration tracking record"""
        self.migration = DataMigration.objects.create(
            name=self.migration_name,
            migration_type=self.migration_type,
            status='pending',
            **kwargs
        )
        return self.migration
    
    def start_migration(self, user=None):
        """Mark migration as started"""
        if self.migration:
            self.migration.status = 'running'
            self.migration.started_at = timezone.now()
            self.migration.started_by = user
            self.migration.save()
            self.log('info', f'Migration started: {self.migration_name}')
    
    def complete_migration(self, status='completed'):
        """Mark migration as completed"""
        if self.migration:
            self.migration.status = status
            self.migration.completed_at = timezone.now()
            self.migration.save()
            self.log('info', f'Migration {status}: {self.migration_name}')
    
    def log(self, level: str, message: str, **kwargs):
        """Log a migration message"""
        if self.migration:
            MigrationLog.objects.create(
                migration=self.migration,
                level=level,
                message=message,
                **kwargs
            )
        logger.log(getattr(logging, level.upper()), message)
    
    def increment_stats(self, **kwargs):
        """Increment migration statistics"""
        if self.migration:
            for key, value in kwargs.items():
                current = getattr(self.migration, key, 0)
                setattr(self.migration, key, current + value)
            self.migration.save()
    
    def execute(self):
        """Override this method in subclasses"""
        raise NotImplementedError("Subclasses must implement execute()")


class DataValidator:
    """Validate data integrity and consistency"""
    
    def __init__(self, migration: Optional[DataMigration] = None):
        self.migration = migration
        self.issues = []
    
    def validate_required_fields(self, instance, required_fields: List[str]) -> bool:
        """Validate that required fields are present and not empty"""
        model_name = instance.__class__.__name__
        is_valid = True
        
        for field in required_fields:
            value = getattr(instance, field, None)
            if value is None or value == '':
                self.add_validation_issue(
                    validation_type='completeness',
                    severity='error',
                    model_name=model_name,
                    field_name=field,
                    record_id=str(instance.pk),
                    issue_description=f'Required field "{field}" is missing or empty',
                )
                is_valid = False
        
        return is_valid
    
    def validate_unique_constraint(self, model_class, field_name: str, value: Any,
                                  exclude_id: Optional[str] = None) -> bool:
        """Validate uniqueness constraint"""
        queryset = model_class.objects.filter(**{field_name: value})
        if exclude_id:
            queryset = queryset.exclude(pk=exclude_id)
        
        if queryset.exists():
            self.add_validation_issue(
                validation_type='uniqueness',
                severity='error',
                model_name=model_class.__name__,
                field_name=field_name,
                issue_description=f'Duplicate value "{value}" found for field "{field_name}"',
                actual_value=str(value),
            )
            return False
        
        return True
    
    def validate_foreign_key(self, instance, fk_field: str, related_model) -> bool:
        """Validate foreign key relationship"""
        fk_value = getattr(instance, f'{fk_field}_id', None)
        
        if fk_value and not related_model.objects.filter(pk=fk_value).exists():
            self.add_validation_issue(
                validation_type='referential',
                severity='error',
                model_name=instance.__class__.__name__,
                field_name=fk_field,
                record_id=str(instance.pk),
                issue_description=f'Foreign key "{fk_field}" references non-existent record',
                actual_value=str(fk_value),
            )
            return False
        
        return True
    
    def add_validation_issue(self, **kwargs):
        """Add a validation issue"""
        issue = DataValidation.objects.create(
            migration=self.migration,
            **kwargs
        )
        self.issues.append(issue)
        return issue
    
    def get_issues_by_severity(self, severity: str) -> List[DataValidation]:
        """Get validation issues by severity"""
        return [issue for issue in self.issues if issue.severity == severity]
    
    def has_critical_issues(self) -> bool:
        """Check if there are any critical issues"""
        return any(issue.severity == 'critical' for issue in self.issues)


class DataTransformer:
    """Transform data from external format to internal format"""

    @staticmethod
    def clean_string(value: Any) -> str:
        """Clean and normalize string values"""
        if value is None:
            return ''
        return str(value).strip()

    @staticmethod
    def parse_boolean(value: Any) -> bool:
        """Parse boolean values from various formats"""
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ('true', 'yes', '1', 't', 'y')
        return bool(value)

    @staticmethod
    def parse_decimal(value: Any, default=None):
        """Parse decimal values"""
        from decimal import Decimal, InvalidOperation
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError):
            return default

    @staticmethod
    def parse_date(value: Any, date_format: str = '%Y-%m-%d'):
        """Parse date values"""
        from datetime import datetime
        if value is None:
            return None
        if isinstance(value, str):
            try:
                return datetime.strptime(value, date_format).date()
            except ValueError:
                return None
        return value

    @staticmethod
    def map_value(value: Any, mapping: Dict[Any, Any], default=None):
        """Map a value using a mapping dictionary"""
        return mapping.get(value, default)

    @staticmethod
    def split_name(full_name: str) -> Dict[str, str]:
        """Split full name into first, middle, last"""
        parts = full_name.strip().split()
        if len(parts) == 0:
            return {'first_name': '', 'middle_name': '', 'last_name': ''}
        elif len(parts) == 1:
            return {'first_name': parts[0], 'middle_name': '', 'last_name': ''}
        elif len(parts) == 2:
            return {'first_name': parts[0], 'middle_name': '', 'last_name': parts[1]}
        else:
            return {
                'first_name': parts[0],
                'middle_name': ' '.join(parts[1:-1]),
                'last_name': parts[-1]
            }


class MappingManager:
    """Manage integration mappings between external and internal IDs"""

    @staticmethod
    def create_mapping(external_system: str, external_id: str, external_type: str,
                      internal_model: str, internal_id: str, **kwargs) -> IntegrationMapping:
        """Create or update an integration mapping"""
        mapping, created = IntegrationMapping.objects.update_or_create(
            external_system=external_system,
            external_id=external_id,
            external_type=external_type,
            defaults={
                'internal_model': internal_model,
                'internal_id': internal_id,
                **kwargs
            }
        )
        return mapping

    @staticmethod
    def get_internal_id(external_system: str, external_id: str,
                       external_type: str) -> Optional[str]:
        """Get internal ID from external ID"""
        try:
            mapping = IntegrationMapping.objects.get(
                external_system=external_system,
                external_id=external_id,
                external_type=external_type,
                is_active=True
            )
            return str(mapping.internal_id)
        except IntegrationMapping.DoesNotExist:
            return None

    @staticmethod
    def get_external_id(external_system: str, internal_model: str,
                       internal_id: str) -> Optional[str]:
        """Get external ID from internal ID"""
        try:
            mapping = IntegrationMapping.objects.get(
                external_system=external_system,
                internal_model=internal_model,
                internal_id=internal_id,
                is_active=True
            )
            return mapping.external_id
        except IntegrationMapping.DoesNotExist:
            return None

    @staticmethod
    def verify_mapping(external_system: str, external_id: str, external_type: str) -> bool:
        """Verify and mark a mapping as verified"""
        try:
            mapping = IntegrationMapping.objects.get(
                external_system=external_system,
                external_id=external_id,
                external_type=external_type
            )
            mapping.is_verified = True
            mapping.save()
            return True
        except IntegrationMapping.DoesNotExist:
            return False

    @staticmethod
    def bulk_create_mappings(mappings: List[Dict]) -> int:
        """Bulk create integration mappings"""
        mapping_objects = []
        for mapping_data in mappings:
            mapping_objects.append(IntegrationMapping(**mapping_data))

        IntegrationMapping.objects.bulk_create(
            mapping_objects,
            ignore_conflicts=True
        )
        return len(mapping_objects)


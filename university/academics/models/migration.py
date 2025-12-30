"""
Phase 7: Data Migration & Integration
Models for tracking data migrations and integration
"""
import uuid
from django.db import models
from django.contrib.postgres.fields import JSONField
from django.utils import timezone


class DataMigration(models.Model):
    """Track data migration operations"""
    MIGRATION_TYPES = [
        ('initial', 'Initial Migration'),
        ('incremental', 'Incremental Update'),
        ('rollback', 'Rollback'),
        ('sync', 'Data Synchronization'),
        ('cleanup', 'Data Cleanup'),
        ('validation', 'Data Validation'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('partial', 'Partially Completed'),
        ('rolled_back', 'Rolled Back'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Migration details
    name = models.CharField(max_length=200, help_text="Migration name/identifier")
    migration_type = models.CharField(max_length=20, choices=MIGRATION_TYPES)
    description = models.TextField(blank=True)
    
    # Source and target
    source_system = models.CharField(max_length=100, blank=True, help_text="Source system name")
    target_model = models.CharField(max_length=100, blank=True, help_text="Target Django model")
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Execution tracking
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    started_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name='started_migrations')
    
    # Statistics
    total_records = models.IntegerField(default=0, help_text="Total records to migrate")
    processed_records = models.IntegerField(default=0, help_text="Records processed")
    successful_records = models.IntegerField(default=0, help_text="Successfully migrated")
    failed_records = models.IntegerField(default=0, help_text="Failed to migrate")
    skipped_records = models.IntegerField(default=0, help_text="Skipped records")
    
    # Error tracking
    error_message = models.TextField(blank=True)
    error_details = models.JSONField(null=True, blank=True, help_text="Detailed error information")
    
    # Configuration
    migration_config = models.JSONField(null=True, blank=True, help_text="Migration configuration")
    
    # Rollback support
    can_rollback = models.BooleanField(default=False)
    rollback_data = models.JSONField(null=True, blank=True, help_text="Data for rollback")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_data_migration'
        ordering = ['-created_at']
        verbose_name = 'Data Migration'
        verbose_name_plural = 'Data Migrations'
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['migration_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.status})"
    
    @property
    def success_rate(self):
        """Calculate success rate percentage"""
        if self.processed_records == 0:
            return 0
        return (self.successful_records / self.processed_records) * 100
    
    @property
    def duration(self):
        """Calculate migration duration"""
        if not self.started_at:
            return None
        end_time = self.completed_at or timezone.now()
        return end_time - self.started_at


class MigrationLog(models.Model):
    """Detailed log entries for migration operations"""
    LOG_LEVELS = [
        ('debug', 'Debug'),
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    migration = models.ForeignKey(DataMigration, on_delete=models.CASCADE, related_name='logs')
    
    # Log details
    level = models.CharField(max_length=10, choices=LOG_LEVELS, default='info')
    message = models.TextField()
    
    # Context
    record_id = models.CharField(max_length=100, blank=True, help_text="ID of record being processed")
    record_type = models.CharField(max_length=100, blank=True, help_text="Type of record")
    
    # Additional data
    details = models.JSONField(null=True, blank=True, help_text="Additional log details")
    stack_trace = models.TextField(blank=True, help_text="Stack trace for errors")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'academics_migration_log'
        ordering = ['-created_at']
        verbose_name = 'Migration Log'
        verbose_name_plural = 'Migration Logs'
        indexes = [
            models.Index(fields=['migration', '-created_at']),
            models.Index(fields=['level', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.level.upper()}: {self.message[:50]}"


class DataValidation(models.Model):
    """Track data validation results"""
    VALIDATION_TYPES = [
        ('integrity', 'Data Integrity'),
        ('completeness', 'Data Completeness'),
        ('consistency', 'Data Consistency'),
        ('accuracy', 'Data Accuracy'),
        ('uniqueness', 'Uniqueness Check'),
        ('referential', 'Referential Integrity'),
    ]

    SEVERITY_LEVELS = [
        ('info', 'Informational'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    migration = models.ForeignKey(DataMigration, null=True, blank=True, on_delete=models.CASCADE,
                                 related_name='validations')

    # Validation details
    validation_type = models.CharField(max_length=20, choices=VALIDATION_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)

    # Target
    model_name = models.CharField(max_length=100, help_text="Model being validated")
    field_name = models.CharField(max_length=100, blank=True, help_text="Specific field")
    record_id = models.CharField(max_length=100, blank=True, help_text="Record ID")

    # Issue details
    issue_description = models.TextField()
    expected_value = models.TextField(blank=True)
    actual_value = models.TextField(blank=True)

    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolution_notes = models.TextField(blank=True)
    resolved_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='resolved_validations')
    resolved_at = models.DateTimeField(null=True, blank=True)

    # Auto-fix
    can_auto_fix = models.BooleanField(default=False)
    auto_fix_applied = models.BooleanField(default=False)
    auto_fix_details = models.JSONField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_data_validation'
        ordering = ['-severity', '-created_at']
        verbose_name = 'Data Validation'
        verbose_name_plural = 'Data Validations'
        indexes = [
            models.Index(fields=['severity', 'is_resolved']),
            models.Index(fields=['model_name', 'validation_type']),
        ]

    def __str__(self):
        return f"{self.severity.upper()}: {self.model_name} - {self.issue_description[:50]}"


class IntegrationMapping(models.Model):
    """Map external system IDs to internal Django model IDs"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # External system
    external_system = models.CharField(max_length=100, help_text="External system name")
    external_id = models.CharField(max_length=200, help_text="ID in external system")
    external_type = models.CharField(max_length=100, help_text="Type/table in external system")

    # Internal Django model
    internal_model = models.CharField(max_length=100, help_text="Django model name")
    internal_id = models.UUIDField(help_text="UUID in Django model")

    # Additional mapping data
    mapping_data = models.JSONField(null=True, blank=True, help_text="Additional mapping information")

    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False, help_text="Mapping has been verified")

    # Sync tracking
    last_synced_at = models.DateTimeField(null=True, blank=True)
    sync_status = models.CharField(max_length=20, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name='+')

    class Meta:
        db_table = 'academics_integration_mapping'
        unique_together = ['external_system', 'external_id', 'external_type']
        ordering = ['-created_at']
        verbose_name = 'Integration Mapping'
        verbose_name_plural = 'Integration Mappings'
        indexes = [
            models.Index(fields=['external_system', 'external_id']),
            models.Index(fields=['internal_model', 'internal_id']),
            models.Index(fields=['is_active', 'is_verified']),
        ]

    def __str__(self):
        return f"{self.external_system}:{self.external_id} → {self.internal_model}:{self.internal_id}"


class DataImport(models.Model):
    """Track bulk data import operations"""
    IMPORT_FORMATS = [
        ('csv', 'CSV'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
        ('xml', 'XML'),
        ('sql', 'SQL Dump'),
        ('api', 'API Import'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Import details
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    import_format = models.CharField(max_length=20, choices=IMPORT_FORMATS)

    # File/source
    source_file = models.FileField(upload_to='imports/', null=True, blank=True)
    source_url = models.URLField(blank=True, help_text="URL for API imports")

    # Target
    target_model = models.CharField(max_length=100, help_text="Target Django model")

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Processing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    started_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name='started_imports')

    # Statistics
    total_rows = models.IntegerField(default=0)
    processed_rows = models.IntegerField(default=0)
    successful_rows = models.IntegerField(default=0)
    failed_rows = models.IntegerField(default=0)

    # Configuration
    import_config = models.JSONField(null=True, blank=True, help_text="Import configuration/mapping")

    # Error tracking
    error_log = models.TextField(blank=True)
    error_file = models.FileField(upload_to='import_errors/', null=True, blank=True,
                                 help_text="File with failed rows")

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_data_import'
        ordering = ['-created_at']
        verbose_name = 'Data Import'
        verbose_name_plural = 'Data Imports'
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['target_model', 'status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"

    @property
    def success_rate(self):
        """Calculate success rate percentage"""
        if self.processed_rows == 0:
            return 0
        return (self.successful_rows / self.processed_rows) * 100


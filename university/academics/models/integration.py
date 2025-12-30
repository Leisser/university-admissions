"""
Phase 7: Data Migration & Integration
Models for external system integration
"""
import uuid
from django.db import models
from django.utils import timezone


class ExternalSystem(models.Model):
    """External systems that integrate with the academic system"""
    SYSTEM_TYPES = [
        ('sis', 'Student Information System'),
        ('lms', 'Learning Management System'),
        ('erp', 'Enterprise Resource Planning'),
        ('crm', 'Customer Relationship Management'),
        ('hr', 'Human Resources System'),
        ('finance', 'Financial System'),
        ('library', 'Library System'),
        ('portal', 'Student/Faculty Portal'),
        ('api', 'External API'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # System details
    name = models.CharField(max_length=200, unique=True)
    system_type = models.CharField(max_length=20, choices=SYSTEM_TYPES)
    description = models.TextField(blank=True)
    vendor = models.CharField(max_length=200, blank=True)
    version = models.CharField(max_length=50, blank=True)
    
    # Connection details
    base_url = models.URLField(blank=True, help_text="Base URL for API")
    api_endpoint = models.CharField(max_length=500, blank=True)
    
    # Authentication
    auth_type = models.CharField(max_length=50, blank=True, 
                                 help_text="e.g., OAuth2, API Key, Basic Auth")
    api_key = models.CharField(max_length=500, blank=True)
    api_secret = models.CharField(max_length=500, blank=True)
    
    # Configuration
    config = models.JSONField(null=True, blank=True, help_text="System-specific configuration")
    
    # Status
    is_active = models.BooleanField(default=True)
    is_connected = models.BooleanField(default=False)
    last_connection_test = models.DateTimeField(null=True, blank=True)
    connection_status = models.TextField(blank=True)
    
    # Sync settings
    auto_sync_enabled = models.BooleanField(default=False)
    sync_frequency_minutes = models.IntegerField(default=60, 
                                                 help_text="Sync frequency in minutes")
    last_sync_at = models.DateTimeField(null=True, blank=True)
    next_sync_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name='+')
    
    class Meta:
        db_table = 'academics_external_system'
        ordering = ['name']
        verbose_name = 'External System'
        verbose_name_plural = 'External Systems'
    
    def __str__(self):
        return f"{self.name} ({self.system_type})"


class SyncOperation(models.Model):
    """Track synchronization operations with external systems"""
    SYNC_TYPES = [
        ('import', 'Import from External'),
        ('export', 'Export to External'),
        ('bidirectional', 'Bidirectional Sync'),
        ('validation', 'Validation Only'),
    ]
    
    SYNC_MODES = [
        ('full', 'Full Sync'),
        ('incremental', 'Incremental Sync'),
        ('delta', 'Delta Sync'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('partial', 'Partially Completed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    external_system = models.ForeignKey(ExternalSystem, on_delete=models.CASCADE,
                                       related_name='sync_operations')
    
    # Sync details
    sync_type = models.CharField(max_length=20, choices=SYNC_TYPES)
    sync_mode = models.CharField(max_length=20, choices=SYNC_MODES)
    entity_type = models.CharField(max_length=100, help_text="Type of data being synced")
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Execution
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    triggered_by = models.ForeignKey('core.User', null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name='triggered_syncs')
    is_automatic = models.BooleanField(default=False, help_text="Automatically triggered")
    
    # Statistics
    total_records = models.IntegerField(default=0)
    processed_records = models.IntegerField(default=0)
    successful_records = models.IntegerField(default=0)
    failed_records = models.IntegerField(default=0)
    updated_records = models.IntegerField(default=0)
    created_records = models.IntegerField(default=0)
    deleted_records = models.IntegerField(default=0)
    
    # Error tracking
    error_message = models.TextField(blank=True)
    error_details = models.JSONField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_sync_operation'
        ordering = ['-created_at']
        verbose_name = 'Sync Operation'
        verbose_name_plural = 'Sync Operations'
        indexes = [
            models.Index(fields=['external_system', '-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.external_system.name} - {self.entity_type} ({self.status})"
    
    @property
    def success_rate(self):
        """Calculate success rate percentage"""
        if self.processed_records == 0:
            return 0
        return (self.successful_records / self.processed_records) * 100
    
    @property
    def duration(self):
        """Calculate sync duration"""
        if not self.started_at:
            return None
        end_time = self.completed_at or timezone.now()
        return end_time - self.started_at


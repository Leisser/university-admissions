"""
Admin interfaces for Phase 7: Data Migration & Integration
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    DataMigration,
    MigrationLog,
    DataValidation,
    IntegrationMapping,
    DataImport,
    ExternalSystem,
    SyncOperation,
)


# =====================================================================
# DATA MIGRATION
# =====================================================================

class MigrationLogInline(admin.TabularInline):
    model = MigrationLog
    extra = 0
    fields = ['level', 'message', 'record_id', 'created_at']
    readonly_fields = ['level', 'message', 'record_id', 'created_at']
    can_delete = False
    max_num = 20
    ordering = ['-created_at']


@admin.register(DataMigration)
class DataMigrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'migration_type', 'status', 'success_rate_display',
                   'processed_records', 'successful_records', 'failed_records',
                   'started_at', 'duration_display']
    list_filter = ['migration_type', 'status', 'started_at']
    search_fields = ['name', 'description', 'source_system', 'target_model']
    date_hierarchy = 'started_at'
    readonly_fields = ['success_rate', 'duration', 'created_at', 'updated_at']
    inlines = [MigrationLogInline]
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['name', 'migration_type', 'description']
        }),
        ('Source & Target', {
            'fields': ['source_system', 'target_model']
        }),
        ('Status', {
            'fields': ['status']
        }),
        ('Execution', {
            'fields': ['started_at', 'completed_at', 'started_by', 'duration']
        }),
        ('Statistics', {
            'fields': ['total_records', 'processed_records', 'successful_records',
                      'failed_records', 'skipped_records', 'success_rate']
        }),
        ('Errors', {
            'fields': ['error_message', 'error_details'],
            'classes': ['collapse']
        }),
        ('Configuration', {
            'fields': ['migration_config'],
            'classes': ['collapse']
        }),
        ('Rollback', {
            'fields': ['can_rollback', 'rollback_data'],
            'classes': ['collapse']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def success_rate_display(self, obj):
        """Display success rate with color coding"""
        rate = obj.success_rate
        if rate >= 95:
            color = 'green'
        elif rate >= 80:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color, rate
        )
    success_rate_display.short_description = 'Success Rate'
    
    def duration_display(self, obj):
        """Display duration in human-readable format"""
        duration = obj.duration
        if not duration:
            return '-'
        total_seconds = int(duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        if hours > 0:
            return f'{hours}h {minutes}m {seconds}s'
        elif minutes > 0:
            return f'{minutes}m {seconds}s'
        else:
            return f'{seconds}s'
    duration_display.short_description = 'Duration'


@admin.register(MigrationLog)
class MigrationLogAdmin(admin.ModelAdmin):
    list_display = ['migration', 'level', 'message_short', 'record_id', 'created_at']
    list_filter = ['level', 'created_at', 'migration']
    search_fields = ['message', 'record_id', 'record_type']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['migration', 'level', 'message']
        }),
        ('Context', {
            'fields': ['record_id', 'record_type']
        }),
        ('Details', {
            'fields': ['details', 'stack_trace'],
            'classes': ['collapse']
        }),
        ('Metadata', {
            'fields': ['created_at']
        }),
    ]
    
    def message_short(self, obj):
        """Display shortened message"""
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_short.short_description = 'Message'


# =====================================================================
# DATA VALIDATION
# =====================================================================

@admin.register(DataValidation)
class DataValidationAdmin(admin.ModelAdmin):
    list_display = ['model_name', 'validation_type', 'severity', 'issue_short',
                   'is_resolved', 'can_auto_fix', 'created_at']
    list_filter = ['validation_type', 'severity', 'is_resolved', 'can_auto_fix', 'model_name']
    search_fields = ['model_name', 'field_name', 'issue_description', 'record_id']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['migration', 'validation_type', 'severity']
        }),
        ('Target', {
            'fields': ['model_name', 'field_name', 'record_id']
        }),
        ('Issue Details', {
            'fields': ['issue_description', 'expected_value', 'actual_value']
        }),
        ('Resolution', {
            'fields': ['is_resolved', 'resolution_notes', 'resolved_by', 'resolved_at']
        }),
        ('Auto-Fix', {
            'fields': ['can_auto_fix', 'auto_fix_applied', 'auto_fix_details']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def issue_short(self, obj):
        """Display shortened issue description"""
        return obj.issue_description[:80] + '...' if len(obj.issue_description) > 80 else obj.issue_description
    issue_short.short_description = 'Issue'


# =====================================================================
# INTEGRATION MAPPING
# =====================================================================

@admin.register(IntegrationMapping)
class IntegrationMappingAdmin(admin.ModelAdmin):
    list_display = ['external_system', 'external_id', 'external_type',
                   'internal_model', 'internal_id', 'is_active', 'is_verified',
                   'last_synced_at']
    list_filter = ['external_system', 'internal_model', 'is_active', 'is_verified']
    search_fields = ['external_id', 'external_type', 'internal_model', 'internal_id']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = [
        ('External System', {
            'fields': ['external_system', 'external_id', 'external_type']
        }),
        ('Internal Django Model', {
            'fields': ['internal_model', 'internal_id']
        }),
        ('Mapping Data', {
            'fields': ['mapping_data'],
            'classes': ['collapse']
        }),
        ('Status', {
            'fields': ['is_active', 'is_verified']
        }),
        ('Sync Tracking', {
            'fields': ['last_synced_at', 'sync_status']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by']
        }),
    ]


# =====================================================================
# DATA IMPORT
# =====================================================================

@admin.register(DataImport)
class DataImportAdmin(admin.ModelAdmin):
    list_display = ['name', 'import_format', 'target_model', 'status',
                   'success_rate_display', 'processed_rows', 'successful_rows',
                   'failed_rows', 'started_at']
    list_filter = ['import_format', 'status', 'target_model', 'started_at']
    search_fields = ['name', 'description', 'target_model']
    date_hierarchy = 'started_at'
    readonly_fields = ['success_rate', 'created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['name', 'description', 'import_format']
        }),
        ('Source', {
            'fields': ['source_file', 'source_url']
        }),
        ('Target', {
            'fields': ['target_model']
        }),
        ('Status', {
            'fields': ['status']
        }),
        ('Processing', {
            'fields': ['started_at', 'completed_at', 'started_by']
        }),
        ('Statistics', {
            'fields': ['total_rows', 'processed_rows', 'successful_rows',
                      'failed_rows', 'success_rate']
        }),
        ('Configuration', {
            'fields': ['import_config'],
            'classes': ['collapse']
        }),
        ('Errors', {
            'fields': ['error_log', 'error_file'],
            'classes': ['collapse']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]

    def success_rate_display(self, obj):
        """Display success rate with color coding"""
        rate = obj.success_rate
        if rate >= 95:
            color = 'green'
        elif rate >= 80:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color, rate
        )
    success_rate_display.short_description = 'Success Rate'


# =====================================================================
# EXTERNAL SYSTEMS
# =====================================================================

class SyncOperationInline(admin.TabularInline):
    model = SyncOperation
    extra = 0
    fields = ['sync_type', 'entity_type', 'status', 'successful_records', 'failed_records', 'started_at']
    readonly_fields = ['sync_type', 'entity_type', 'status', 'successful_records', 'failed_records', 'started_at']
    can_delete = False
    max_num = 10
    ordering = ['-started_at']


@admin.register(ExternalSystem)
class ExternalSystemAdmin(admin.ModelAdmin):
    list_display = ['name', 'system_type', 'vendor', 'is_active', 'is_connected',
                   'auto_sync_enabled', 'last_sync_at', 'next_sync_at']
    list_filter = ['system_type', 'is_active', 'is_connected', 'auto_sync_enabled']
    search_fields = ['name', 'vendor', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [SyncOperationInline]

    fieldsets = [
        ('Basic Information', {
            'fields': ['name', 'system_type', 'description', 'vendor', 'version']
        }),
        ('Connection Details', {
            'fields': ['base_url', 'api_endpoint']
        }),
        ('Authentication', {
            'fields': ['auth_type', 'api_key', 'api_secret'],
            'classes': ['collapse']
        }),
        ('Configuration', {
            'fields': ['config'],
            'classes': ['collapse']
        }),
        ('Status', {
            'fields': ['is_active', 'is_connected', 'last_connection_test', 'connection_status']
        }),
        ('Sync Settings', {
            'fields': ['auto_sync_enabled', 'sync_frequency_minutes', 'last_sync_at', 'next_sync_at']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by']
        }),
    ]


@admin.register(SyncOperation)
class SyncOperationAdmin(admin.ModelAdmin):
    list_display = ['external_system', 'entity_type', 'sync_type', 'sync_mode',
                   'status', 'success_rate_display', 'processed_records',
                   'successful_records', 'failed_records', 'started_at', 'duration_display']
    list_filter = ['sync_type', 'sync_mode', 'status', 'is_automatic', 'started_at']
    search_fields = ['entity_type', 'external_system__name']
    date_hierarchy = 'started_at'
    readonly_fields = ['success_rate', 'duration', 'created_at', 'updated_at']

    fieldsets = [
        ('Basic Information', {
            'fields': ['external_system', 'sync_type', 'sync_mode', 'entity_type']
        }),
        ('Status', {
            'fields': ['status']
        }),
        ('Execution', {
            'fields': ['started_at', 'completed_at', 'triggered_by', 'is_automatic', 'duration']
        }),
        ('Statistics', {
            'fields': ['total_records', 'processed_records', 'successful_records',
                      'failed_records', 'updated_records', 'created_records',
                      'deleted_records', 'success_rate']
        }),
        ('Errors', {
            'fields': ['error_message', 'error_details'],
            'classes': ['collapse']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at']
        }),
    ]

    def success_rate_display(self, obj):
        """Display success rate with color coding"""
        rate = obj.success_rate
        if rate >= 95:
            color = 'green'
        elif rate >= 80:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color, rate
        )
    success_rate_display.short_description = 'Success Rate'

    def duration_display(self, obj):
        """Display duration in human-readable format"""
        duration = obj.duration
        if not duration:
            return '-'
        total_seconds = int(duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        if hours > 0:
            return f'{hours}h {minutes}m {seconds}s'
        elif minutes > 0:
            return f'{minutes}m {seconds}s'
        else:
            return f'{seconds}s'
    duration_display.short_description = 'Duration'


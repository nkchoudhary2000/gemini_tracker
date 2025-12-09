"""
Django admin configuration for dashboard models.
"""
from django.contrib import admin
from .models import (
    APIKey, GeminiModel, ModelAccess, UsageLog,
    DailyUsage, QuotaStatus, ErrorLog
)


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_masked_key', 'is_active', 'created_at', 'last_checked']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at', 'get_masked_key']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'is_active')
        }),
        ('API Key', {
            'fields': ('get_masked_key',),
            'description': 'API key is encrypted in the database for security.'
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'last_checked'),
            'classes': ('collapse',)
        }),
    )


@admin.register(GeminiModel)
class GeminiModelAdmin(admin.ModelAdmin):
    list_display = ['model_name', 'display_name', 'version', 'is_available', 'max_rpm', 'max_rpd']
    list_filter = ['is_available', 'supports_text', 'supports_images', 'supports_video']
    search_fields = ['model_name', 'display_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('model_name', 'display_name', 'description', 'version', 'is_available')
        }),
        ('Capabilities', {
            'fields': ('supports_text', 'supports_images', 'supports_video', 'supports_audio')
        }),
        ('Rate Limits', {
            'fields': ('max_rpm', 'max_tpm', 'max_rpd')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ModelAccess)
class ModelAccessAdmin(admin.ModelAdmin):
    list_display = ['api_key', 'model', 'can_access', 'last_verified']
    list_filter = ['can_access', 'last_verified']
    search_fields = ['api_key__name', 'model__model_name']
    readonly_fields = ['last_verified']


@admin.register(UsageLog)
class UsageLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'api_key', 'model', 'status', 'total_tokens', 'response_time_ms']
    list_filter = ['status', 'timestamp', 'model']
    search_fields = ['api_key__name', 'model__model_name', 'error_message']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Request Information', {
            'fields': ('api_key', 'model', 'timestamp', 'status')
        }),
        ('Token Usage', {
            'fields': ('prompt_tokens', 'completion_tokens', 'total_tokens')
        }),
        ('Performance', {
            'fields': ('response_time_ms',)
        }),
        ('Error Details', {
            'fields': ('error_type', 'error_message', 'http_status_code'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DailyUsage)
class DailyUsageAdmin(admin.ModelAdmin):
    list_display = ['date', 'api_key', 'model', 'total_requests', 'successful_requests', 'total_tokens']
    list_filter = ['date', 'api_key', 'model']
    search_fields = ['api_key__name', 'model__model_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(QuotaStatus)
class QuotaStatusAdmin(admin.ModelAdmin):
    list_display = ['api_key', 'model', 'current_rpm', 'current_rpd', 'is_exhausted', 'last_updated']
    list_filter = ['is_exhausted', 'last_updated']
    search_fields = ['api_key__name', 'model__model_name']
    readonly_fields = ['last_updated', 'last_reset']
    
    fieldsets = (
        ('Identification', {
            'fields': ('api_key', 'model')
        }),
        ('Current Usage', {
            'fields': ('current_rpm', 'current_rpd', 'current_tpm')
        }),
        ('Limits', {
            'fields': ('limit_rpm', 'limit_rpd', 'limit_tpm')
        }),
        ('Status', {
            'fields': ('is_exhausted', 'exhausted_at', 'estimated_reset_time')
        }),
        ('Metadata', {
            'fields': ('last_updated', 'last_reset'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ErrorLog)
class ErrorLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'severity', 'error_type', 'api_key', 'model', 'resolved']
    list_filter = ['severity', 'resolved', 'timestamp', 'error_type']
    search_fields = ['error_type', 'error_message', 'api_key__name']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Error Information', {
            'fields': ('timestamp', 'severity', 'error_type', 'error_message')
        }),
        ('Context', {
            'fields': ('api_key', 'model', 'http_status_code')
        }),
        ('Details', {
            'fields': ('stack_trace', 'request_data'),
            'classes': ('collapse',)
        }),
        ('Resolution', {
            'fields': ('resolved', 'resolved_at')
        }),
    )

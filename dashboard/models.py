"""
Database models for Gemini API usage tracking.
"""
from django.db import models
from django.utils import timezone
from cryptography.fernet import Fernet
from django.conf import settings
import base64
import hashlib


class APIKey(models.Model):
    """Store Gemini API keys with encryption."""
    
    name = models.CharField(max_length=100, help_text="Friendly name for this API key")
    encrypted_key = models.TextField(help_text="Encrypted API key")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    last_checked = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "API Key"
        verbose_name_plural = "API Keys"
    
    def __str__(self):
        return f"{self.name} ({'Active' if self.is_active else 'Inactive'})"
    
    @staticmethod
    def _get_cipher():
        """Get Fernet cipher for encryption/decryption."""
        # Use Django secret key to generate encryption key
        key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
        encoded_key = base64.urlsafe_b64encode(key)
        return Fernet(encoded_key)
    
    def set_api_key(self, api_key):
        """Encrypt and store the API key."""
        cipher = self._get_cipher()
        self.encrypted_key = cipher.encrypt(api_key.encode()).decode()
    
    def get_api_key(self):
        """Decrypt and return the API key."""
        cipher = self._get_cipher()
        return cipher.decrypt(self.encrypted_key.encode()).decode()
    
    def get_masked_key(self):
        """Return masked API key for display."""
        try:
            key = self.get_api_key()
            if len(key) > 8:
                return f"{key[:4]}...{key[-4:]}"
            return "****"
        except Exception:
            return "ERROR"


class GeminiModel(models.Model):
    """Store available Gemini models and their capabilities."""
    
    model_name = models.CharField(max_length=100, unique=True)
    display_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    version = models.CharField(max_length=50, blank=True)
    
    # Capabilities
    supports_text = models.BooleanField(default=True)
    supports_images = models.BooleanField(default=False)
    supports_video = models.BooleanField(default=False)
    supports_audio = models.BooleanField(default=False)
    
    # Rate limits (per model defaults)
    max_rpm = models.IntegerField(help_text="Requests per minute", null=True, blank=True)
    max_tpm = models.IntegerField(help_text="Tokens per minute", null=True, blank=True)
    max_rpd = models.IntegerField(help_text="Requests per day", null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_available = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['model_name']
        verbose_name = "Gemini Model"
        verbose_name_plural = "Gemini Models"
    
    def __str__(self):
        return self.display_name or self.model_name


class ModelAccess(models.Model):
    """Track which API keys can access which models."""
    
    api_key = models.ForeignKey(APIKey, on_delete=models.CASCADE, related_name='model_accesses')
    model = models.ForeignKey(GeminiModel, on_delete=models.CASCADE, related_name='key_accesses')
    can_access = models.BooleanField(default=True)
    last_verified = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['api_key', 'model']
        verbose_name = "Model Access"
        verbose_name_plural = "Model Accesses"
    
    def __str__(self):
        return f"{self.api_key.name} -> {self.model.model_name}"


class UsageLog(models.Model):
    """Log individual API requests."""
    
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('rate_limit', 'Rate Limited'),
        ('quota_exceeded', 'Quota Exceeded'),
    ]
    
    api_key = models.ForeignKey(APIKey, on_delete=models.CASCADE, related_name='usage_logs')
    model = models.ForeignKey(GeminiModel, on_delete=models.SET_NULL, null=True, related_name='usage_logs')
    
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, db_index=True)
    
    # Request details
    prompt_tokens = models.IntegerField(default=0)
    completion_tokens = models.IntegerField(default=0)
    total_tokens = models.IntegerField(default=0)
    
    # Response details
    response_time_ms = models.IntegerField(help_text="Response time in milliseconds", default=0)
    
    # Error details
    error_message = models.TextField(blank=True)
    error_type = models.CharField(max_length=100, blank=True)
    http_status_code = models.IntegerField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Usage Log"
        verbose_name_plural = "Usage Logs"
        indexes = [
            models.Index(fields=['-timestamp', 'status']),
            models.Index(fields=['api_key', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.api_key.name} - {self.model} - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"


class DailyUsage(models.Model):
    """Aggregated daily usage statistics."""
    
    api_key = models.ForeignKey(APIKey, on_delete=models.CASCADE, related_name='daily_usages')
    model = models.ForeignKey(GeminiModel, on_delete=models.CASCADE, related_name='daily_usages')
    date = models.DateField(db_index=True)
    
    # Counts
    total_requests = models.IntegerField(default=0)
    successful_requests = models.IntegerField(default=0)
    failed_requests = models.IntegerField(default=0)
    rate_limited_requests = models.IntegerField(default=0)
    
    # Tokens
    total_prompt_tokens = models.BigIntegerField(default=0)
    total_completion_tokens = models.BigIntegerField(default=0)
    total_tokens = models.BigIntegerField(default=0)
    
    # Performance
    avg_response_time_ms = models.FloatField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['api_key', 'model', 'date']
        ordering = ['-date']
        verbose_name = "Daily Usage"
        verbose_name_plural = "Daily Usages"
        indexes = [
            models.Index(fields=['-date', 'api_key']),
        ]
    
    def __str__(self):
        return f"{self.api_key.name} - {self.model.model_name} - {self.date}"


class QuotaStatus(models.Model):
    """Track quota usage and limits."""
    
    api_key = models.ForeignKey(APIKey, on_delete=models.CASCADE, related_name='quota_statuses')
    model = models.ForeignKey(GeminiModel, on_delete=models.CASCADE, related_name='quota_statuses')
    
    # Current usage (resets daily at midnight PST)
    current_rpm = models.IntegerField(default=0, help_text="Requests in current minute")
    current_rpd = models.IntegerField(default=0, help_text="Requests today")
    current_tpm = models.IntegerField(default=0, help_text="Tokens in current minute")
    
    # Limits (can be customized per API key/model)
    limit_rpm = models.IntegerField(null=True, blank=True)
    limit_rpd = models.IntegerField(null=True, blank=True)
    limit_tpm = models.IntegerField(null=True, blank=True)
    
    # Status
    is_exhausted = models.BooleanField(default=False)
    exhausted_at = models.DateTimeField(null=True, blank=True)
    estimated_reset_time = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    last_updated = models.DateTimeField(auto_now=True)
    last_reset = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['api_key', 'model']
        verbose_name = "Quota Status"
        verbose_name_plural = "Quota Statuses"
    
    def __str__(self):
        return f"{self.api_key.name} - {self.model.model_name} Quota"
    
    def get_rpm_percentage(self):
        """Calculate RPM usage percentage."""
        if self.limit_rpm and self.limit_rpm > 0:
            return (self.current_rpm / self.limit_rpm) * 100
        return 0
    
    def get_rpd_percentage(self):
        """Calculate RPD usage percentage."""
        if self.limit_rpd and self.limit_rpd > 0:
            return (self.current_rpd / self.limit_rpd) * 100
        return 0
    
    def get_tpm_percentage(self):
        """Calculate TPM usage percentage."""
        if self.limit_tpm and self.limit_tpm > 0:
            return (self.current_tpm / self.limit_tpm) * 100
        return 0


class ErrorLog(models.Model):
    """Detailed error logging."""
    
    ERROR_SEVERITY = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    api_key = models.ForeignKey(APIKey, on_delete=models.CASCADE, related_name='error_logs', null=True, blank=True)
    model = models.ForeignKey(GeminiModel, on_delete=models.SET_NULL, null=True, blank=True, related_name='error_logs')
    
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    severity = models.CharField(max_length=20, choices=ERROR_SEVERITY, default='medium')
    
    error_type = models.CharField(max_length=100)
    error_message = models.TextField()
    stack_trace = models.TextField(blank=True)
    
    http_status_code = models.IntegerField(null=True, blank=True)
    request_data = models.JSONField(null=True, blank=True)
    
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Error Log"
        verbose_name_plural = "Error Logs"
        indexes = [
            models.Index(fields=['-timestamp', 'severity']),
        ]
    
    def __str__(self):
        return f"{self.error_type} - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"

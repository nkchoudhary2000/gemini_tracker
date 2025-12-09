"""
Django views for the Gemini API usage dashboard.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, TemplateView
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
import json

from .models import (
    APIKey, GeminiModel, ModelAccess, UsageLog,
    DailyUsage, QuotaStatus, ErrorLog
)
from .gemini_client import GeminiAPIClient


class DashboardView(TemplateView):
    """Main dashboard view with overview statistics."""
    template_name = 'dashboard/index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get active API keys count
        context['total_api_keys'] = APIKey.objects.filter(is_active=True).count()
        
        # Get total models
        context['total_models'] = GeminiModel.objects.filter(is_available=True).count()
        
        # Get today's usage
        today = timezone.now().date()
        today_usage = DailyUsage.objects.filter(date=today).aggregate(
            total=Sum('total_requests'),
            successful=Sum('successful_requests'),
            failed=Sum('failed_requests')
        )
        context['today_requests'] = today_usage['total'] or 0
        context['today_successful'] = today_usage['successful'] or 0
        context['today_failed'] = today_usage['failed'] or 0
        
        # Get exhausted quotas count
        context['exhausted_quotas'] = QuotaStatus.objects.filter(is_exhausted=True).count()
        
        # Recent activity (last 10 logs)
        context['recent_logs'] = UsageLog.objects.select_related('api_key', 'model').all()[:10]
        
        # Active API keys
        context['api_keys'] = APIKey.objects.filter(is_active=True)
        
        return context


class APIKeyListView(ListView):
    """List all API keys."""
    model = APIKey
    template_name = 'dashboard/api_keys.html'
    context_object_name = 'api_keys'
    ordering = ['-created_at']


class AddAPIKeyView(View):
    """Add a new API key."""
    
    def get(self, request):
        return render(request, 'dashboard/add_api_key.html')
    
    def post(self, request):
        name = request.POST.get('name', '').strip()
        api_key = request.POST.get('api_key', '').strip()
        
        if not name or not api_key:
            messages.error(request, 'Name and API key are required.')
            return render(request, 'dashboard/add_api_key.html')
        
        try:
            # Create API key
            key_obj = APIKey(name=name)
            key_obj.set_api_key(api_key)
            key_obj.save()
            
            messages.success(request, f'API key "{name}" added successfully!')
            return redirect('api_keys')
            
        except Exception as e:
            messages.error(request, f'Error adding API key: {str(e)}')
            return render(request, 'dashboard/add_api_key.html')


class DeleteAPIKeyView(View):
    """Delete an API key."""
    
    def post(self, request, pk):
        api_key = get_object_or_404(APIKey, pk=pk)
        name = api_key.name
        api_key.delete()
        messages.success(request, f'API key "{name}" deleted successfully!')
        return redirect('api_keys')


class ModelAccessView(TemplateView):
    """Show which models each API key can access."""
    template_name = 'dashboard/model_access.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get all API keys with their model accesses
        api_keys = APIKey.objects.filter(is_active=True).prefetch_related(
            'model_accesses__model'
        )
        
        access_data = []
        for api_key in api_keys:
            accesses = api_key.model_accesses.select_related('model').all()
            accessible_models = [a.model for a in accesses if a.can_access]
            inaccessible_models = [a.model for a in accesses if not a.can_access]
            
            access_data.append({
                'api_key': api_key,
                'accessible_models': accessible_models,
                'inaccessible_models': inaccessible_models,
                'accessible_count': len(accessible_models),
            })
        
        context['access_data'] = access_data
        return context


class QuotaStatusView(TemplateView):
    """Display quota status for all models."""
    template_name = 'dashboard/quota_status.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get all quota statuses
        quota_statuses = QuotaStatus.objects.select_related(
            'api_key', 'model'
        ).filter(api_key__is_active=True)
        
        context['quota_statuses'] = quota_statuses
        
        # Group by API key
        grouped_quotas = {}
        for quota in quota_statuses:
            key_name = quota.api_key.name
            if key_name not in grouped_quotas:
                grouped_quotas[key_name] = []
            grouped_quotas[key_name].append(quota)
        
        context['grouped_quotas'] = grouped_quotas
        
        return context


class ExhaustedQuotaView(TemplateView):
    """Show models that have exhausted quotas."""
    template_name = 'dashboard/exhausted_quotas.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get exhausted quotas
        exhausted = QuotaStatus.objects.filter(
            is_exhausted=True,
            api_key__is_active=True
        ).select_related('api_key', 'model').order_by('-exhausted_at')
        
        context['exhausted_quotas'] = exhausted
        
        return context


class UsageChartsView(TemplateView):
    """Display usage charts."""
    template_name = 'dashboard/usage_charts.html'


class UsageChartsDataView(View):
    """API endpoint for chart data."""
    
    def get(self, request):
        # Get date range
        days = int(request.GET.get('days', 7))
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days-1)
        
        # Get daily usage
        daily_usage = DailyUsage.objects.filter(
            date__gte=start_date,
            date__lte=end_date
        ).values('date').annotate(
            total=Sum('total_requests'),
            successful=Sum('successful_requests'),
            failed=Sum('failed_requests'),
            tokens=Sum('total_tokens')
        ).order_by('date')
        
        # Prepare data for charts
        dates = []
        requests = []
        successful = []
        failed = []
        tokens = []
        
        for usage in daily_usage:
            dates.append(usage['date'].strftime('%Y-%m-%d'))
            requests.append(usage['total'] or 0)
            successful.append(usage['successful'] or 0)
            failed.append(usage['failed'] or 0)
            tokens.append(usage['tokens'] or 0)
        
        # Get usage by model
        model_usage = DailyUsage.objects.filter(
            date__gte=start_date,
            date__lte=end_date
        ).values('model__display_name').annotate(
            total=Sum('total_requests')
        ).order_by('-total')[:10]
        
        model_labels = [m['model__display_name'] for m in model_usage]
        model_data = [m['total'] for m in model_usage]
        
        # Get error rate
        error_logs = ErrorLog.objects.filter(
            timestamp__gte=timezone.now() - timedelta(days=days)
        ).values('timestamp__date').annotate(
            count=Count('id')
        ).order_by('timestamp__date')
        
        error_dates = [e['timestamp__date'].strftime('%Y-%m-%d') for e in error_logs]
        error_counts = [e['count'] for e in error_logs]
        
        return JsonResponse({
            'daily_usage': {
                'dates': dates,
                'requests': requests,
                'successful': successful,
                'failed': failed,
                'tokens': tokens,
            },
            'model_usage': {
                'labels': model_labels,
                'data': model_data,
            },
            'errors': {
                'dates': error_dates,
                'counts': error_counts,
            }
        })


class ErrorLogsView(ListView):
    """Display error logs."""
    model = ErrorLog
    template_name = 'dashboard/error_logs.html'
    context_object_name = 'error_logs'
    ordering = ['-timestamp']
    paginate_by = 50
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by severity
        severity = self.request.GET.get('severity')
        if severity:
            queryset = queryset.filter(severity=severity)
        
        # Filter by resolved status
        resolved = self.request.GET.get('resolved')
        if resolved == 'true':
            queryset = queryset.filter(resolved=True)
        elif resolved == 'false':
            queryset = queryset.filter(resolved=False)
        
        # Search
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(error_type__icontains=search) |
                Q(error_message__icontains=search)
            )
        
        return queryset.select_related('api_key', 'model')


class TestAPIConnectionView(View):
    """Test API connection and list models."""
    
    def post(self, request, pk):
        api_key = get_object_or_404(APIKey, pk=pk)
        
        try:
            key = api_key.get_api_key()
            client = GeminiAPIClient(key, api_key.name)
            
            models, error = client.list_models()
            
            if error:
                messages.error(request, f'Error: {error}')
            else:
                messages.success(
                    request,
                    f'Connection successful! Found {len(models)} models.'
                )
            
        except Exception as e:
            messages.error(request, f'Exception: {str(e)}')
        
        return redirect('api_keys')

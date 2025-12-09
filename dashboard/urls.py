"""
URL configuration for dashboard app.
"""
from django.urls import path
from . import views
from .chat_views import TestChatView

urlpatterns = [
    # Main dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # API Keys
    path('api-keys/', views.APIKeyListView.as_view(), name='api_keys'),
    path('api-keys/add/', views.AddAPIKeyView.as_view(), name='add_api_key'),
    path('api-keys/<int:pk>/delete/', views.DeleteAPIKeyView.as_view(), name='delete_api_key'),
    path('api-keys/<int:pk>/test/', views.TestAPIConnectionView.as_view(), name='test_api_connection'),
    
    # Model Access
    path('model-access/', views.ModelAccessView.as_view(), name='model_access'),
    
    # Quota Status
    path('quota-status/', views.QuotaStatusView.as_view(), name='quota_status'),
    path('exhausted-quotas/', views.ExhaustedQuotaView.as_view(), name='exhausted_quotas'),
    
    # Usage Charts
    path('usage-charts/', views.UsageChartsView.as_view(), name='usage_charts'),
    path('api/usage-data/', views.UsageChartsDataView.as_view(), name='usage_charts_data'),
    
    # Error Logs
    path('error-logs/', views.ErrorLogsView.as_view(), name='error_logs'),
    
    # Test Chat
    path('test-chat/', TestChatView.as_view(), name='test_chat'),
]

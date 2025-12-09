"""
Management command to sync Gemini models for all API keys.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from dashboard.models import APIKey, GeminiModel, ModelAccess
from dashboard.gemini_client import GeminiAPIClient
from django.conf import settings


class Command(BaseCommand):
    help = 'Sync available Gemini models for all API keys'
    
    def handle(self, *args, **options):
        self.stdout.write('Starting model sync...\n')
        
        api_keys = APIKey.objects.filter(is_active=True)
        
        if not api_keys.exists():
            self.stdout.write(self.style.WARNING('No active API keys found.'))
            return
        
        total_models_synced = 0
        
        for api_key in api_keys:
            self.stdout.write(f'\nProcessing API key: {api_key.name}')
            
            try:
                # Get actual API key
                key = api_key.get_api_key()
                client = GeminiAPIClient(key, api_key.name)
                
                # Fetch available models
                models, error = client.list_models()
                
                if error:
                    self.stdout.write(
                        self.style.ERROR(f'  Error fetching models: {error}')
                    )
                    continue
                
                self.stdout.write(
                    self.style.SUCCESS(f'  Found {len(models)} models')
                )
                
                # Process each model
                for model_data in models:
                    model_name = model_data['name']
                    
                    # Create or update model
                    model, created = GeminiModel.objects.get_or_create(
                        model_name=model_name,
                        defaults={
                            'display_name': model_data['display_name'],
                            'description': model_data.get('description', ''),
                        }
                    )
                    
                    if not created:
                        # Update existing model
                        model.display_name = model_data['display_name']
                        model.description = model_data.get('description', '')
                        model.updated_at = timezone.now()
                        model.save()
                    
                    # Set default rate limits if not set
                    if not model.max_rpm:
                        defaults = settings.GEMINI_DEFAULT_RATE_LIMITS.get(
                            model_name, {}
                        )
                        if defaults:
                            model.max_rpm = defaults.get('rpm')
                            model.max_tpm = defaults.get('tpm')
                            model.max_rpd = defaults.get('rpd')
                            model.save()
                    
                    # Determine capabilities from generation methods
                    generation_methods = model_data.get('supported_generation_methods', [])
                    if 'generateContent' in generation_methods:
                        model.supports_text = True
                    
                    # Check if supports images (heuristic)
                    if 'vision' in model_name.lower():
                        model.supports_images = True
                    
                    model.save()
                    
                    # Test if this API key can access this model
                    can_access, access_error = client.test_model_access(model_name)
                    
                    # Create or update model access
                    model_access, _ = ModelAccess.objects.get_or_create(
                        api_key=api_key,
                        model=model,
                        defaults={'can_access': can_access}
                    )
                    
                    if model_access.can_access != can_access:
                        model_access.can_access = can_access
                        model_access.save()
                    
                    status_icon = '✓' if can_access else '✗'
                    self.stdout.write(f'  {status_icon} {model_name}')
                    
                    total_models_synced += 1
                
                # Update last checked time
                api_key.last_checked = timezone.now()
                api_key.save()
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'  Exception: {str(e)}')
                )
                continue
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Sync complete! Processed {total_models_synced} models.')
        )

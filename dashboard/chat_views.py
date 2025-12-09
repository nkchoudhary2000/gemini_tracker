"""
Chat view for testing Gemini models interactively.
"""
from django.shortcuts import render
from django.views import View
from django.http import JsonResponse
from django.utils import timezone
import json
import time

from .models import APIKey, GeminiModel, UsageLog
from .gemini_client import GeminiAPIClient


class TestChatView(View):
    """Interactive chat interface to test Gemini models."""
    
    def get(self, request):
        """Display the chat interface."""
        # Get all active API keys
        api_keys = APIKey.objects.filter(is_active=True)
        
        # Get all available models
        models = GeminiModel.objects.filter(is_available=True).order_by('display_name')
        
        context = {
            'api_keys': api_keys,
            'models': models,
        }
        
        return render(request, 'dashboard/test_chat.html', context)
    
    def post(self, request):
        """Handle chat message submission or model availability check."""
        try:
            data = json.loads(request.body)
            action = data.get('action', 'chat')
            
            if action == 'check_models':
                return self.check_available_models(request, data)
            else:
                return self.handle_chat(request, data)
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def check_available_models(self, request, data):
        """Check which models are available (not rate limited)."""
        api_key_id = data.get('api_key_id')
        
        if not api_key_id:
            return JsonResponse({'error': 'API key is required'}, status=400)
        
        try:
            # Get API key
            api_key = APIKey.objects.get(id=api_key_id, is_active=True)
            key = api_key.get_api_key()
            
            # Get all available models (limit to text generation models)
            all_models = GeminiModel.objects.filter(is_available=True).exclude(
                model_name__icontains='embedding'
            ).exclude(
                model_name__icontains='imagen'
            ).order_by('display_name')
            
            available_models = []
            
            # Test each model with a simple request
            import google.generativeai as genai
            genai.configure(api_key=key)
            
            for model in all_models:
                try:
                    # Try to generate content with a simple prompt
                    gemini_model = genai.GenerativeModel(model.model_name)
                    response = gemini_model.generate_content("Hi", 
                        generation_config={'max_output_tokens': 5})
                    
                    # If successful, add to available list
                    if response:
                        available_models.append({
                            'model_name': model.model_name,
                            'display_name': model.display_name
                        })
                        
                except Exception as e:
                    # Skip models that are rate limited or have errors
                    error_msg = str(e).lower()
                    if '429' not in error_msg and 'quota' not in error_msg:
                        # Log non-quota errors for debugging
                        print(f"Model {model.model_name} error: {e}")
                    continue
            
            return JsonResponse({
                'success': True,
                'available_models': available_models,
                'total_checked': all_models.count(),
                'total_available': len(available_models)
            })
            
        except APIKey.DoesNotExist:
            return JsonResponse({'error': 'API key not found'}, status=404)
    
    def handle_chat(self, request, data):
        """Handle chat message submission."""
        api_key_id = data.get('api_key_id')
        model_name = data.get('model_name')
        message = data.get('message', '').strip()
        
        if not api_key_id or not model_name or not message:
            return JsonResponse({
                'error': 'API key, model, and message are required'
            }, status=400)
        
        try:
            # Get API key
            api_key = APIKey.objects.get(id=api_key_id, is_active=True)
            key = api_key.get_api_key()
            
            # Get model
            model = GeminiModel.objects.get(model_name=model_name)
            
            # Create Gemini client
            import google.generativeai as genai
            genai.configure(api_key=key)
            
            # Generate response
            start_time = time.time()
            gemini_model = genai.GenerativeModel(model_name)
            
            try:
                response = gemini_model.generate_content(message)
                response_time = int((time.time() - start_time) * 1000)
                
                # Extract response text
                response_text = response.text if hasattr(response, 'text') else str(response)
                
                # Count tokens (approximate)
                prompt_tokens = len(message.split())
                completion_tokens = len(response_text.split())
                total_tokens = prompt_tokens + completion_tokens
                
                # Log the usage
                UsageLog.objects.create(
                    api_key=api_key,
                    model=model,
                    status='success',
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    total_tokens=total_tokens,
                    response_time_ms=response_time
                )
                
                return JsonResponse({
                    'success': True,
                    'response': response_text,
                    'tokens': total_tokens,
                    'response_time': response_time
                })
                
            except Exception as e:
                response_time = int((time.time() - start_time) * 1000)
                error_msg = str(e)
                
                # Determine error status
                if '429' in error_msg or 'quota' in error_msg.lower():
                    status = 'rate_limit'
                else:
                    status = 'error'
                
                # Log the error
                UsageLog.objects.create(
                    api_key=api_key,
                    model=model,
                    status=status,
                    response_time_ms=response_time,
                    error_message=error_msg,
                    error_type=type(e).__name__
                )
                
                return JsonResponse({
                    'success': False,
                    'error': error_msg
                }, status=500)
        
        except APIKey.DoesNotExist:
            return JsonResponse({'error': 'API key not found'}, status=404)
        except GeminiModel.DoesNotExist:
            return JsonResponse({'error': 'Model not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

"""
Gemini API client wrapper with error handling and logging.
"""
import google.generativeai as genai
import time
import traceback
from typing import Dict, List, Optional, Tuple
from django.utils import timezone
from .logging_handler import log_api_request


class GeminiAPIClient:
    """Wrapper for Gemini API with comprehensive error handling and logging."""
    
    def __init__(self, api_key: str, api_key_name: str = "Unknown"):
        """
        Initialize Gemini API client.
        
        Args:
            api_key: Gemini API key
            api_key_name: Friendly name for logging
        """
        self.api_key = api_key
        self.api_key_name = api_key_name
        genai.configure(api_key=api_key)
    
    def list_models(self) -> Tuple[List[Dict], Optional[str]]:
        """
        List all available models for this API key.
        
        Returns:
            Tuple of (list of model dicts, error message if any)
        """
        start_time = time.time()
        try:
            models = []
            for model in genai.list_models():
                model_info = {
                    'name': model.name.replace('models/', ''),
                    'display_name': model.display_name,
                    'description': model.description or '',
                    'supported_generation_methods': model.supported_generation_methods,
                }
                models.append(model_info)
            
            response_time = int((time.time() - start_time) * 1000)
            log_api_request(
                self.api_key_name,
                'list_models',
                'success',
                {'response_time_ms': response_time, 'count': len(models)}
            )
            
            return models, None
            
        except Exception as e:
            response_time = int((time.time() - start_time) * 1000)
            error_msg = str(e)
            error_type = type(e).__name__
            
            # Determine status based on error type
            status = 'error'
            if '429' in error_msg or 'rate limit' in error_msg.lower():
                status = 'rate_limit'
            elif 'quota' in error_msg.lower():
                status = 'quota_exceeded'
            
            log_api_request(
                self.api_key_name,
                'list_models',
                status,
                {
                    'response_time_ms': response_time,
                    'error': f"{error_type}: {error_msg}"
                }
            )
            
            return [], error_msg
    
    def get_model(self, model_name: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Get detailed information about a specific model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Tuple of (model info dict, error message if any)
        """
        start_time = time.time()
        try:
            model = genai.get_model(f'models/{model_name}')
            
            model_info = {
                'name': model.name.replace('models/', ''),
                'display_name': model.display_name,
                'description': model.description or '',
                'input_token_limit': getattr(model, 'input_token_limit', None),
                'output_token_limit': getattr(model, 'output_token_limit', None),
                'supported_generation_methods': model.supported_generation_methods,
                'temperature': getattr(model, 'temperature', None),
                'top_p': getattr(model, 'top_p', None),
                'top_k': getattr(model, 'top_k', None),
            }
            
            response_time = int((time.time() - start_time) * 1000)
            log_api_request(
                self.api_key_name,
                model_name,
                'success',
                {'response_time_ms': response_time}
            )
            
            return model_info, None
            
        except Exception as e:
            response_time = int((time.time() - start_time) * 1000)
            error_msg = str(e)
            error_type = type(e).__name__
            
            status = 'error'
            if '429' in error_msg or 'rate limit' in error_msg.lower():
                status = 'rate_limit'
            elif 'quota' in error_msg.lower():
                status = 'quota_exceeded'
            
            log_api_request(
                self.api_key_name,
                model_name,
                status,
                {
                    'response_time_ms': response_time,
                    'error': f"{error_type}: {error_msg}"
                }
            )
            
            return None, error_msg
    
    def test_model_access(self, model_name: str) -> Tuple[bool, Optional[str]]:
        """
        Test if the API key can access a specific model.
        
        Args:
            model_name: Name of the model to test
            
        Returns:
            Tuple of (can_access boolean, error message if any)
        """
        start_time = time.time()
        try:
            # Try to get the model - if successful, we have access
            model = genai.GenerativeModel(model_name)
            # Just initialize, don't make a request
            
            response_time = int((time.time() - start_time) * 1000)
            log_api_request(
                self.api_key_name,
                model_name,
                'success',
                {'response_time_ms': response_time, 'action': 'test_access'}
            )
            
            return True, None
            
        except Exception as e:
            response_time = int((time.time() - start_time) * 1000)
            error_msg = str(e)
            error_type = type(e).__name__
            
            # Some errors mean we don't have access
            if 'permission' in error_msg.lower() or 'not found' in error_msg.lower():
                log_api_request(
                    self.api_key_name,
                    model_name,
                    'no_access',
                    {
                        'response_time_ms': response_time,
                        'error': f"{error_type}: {error_msg}"
                    }
                )
                return False, error_msg
            
            # Other errors might be temporary
            status = 'error'
            if '429' in error_msg or 'rate limit' in error_msg.lower():
                status = 'rate_limit'
            
            log_api_request(
                self.api_key_name,
                model_name,
                status,
                {
                    'response_time_ms': response_time,
                    'error': f"{error_type}: {error_msg}"
                }
            )
            
            return False, error_msg
    
    @staticmethod
    def count_tokens(text: str, model_name: str = 'gemini-pro') -> int:
        """
        Estimate token count for text.
        Note: This is an approximation. Actual token count may vary.
        
        Args:
            text: Text to count tokens for
            model_name: Model to use for counting
            
        Returns:
            Estimated token count
        """
        try:
            model = genai.GenerativeModel(model_name)
            result = model.count_tokens(text)
            return result.total_tokens
        except Exception:
            # Fallback: rough estimate (1 token ≈ 4 characters)
            return len(text) // 4
    
    @staticmethod
    def parse_error(error: Exception) -> Dict:
        """
        Parse exception into structured error information.
        
        Args:
            error: Exception object
            
        Returns:
            Dictionary with error details
        """
        error_msg = str(error)
        error_type = type(error).__name__
        
        # Determine HTTP status code if available
        http_status = None
        if hasattr(error, 'status_code'):
            http_status = error.status_code
        elif '429' in error_msg:
            http_status = 429
        elif '403' in error_msg:
            http_status = 403
        elif '401' in error_msg:
            http_status = 401
        elif '500' in error_msg:
            http_status = 500
        
        # Categorize error
        if http_status == 429 or 'rate limit' in error_msg.lower():
            category = 'rate_limit'
            severity = 'medium'
        elif 'quota' in error_msg.lower() or 'exceeded' in error_msg.lower():
            category = 'quota_exceeded'
            severity = 'high'
        elif http_status in [401, 403]:
            category = 'authentication'
            severity = 'high'
        elif 'permission' in error_msg.lower():
            category = 'permission'
            severity = 'medium'
        elif 'not found' in error_msg.lower():
            category = 'not_found'
            severity = 'low'
        else:
            category = 'error'
            severity = 'medium'
        
        return {
            'error_type': error_type,
            'error_message': error_msg,
            'http_status_code': http_status,
            'category': category,
            'severity': severity,
            'stack_trace': traceback.format_exc(),
        }

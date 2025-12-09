"""
Custom logging handler for daily rotating log files.
"""
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from django.conf import settings


class DailyRotatingFileHandler(logging.Handler):
    """
    Custom handler that creates a new log file each day.
    Format: gemini_usage_YYYY-MM-DD.log
    """
    
    def __init__(self, filename, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_filename = filename
        self.log_dir = Path(filename).parent
        self.log_dir.mkdir(exist_ok=True, parents=True)
        self.current_date = None
        self.current_file = None
        self._open_file()
    
    def _open_file(self):
        """Open a new log file for the current date."""
        today = datetime.now().date()
        if self.current_date != today:
            if self.current_file:
                self.current_file.close()
            
            self.current_date = today
            filename = f"{self.base_filename}_{today.strftime('%Y-%m-%d')}.log"
            self.current_file = open(filename, 'a', encoding='utf-8')
            
            # Clean old logs
            self._cleanup_old_logs()
    
    def _cleanup_old_logs(self):
        """Remove log files older than retention period."""
        try:
            retention_days = getattr(settings, 'LOG_RETENTION_DAYS', 90)
            cutoff_date = datetime.now() - timedelta(days=retention_days)
            
            for log_file in self.log_dir.glob('gemini_usage_*.log'):
                # Extract date from filename
                try:
                    date_str = log_file.stem.split('_')[-1]
                    file_date = datetime.strptime(date_str, '%Y-%m-%d')
                    if file_date < cutoff_date:
                        log_file.unlink()
                except (ValueError, IndexError):
                    continue
        except Exception as e:
            # Don't fail if cleanup fails
            pass
    
    def emit(self, record):
        """Emit a log record."""
        try:
            self._open_file()
            msg = self.format(record)
            self.current_file.write(msg + '\n')
            self.current_file.flush()
        except Exception:
            self.handleError(record)
    
    def close(self):
        """Close the current log file."""
        if self.current_file:
            self.current_file.close()
            self.current_file = None
        super().close()


def log_api_request(api_key_name, model_name, status, details=None):
    """
    Helper function to log API requests.
    
    Args:
        api_key_name: Name of the API key
        model_name: Gemini model name
        status: success, error, rate_limit, etc.
        details: Optional dictionary with additional details
    """
    logger = logging.getLogger('gemini_api')
    
    details = details or {}
    tokens = details.get('tokens', 0)
    response_time = details.get('response_time_ms', 0)
    error = details.get('error', '')
    
    log_message = f"API_KEY={api_key_name} | MODEL={model_name} | STATUS={status}"
    
    if tokens:
        log_message += f" | TOKENS={tokens}"
    if response_time:
        log_message += f" | RESPONSE_TIME={response_time}ms"
    if error:
        log_message += f" | ERROR={error}"
    
    if status == 'success':
        logger.info(log_message)
    elif status in ['rate_limit', 'quota_exceeded']:
        logger.warning(log_message)
    else:
        logger.error(log_message)

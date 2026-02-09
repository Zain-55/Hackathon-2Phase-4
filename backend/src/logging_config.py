import logging
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime, timezone

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Configure the root logger
def setup_logging():
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create file handler for general logs
    general_log_file = os.path.join(logs_dir, 'app.log')
    general_handler = RotatingFileHandler(
        general_log_file, maxBytes=10*1024*1024, backupCount=5  # 10MB per file, keep 5 backups
    )
    general_handler.setLevel(logging.INFO)
    general_handler.setFormatter(formatter)

    # Create file handler for security events
    security_log_file = os.path.join(logs_dir, 'security.log')
    security_handler = RotatingFileHandler(
        security_log_file, maxBytes=10*1024*1024, backupCount=5  # 10MB per file, keep 5 backups
    )
    security_handler.setLevel(logging.WARNING)  # Log security events (warnings and errors)
    security_handler.setFormatter(formatter)

    # Create console handler for development
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)

    # Configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(general_handler)
    root_logger.addHandler(security_handler)
    root_logger.addHandler(console_handler)

    # Get loggers for specific modules
    security_logger = logging.getLogger('security')
    security_logger.setLevel(logging.INFO)
    security_logger.addHandler(security_handler)
    security_logger.propagate = False  # Prevent duplicate logs

    return security_logger


def log_security_event(event_type: str, user_id: str = None, ip_address: str = None, details: dict = None):
    """Log a security event to the security log file"""
    security_logger = logging.getLogger('security')
    event_data = {
        'event_type': event_type,
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'user_id': user_id,
        'ip_address': ip_address,
        'details': details
    }
    security_logger.warning(f"SECURITY EVENT: {event_data}")


def log_user_action(action: str, user_id: str, resource: str = None, success: bool = True):
    """Log a user action for audit purposes"""
    security_logger = logging.getLogger('security')
    action_data = {
        'action': action,
        'user_id': user_id,
        'resource': resource,
        'success': success,
        'timestamp': datetime.now(timezone.utc).isoformat()
    }
    log_level = logging.INFO if success else logging.WARNING
    security_logger.log(log_level, f"USER ACTION: {action_data}")
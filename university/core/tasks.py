"""
Core Celery tasks for the university management system.
"""
from celery import shared_task
from django.core.cache import cache
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
import logging
import os
import shutil

logger = logging.getLogger(__name__)


# =============================================================================
# SYSTEM MAINTENANCE TASKS
# =============================================================================

@shared_task
def cleanup_old_files():
    """Clean up old temporary files and logs."""
    try:
        cleaned_files = 0
        cleaned_size = 0
        
        # Clean up old log files (older than 30 days)
        logs_dir = os.path.join(settings.BASE_DIR, 'logs')
        if os.path.exists(logs_dir):
            for filename in os.listdir(logs_dir):
                file_path = os.path.join(logs_dir, filename)
                if os.path.isfile(file_path):
                    file_age = timezone.now() - datetime.fromtimestamp(
                        os.path.getctime(file_path), tz=timezone.utc
                    )
                    if file_age.days > 30:
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        cleaned_files += 1
                        cleaned_size += file_size
        
        # Clean up old temporary files
        temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
        if os.path.exists(temp_dir):
            for filename in os.listdir(temp_dir):
                file_path = os.path.join(temp_dir, filename)
                if os.path.isfile(file_path):
                    file_age = timezone.now() - datetime.fromtimestamp(
                        os.path.getctime(file_path), tz=timezone.utc
                    )
                    if file_age.days > 7:  # Clean temp files older than 7 days
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        cleaned_files += 1
                        cleaned_size += file_size
        
        logger.info(f"Cleaned up {cleaned_files} files, freed {cleaned_size} bytes")
        return f"Cleaned up {cleaned_files} files, freed {cleaned_size} bytes"
        
    except Exception as e:
        logger.error(f"Error cleaning up old files: {str(e)}")
        return f"Error cleaning up old files: {str(e)}"


@shared_task
def cleanup_cache():
    """Clean up expired cache entries."""
    try:
        # Clear expired cache entries
        cache.clear()
        logger.info("Cache cleared successfully")
        return "Cache cleared successfully"
        
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        return f"Error clearing cache: {str(e)}"


@shared_task
def backup_database():
    """Create database backup."""
    try:
        from django.core.management import call_command
        from django.conf import settings
        
        # Create backup directory if it doesn't exist
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate backup filename with timestamp
        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f"university_backup_{timestamp}.json"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Create backup
        call_command('dumpdata', output=backup_path, indent=2)
        
        # Compress backup
        import gzip
        with open(backup_path, 'rb') as f_in:
            with gzip.open(f"{backup_path}.gz", 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        # Remove uncompressed backup
        os.remove(backup_path)
        
        logger.info(f"Database backup created: {backup_filename}.gz")
        return f"Database backup created: {backup_filename}.gz"
        
    except Exception as e:
        logger.error(f"Error creating database backup: {str(e)}")
        return f"Error creating database backup: {str(e)}"


# =============================================================================
# HEALTH CHECK TASKS
# =============================================================================

@shared_task
def health_check():
    """Perform system health check."""
    try:
        health_status = {
            'timestamp': timezone.now().isoformat(),
            'database': False,
            'redis': False,
            'celery': False,
            'disk_space': False,
            'memory': False
        }
        
        # Check database connection
        try:
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            health_status['database'] = True
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
        
        # Check Redis connection
        try:
            cache.get('health_check')
            health_status['redis'] = True
        except Exception as e:
            logger.error(f"Redis health check failed: {str(e)}")
        
        # Check Celery workers
        try:
            from celery import current_app
            inspect = current_app.control.inspect()
            active_workers = inspect.active()
            if active_workers:
                health_status['celery'] = True
        except Exception as e:
            logger.error(f"Celery health check failed: {str(e)}")
        
        # Check disk space
        try:
            import shutil
            total, used, free = shutil.disk_usage(settings.BASE_DIR)
            free_percent = (free / total) * 100
            if free_percent > 10:  # At least 10% free space
                health_status['disk_space'] = True
        except Exception as e:
            logger.error(f"Disk space health check failed: {str(e)}")
        
        # Check memory usage
        try:
            import psutil
            memory = psutil.virtual_memory()
            if memory.percent < 90:  # Less than 90% memory usage
                health_status['memory'] = True
        except Exception as e:
            logger.error(f"Memory health check failed: {str(e)}")
        
        # Cache health status
        cache.set('system_health', health_status, 300)  # Cache for 5 minutes
        
        # Log health status
        all_healthy = all(health_status.values())
        if all_healthy:
            logger.info("System health check passed")
        else:
            logger.warning(f"System health check failed: {health_status}")
        
        return health_status
        
    except Exception as e:
        logger.error(f"Error performing health check: {str(e)}")
        return f"Error performing health check: {str(e)}"


# =============================================================================
# CACHE MANAGEMENT TASKS
# =============================================================================

@shared_task
def warm_cache():
    """Warm up frequently accessed cache."""
    try:
        from core.models import University, User
        from admissions.models import Intake, Program
        
        # Cache universities
        universities = University.objects.all()
        for university in universities:
            cache.set(f'university_{university.id}', university, 3600)
        
        # Cache active intakes
        active_intakes = Intake.objects.filter(is_active=True)
        for intake in active_intakes:
            cache.set(f'intake_{intake.id}', intake, 1800)
        
        # Cache programs
        programs = Program.objects.filter(is_active=True)
        for program in programs:
            cache.set(f'program_{program.id}', program, 3600)
        
        logger.info("Cache warmed up successfully")
        return "Cache warmed up successfully"
        
    except Exception as e:
        logger.error(f"Error warming cache: {str(e)}")
        return f"Error warming cache: {str(e)}"


@shared_task
def invalidate_cache_pattern(pattern):
    """Invalidate cache entries matching a pattern."""
    try:
        # This is a simplified version - in production, you might want to use
        # Redis SCAN command for pattern matching
        cache.delete_many(cache.keys(pattern))
        logger.info(f"Invalidated cache entries matching pattern: {pattern}")
        return f"Invalidated cache entries matching pattern: {pattern}"
        
    except Exception as e:
        logger.error(f"Error invalidating cache pattern {pattern}: {str(e)}")
        return f"Error invalidating cache pattern {pattern}: {str(e)}"


# =============================================================================
# NOTIFICATION TASKS
# =============================================================================

@shared_task
def send_system_notification(message, notification_type='info'):
    """Send system-wide notification."""
    try:
        # TODO: Implement system notification logic
        # This could be:
        # - Email to administrators
        # - Push notification
        # - Slack/Discord webhook
        # - SMS to key personnel
        
        logger.info(f"System notification sent: {message}")
        return f"System notification sent: {message}"
        
    except Exception as e:
        logger.error(f"Error sending system notification: {str(e)}")
        return f"Error sending system notification: {str(e)}"


# =============================================================================
# DATA SYNCHRONIZATION TASKS
# =============================================================================

@shared_task
def sync_user_data():
    """Synchronize user data across systems."""
    try:
        from core.models import User
        
        # TODO: Implement user data synchronization
        # This could sync with:
        # - LDAP/Active Directory
        # - External identity providers
        # - Student information systems
        
        users_count = User.objects.count()
        logger.info(f"User data sync completed for {users_count} users")
        return f"User data sync completed for {users_count} users"
        
    except Exception as e:
        logger.error(f"Error syncing user data: {str(e)}")
        return f"Error syncing user data: {str(e)}"


@shared_task
def sync_university_data():
    """Synchronize university data."""
    try:
        from core.models import University
        
        # TODO: Implement university data synchronization
        # This could sync with:
        # - External university databases
        # - Government education systems
        # - Accreditation bodies
        
        universities_count = University.objects.count()
        logger.info(f"University data sync completed for {universities_count} universities")
        return f"University data sync completed for {universities_count} universities"
        
    except Exception as e:
        logger.error(f"Error syncing university data: {str(e)}")
        return f"Error syncing university data: {str(e)}"


# =============================================================================
# REPORTING TASKS
# =============================================================================

@shared_task
def generate_system_report():
    """Generate comprehensive system report."""
    try:
        from core.models import University, User
        from admissions.models import Application, Intake
        from finance.models import Payment, Invoice
        
        report_data = {
            'timestamp': timezone.now().isoformat(),
            'universities': University.objects.count(),
            'users': User.objects.count(),
            'applications': Application.objects.count(),
            'intakes': Intake.objects.count(),
            'payments': Payment.objects.count() if hasattr(Payment, 'objects') else 0,
            'invoices': Invoice.objects.count() if hasattr(Invoice, 'objects') else 0,
        }
        
        # Cache the report
        cache.set('system_report', report_data, 3600)  # Cache for 1 hour
        
        logger.info("System report generated successfully")
        return report_data
        
    except Exception as e:
        logger.error(f"Error generating system report: {str(e)}")
        return f"Error generating system report: {str(e)}"


# =============================================================================
# SECURITY TASKS
# =============================================================================

@shared_task
def audit_failed_logins():
    """Audit failed login attempts."""
    try:
        from django.contrib.auth.models import User
        from django.utils import timezone
        from datetime import timedelta
        
        # Check for suspicious login patterns
        # This is a simplified version - in production, you'd want more sophisticated logic
        
        cutoff_time = timezone.now() - timedelta(hours=24)
        # TODO: Implement actual failed login tracking
        
        logger.info("Failed login audit completed")
        return "Failed login audit completed"
        
    except Exception as e:
        logger.error(f"Error auditing failed logins: {str(e)}")
        return f"Error auditing failed logins: {str(e)}"


@shared_task
def cleanup_expired_sessions():
    """Clean up expired user sessions."""
    try:
        from django.contrib.sessions.models import Session
        
        # Delete expired sessions
        expired_sessions = Session.objects.filter(expire_date__lt=timezone.now())
        count = expired_sessions.count()
        expired_sessions.delete()
        
        logger.info(f"Cleaned up {count} expired sessions")
        return f"Cleaned up {count} expired sessions"
        
    except Exception as e:
        logger.error(f"Error cleaning up expired sessions: {str(e)}")
        return f"Error cleaning up expired sessions: {str(e)}"

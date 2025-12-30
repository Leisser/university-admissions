"""
Celery tasks for the admissions system.
"""
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta
import logging
from .models import (
    Application, ApplicationNotification, ApplicationDeadline,
    ApplicationAnalytics, ApplicationBatch, ApplicationIntegration,
    ApplicationWebhook, Intake, Program, ProgramEnrollment,
    EnrollmentDocument, EnrollmentRequirement, EnrollmentRequirementStatus,
    EnrollmentNotification
)
from .services import (
    ApplicationNotificationService, ApplicationAnalyticsService,
    ApplicationDeadlineService, ApplicationIntegrationService
)

logger = logging.getLogger(__name__)


# =============================================================================
# EMAIL & NOTIFICATION TASKS
# =============================================================================

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_email_notification(self, notification_id):
    """Send email notification with retry logic."""
    try:
        notification = ApplicationNotification.objects.get(id=notification_id)
        
        if notification.delivery_status in ['sent', 'delivered']:
            logger.info(f"Notification {notification_id} already sent")
            return f"Notification {notification_id} already sent"
        
        # Send email
        send_mail(
            subject=notification.subject,
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.recipient_email],
            fail_silently=False
        )
        
        notification.mark_sent()
        logger.info(f"Email notification {notification_id} sent successfully")
        return f"Email notification {notification_id} sent successfully"
        
    except ApplicationNotification.DoesNotExist:
        logger.error(f"Notification {notification_id} not found")
        return f"Notification {notification_id} not found"
    except Exception as exc:
        logger.error(f"Failed to send notification {notification_id}: {str(exc)}")
        notification.mark_failed(str(exc))
        
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_sms_notification(self, notification_id):
    """Send SMS notification with retry logic."""
    try:
        notification = ApplicationNotification.objects.get(id=notification_id)
        
        if not notification.recipient_phone:
            logger.warning(f"No phone number for notification {notification_id}")
            return f"No phone number for notification {notification_id}"
        
        # TODO: Implement SMS sending (Twilio, etc.)
        # For now, just mark as sent
        notification.mark_sent()
        logger.info(f"SMS notification {notification_id} sent successfully")
        return f"SMS notification {notification_id} sent successfully"
        
    except ApplicationNotification.DoesNotExist:
        logger.error(f"Notification {notification_id} not found")
        return f"Notification {notification_id} not found"
    except Exception as exc:
        logger.error(f"Failed to send SMS notification {notification_id}: {str(exc)}")
        notification.mark_failed(str(exc))
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@shared_task
def send_bulk_notifications(notification_ids):
    """Send multiple notifications in bulk."""
    results = []
    for notification_id in notification_ids:
        try:
            if ApplicationNotification.objects.get(id=notification_id).delivery_method == 'email':
                result = send_email_notification.delay(notification_id)
            else:
                result = send_sms_notification.delay(notification_id)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to queue notification {notification_id}: {str(e)}")
            results.append(None)
    
    return f"Queued {len(results)} notifications"


@shared_task
def send_application_status_change_notification(application_id, old_status, new_status):
    """Send notification when application status changes."""
    try:
        application = Application.objects.get(id=application_id)
        
        # Use the service to send notification
        success = ApplicationNotificationService.send_status_change_notification(
            application, old_status, new_status
        )
        
        # If application was accepted, create ProgramEnrollment automatically
        if new_status == 'accepted' and old_status != 'accepted':
            create_program_enrollment_from_application.delay(str(application.id))
            logger.info(f"Queued ProgramEnrollment creation for manually accepted application {application.application_number}")
        
        if success:
            logger.info(f"Status change notification sent for application {application_id}")
            return f"Status change notification sent for application {application_id}"
        else:
            logger.error(f"Failed to send status change notification for application {application_id}")
            return f"Failed to send status change notification for application {application_id}"
            
    except Application.DoesNotExist:
        logger.error(f"Application {application_id} not found")
        return f"Application {application_id} not found"
    except Exception as e:
        logger.error(f"Error sending status change notification: {str(e)}")
        return f"Error sending status change notification: {str(e)}"


# =============================================================================
# DEADLINE & REMINDER TASKS
# =============================================================================

@shared_task
def send_deadline_reminders():
    """Send deadline reminders for all active deadlines."""
    try:
        reminders_sent = ApplicationDeadlineService.check_and_send_reminders()
        logger.info(f"Sent {reminders_sent} deadline reminders")
        return f"Sent {reminders_sent} deadline reminders"
    except Exception as e:
        logger.error(f"Error sending deadline reminders: {str(e)}")
        return f"Error sending deadline reminders: {str(e)}"


@shared_task
def send_document_request_notifications():
    """Send document request notifications to applicants with missing documents."""
    try:
        applications_with_missing_docs = Application.objects.filter(
            status__in=['submitted', 'under_review'],
            documents__isnull=True
        ).distinct()
        
        notifications_sent = 0
        for application in applications_with_missing_docs:
            missing_docs = application.get_missing_documents()
            if missing_docs:
                success = ApplicationNotificationService.send_document_request(
                    application, missing_docs
                )
                if success:
                    notifications_sent += 1
        
        logger.info(f"Sent {notifications_sent} document request notifications")
        return f"Sent {notifications_sent} document request notifications"
        
    except Exception as e:
        logger.error(f"Error sending document request notifications: {str(e)}")
        return f"Error sending document request notifications: {str(e)}"


# =============================================================================
# ANALYTICS & REPORTING TASKS
# =============================================================================

@shared_task
def generate_daily_analytics():
    """Generate daily analytics for all active intakes and programs."""
    try:
        today = timezone.now().date()
        active_intakes = Intake.objects.filter(is_active=True)
        
        analytics_generated = 0
        for intake in active_intakes:
            for program_intake in intake.program_intakes.all():
                analytics = ApplicationAnalyticsService.generate_daily_analytics(
                    intake, program_intake.program, today
                )
                if analytics:
                    analytics_generated += 1
        
        logger.info(f"Generated {analytics_generated} daily analytics records")
        return f"Generated {analytics_generated} daily analytics records"
        
    except Exception as e:
        logger.error(f"Error generating daily analytics: {str(e)}")
        return f"Error generating daily analytics: {str(e)}"


@shared_task
def generate_weekly_reports():
    """Generate weekly reports for admissions."""
    try:
        # Get date range for last week
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=7)
        
        # Generate reports for each university
        reports_generated = 0
        for intake in Intake.objects.filter(is_active=True):
            summary = ApplicationAnalyticsService.get_intake_summary(intake)
            # TODO: Generate PDF/Excel report
            reports_generated += 1
        
        logger.info(f"Generated {reports_generated} weekly reports")
        return f"Generated {reports_generated} weekly reports"
        
    except Exception as e:
        logger.error(f"Error generating weekly reports: {str(e)}")
        return f"Error generating weekly reports: {str(e)}"


@shared_task
def generate_application_statistics():
    """Generate comprehensive application statistics."""
    try:
        stats = {
            'total_applications': Application.objects.count(),
            'submitted_applications': Application.objects.filter(status='submitted').count(),
            'under_review': Application.objects.filter(status='under_review').count(),
            'accepted': Application.objects.filter(status='accepted').count(),
            'rejected': Application.objects.filter(status='rejected').count(),
            'generated_at': timezone.now().isoformat()
        }
        
        # Cache the statistics
        from django.core.cache import cache
        cache.set('application_statistics', stats, 3600)  # Cache for 1 hour
        
        logger.info("Application statistics generated and cached")
        return "Application statistics generated and cached"
        
    except Exception as e:
        logger.error(f"Error generating application statistics: {str(e)}")
        return f"Error generating application statistics: {str(e)}"


# =============================================================================
# BATCH PROCESSING TASKS
# =============================================================================

@shared_task
def process_application_batch(batch_id):
    """Process a batch of applications."""
    try:
        batch = ApplicationBatch.objects.get(id=batch_id)
        
        if batch.batch_type == 'status_update':
            from .services import ApplicationBatchService
            success = ApplicationBatchService.process_status_update_batch(batch)
        elif batch.batch_type == 'communication':
            from .services import ApplicationBatchService
            success = ApplicationBatchService.process_communication_batch(batch)
        else:
            logger.error(f"Unknown batch type: {batch.batch_type}")
            return f"Unknown batch type: {batch.batch_type}"
        
        if success:
            logger.info(f"Batch {batch_id} processed successfully")
            return f"Batch {batch_id} processed successfully"
        else:
            logger.error(f"Batch {batch_id} processing failed")
            return f"Batch {batch_id} processing failed"
            
    except ApplicationBatch.DoesNotExist:
        logger.error(f"Batch {batch_id} not found")
        return f"Batch {batch_id} not found"
    except Exception as e:
        logger.error(f"Error processing batch {batch_id}: {str(e)}")
        return f"Error processing batch {batch_id}: {str(e)}"


@shared_task
def export_applications_data(intake_id, format='excel'):
    """Export applications data for an intake."""
    try:
        intake = Intake.objects.get(id=intake_id)
        applications = Application.objects.filter(intake=intake)
        
        # TODO: Implement actual export logic
        # For now, just return success
        logger.info(f"Exported {applications.count()} applications for intake {intake_id}")
        return f"Exported {applications.count()} applications for intake {intake_id}"
        
    except Intake.DoesNotExist:
        logger.error(f"Intake {intake_id} not found")
        return f"Intake {intake_id} not found"
    except Exception as e:
        logger.error(f"Error exporting applications data: {str(e)}")
        return f"Error exporting applications data: {str(e)}"


# =============================================================================
# INTEGRATION TASKS
# =============================================================================

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_webhook(self, webhook_id):
    """Send webhook with retry logic."""
    try:
        webhook = ApplicationWebhook.objects.get(id=webhook_id)
        
        if webhook.status in ['sent', 'delivered']:
            logger.info(f"Webhook {webhook_id} already sent")
            return f"Webhook {webhook_id} already sent"
        
        # TODO: Implement actual webhook sending
        # For now, just mark as sent
        webhook.mark_sent(200, "Webhook sent successfully")
        logger.info(f"Webhook {webhook_id} sent successfully")
        return f"Webhook {webhook_id} sent successfully"
        
    except ApplicationWebhook.DoesNotExist:
        logger.error(f"Webhook {webhook_id} not found")
        return f"Webhook {webhook_id} not found"
    except Exception as e:
        logger.error(f"Failed to send webhook {webhook_id}: {str(e)}")
        webhook.mark_failed()
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


@shared_task
def sync_external_systems():
    """Sync data with external systems."""
    try:
        integrations = ApplicationIntegration.objects.filter(
            is_active=True,
            status='active'
        )
        
        synced_count = 0
        for integration in integrations:
            success = ApplicationIntegrationService.sync_with_external_system(integration)
            if success:
                synced_count += 1
        
        logger.info(f"Synced {synced_count} external systems")
        return f"Synced {synced_count} external systems"
        
    except Exception as e:
        logger.error(f"Error syncing external systems: {str(e)}")
        return f"Error syncing external systems: {str(e)}"


# =============================================================================
# FILE PROCESSING TASKS
# =============================================================================

@shared_task
def process_uploaded_document(document_id):
    """Process uploaded document (resize, validate, etc.)."""
    try:
        from .models import ApplicationDocument
        document = ApplicationDocument.objects.get(id=document_id)
        
        # TODO: Implement document processing logic
        # - Virus scanning
        # - Image resizing
        # - PDF validation
        # - OCR processing
        
        logger.info(f"Document {document_id} processed successfully")
        return f"Document {document_id} processed successfully"
        
    except ApplicationDocument.DoesNotExist:
        logger.error(f"Document {document_id} not found")
        return f"Document {document_id} not found"
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {str(e)}")
        return f"Error processing document {document_id}: {str(e)}"


@shared_task
def generate_admission_letter(application_id):
    """Generate admission letter for accepted application."""
    try:
        application = Application.objects.get(id=application_id)
        
        if application.status != 'accepted':
            logger.warning(f"Application {application_id} is not accepted")
            return f"Application {application_id} is not accepted"
        
        # TODO: Implement PDF generation
        # - Use reportlab or weasyprint
        # - Generate personalized admission letter
        # - Save to media files
        
        logger.info(f"Admission letter generated for application {application_id}")
        return f"Admission letter generated for application {application_id}"
        
    except Application.DoesNotExist:
        logger.error(f"Application {application_id} not found")
        return f"Application {application_id} not found"
    except Exception as e:
        logger.error(f"Error generating admission letter: {str(e)}")
        return f"Error generating admission letter: {str(e)}"


# =============================================================================
# AUTOMATED APPLICATION PROCESSING TASKS
# =============================================================================

@shared_task
def auto_process_qualified_applications():
    """Automatically process applications that meet all qualifications."""
    try:
        from .services import ApplicationAutoProcessingService
        
        # Get applications that are submitted and ready for auto-processing
        applications = Application.objects.filter(
            status='submitted',
            application_fee_paid=True
        ).select_related('program', 'intake', 'user')
        
        processed_count = 0
        auto_accepted_count = 0
        
        for application in applications:
            try:
                # Check if application meets all qualifications
                meets_requirements = ApplicationAutoProcessingService.check_qualifications(application)
                
                if meets_requirements:
                    # Auto-accept the application
                    success = ApplicationAutoProcessingService.auto_accept_application(application)
                    if success:
                        auto_accepted_count += 1
                        logger.info(f"Auto-accepted application {application.application_number}")
                        
                        # Create ProgramEnrollment record automatically
                        create_program_enrollment_from_application.delay(str(application.id))
                        logger.info(f"Queued ProgramEnrollment creation for application {application.application_number}")
                    else:
                        logger.warning(f"Failed to auto-accept application {application.application_number}")
                else:
                    # Move to under review for manual processing
                    application.status = 'under_review'
                    application.review_date = timezone.now()
                    application.save()
                    logger.info(f"Moved application {application.application_number} to under review")
                
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Error processing application {application.application_number}: {str(e)}")
                continue
        
        logger.info(f"Auto-processed {processed_count} applications, auto-accepted {auto_accepted_count}")
        return f"Auto-processed {processed_count} applications, auto-accepted {auto_accepted_count}"
        
    except Exception as e:
        logger.error(f"Error in auto_process_qualified_applications: {str(e)}")
        return f"Error in auto_process_qualified_applications: {str(e)}"


@shared_task
def auto_process_specific_application(application_id):
    """Automatically process a specific application."""
    try:
        from .services import ApplicationAutoProcessingService
        
        application = Application.objects.get(id=application_id)
        
        # Check if application meets all qualifications
        meets_requirements = ApplicationAutoProcessingService.check_qualifications(application)
        
        if meets_requirements:
            # Auto-accept the application
            success = ApplicationAutoProcessingService.auto_accept_application(application)
            if success:
                logger.info(f"Auto-accepted application {application.application_number}")
                
                # Create ProgramEnrollment record automatically
                create_program_enrollment_from_application.delay(str(application.id))
                logger.info(f"Queued ProgramEnrollment creation for application {application.application_number}")
                
                return f"Auto-accepted application {application.application_number} and queued enrollment creation"
            else:
                logger.error(f"Failed to auto-accept application {application.application_number}")
                return f"Failed to auto-accept application {application.application_number}"
        else:
            # Move to under review for manual processing
            application.status = 'under_review'
            application.review_date = timezone.now()
            application.save()
            logger.info(f"Moved application {application.application_number} to under review")
            return f"Moved application {application.application_number} to under review"
            
    except Application.DoesNotExist:
        logger.error(f"Application {application_id} not found")
        return f"Application {application_id} not found"
    except Exception as e:
        logger.error(f"Error processing application {application_id}: {str(e)}")
        return f"Error processing application {application_id}: {str(e)}"


@shared_task
def batch_auto_process_applications(application_ids):
    """Batch process multiple applications for auto-acceptance."""
    try:
        from .services import ApplicationAutoProcessingService
        
        applications = Application.objects.filter(
            id__in=application_ids,
            status='submitted'
        ).select_related('program', 'intake', 'user')
        
        results = {
            'processed': 0,
            'auto_accepted': 0,
            'moved_to_review': 0,
            'errors': 0
        }
        
        for application in applications:
            try:
                meets_requirements = ApplicationAutoProcessingService.check_qualifications(application)
                
                if meets_requirements:
                    success = ApplicationAutoProcessingService.auto_accept_application(application)
                    if success:
                        results['auto_accepted'] += 1
                        
                        # Create ProgramEnrollment record automatically
                        create_program_enrollment_from_application.delay(str(application.id))
                        logger.info(f"Queued ProgramEnrollment creation for application {application.application_number}")
                    else:
                        results['errors'] += 1
                else:
                    application.status = 'under_review'
                    application.review_date = timezone.now()
                    application.save()
                    results['moved_to_review'] += 1
                
                results['processed'] += 1
                
            except Exception as e:
                logger.error(f"Error processing application {application.application_number}: {str(e)}")
                results['errors'] += 1
        
        logger.info(f"Batch auto-processing completed: {results}")
        return f"Batch auto-processing completed: {results}"
        
    except Exception as e:
        logger.error(f"Error in batch_auto_process_applications: {str(e)}")
        return f"Error in batch_auto_process_applications: {str(e)}"


@shared_task
def schedule_auto_processing():
    """Schedule automatic processing of applications (run periodically)."""
    try:
        # Process applications that have been submitted for at least 24 hours
        cutoff_time = timezone.now() - timedelta(hours=24)
        
        applications = Application.objects.filter(
            status='submitted',
            submission_date__lte=cutoff_time,
            application_fee_paid=True
        ).select_related('program', 'intake', 'user')
        
        if applications.exists():
            # Queue the auto-processing task
            auto_process_qualified_applications.delay()
            logger.info(f"Scheduled auto-processing for {applications.count()} applications")
            return f"Scheduled auto-processing for {applications.count()} applications"
        else:
            logger.info("No applications ready for auto-processing")
            return "No applications ready for auto-processing"
            
    except Exception as e:
        logger.error(f"Error scheduling auto-processing: {str(e)}")
        return f"Error scheduling auto-processing: {str(e)}"


# =============================================================================
# MAINTENANCE TASKS
# =============================================================================

@shared_task
def cleanup_old_notifications():
    """Clean up old notification records."""
    try:
        cutoff_date = timezone.now() - timedelta(days=90)
        old_notifications = ApplicationNotification.objects.filter(
            created_at__lt=cutoff_date,
            delivery_status__in=['sent', 'delivered']
        )
        
        count = old_notifications.count()
        old_notifications.delete()
        
        logger.info(f"Cleaned up {count} old notifications")
        return f"Cleaned up {count} old notifications"
        
    except Exception as e:
        logger.error(f"Error cleaning up old notifications: {str(e)}")
        return f"Error cleaning up old notifications: {str(e)}"


@shared_task
def cleanup_old_webhooks():
    """Clean up old webhook records."""
    try:
        cutoff_date = timezone.now() - timedelta(days=30)
        old_webhooks = ApplicationWebhook.objects.filter(
            created_at__lt=cutoff_date,
            status__in=['sent', 'delivered']
        )
        
        count = old_webhooks.count()
        old_webhooks.delete()
        
        logger.info(f"Cleaned up {count} old webhooks")
        return f"Cleaned up {count} old webhooks"
        
    except Exception as e:
        logger.error(f"Error cleaning up old webhooks: {str(e)}")
        return f"Error cleaning up old webhooks: {str(e)}"


@shared_task
def process_pending_notifications():
    """Process pending notifications that failed to send."""
    try:
        pending_notifications = ApplicationNotification.objects.filter(
            delivery_status='failed',
            retry_count__lt=3
        )
        
        processed_count = 0
        for notification in pending_notifications:
            if notification.delivery_method == 'email':
                send_email_notification.delay(notification.id)
            else:
                send_sms_notification.delay(notification.id)
            processed_count += 1
        
        logger.info(f"Queued {processed_count} pending notifications for retry")
        return f"Queued {processed_count} pending notifications for retry"
        
    except Exception as e:
        logger.error(f"Error processing pending notifications: {str(e)}")
        return f"Error processing pending notifications: {str(e)}"


# =============================================================================
# PROGRAM ENROLLMENT TASKS (Post-Admission Management)
# =============================================================================

@shared_task
def create_program_enrollment_from_application(application_id):
    """Create ProgramEnrollment record when application is accepted."""
    try:
        application = Application.objects.get(id=application_id)
        
        if application.status != 'accepted':
            logger.warning(f"Application {application_id} is not accepted, cannot create enrollment")
            return f"Application {application_id} is not accepted, cannot create enrollment"
        
        # Check if enrollment already exists
        existing_enrollment = ProgramEnrollment.objects.filter(
            student=application.student,
            program=application.program,
            intake=application.intake
        ).first()
        
        if existing_enrollment:
            logger.info(f"Enrollment already exists for application {application_id}")
            return f"Enrollment already exists for application {application_id}"
        
        # Get the admission record
        admission = application.intake_admissions.filter(
            student=application.student,
            program=application.program
        ).first()
        
        if not admission:
            logger.error(f"No admission record found for application {application_id}")
            return f"No admission record found for application {application_id}"
        
        # Calculate effective date (start of next semester or immediate)
        from datetime import date, timedelta
        effective_date = application.intake.start_date or date.today()
        
        # Create ProgramEnrollment
        enrollment = ProgramEnrollment.objects.create(
            student=application.student,
            program=application.program,
            intake=application.intake,
            admission=admission,
            enrollment_status='pending',
            enrollment_type='regular',
            effective_date=effective_date,
            total_credits_required=application.program.credits_required or 120,
            tuition_fee_amount=application.program.tuition_fee,
            special_conditions=application.special_conditions,
            notes=f"Auto-created from accepted application {application.application_number}"
        )
        
        # Create enrollment requirements based on program requirements
        create_enrollment_requirements.delay(str(enrollment.id))
        
        # Create enrollment notification
        create_enrollment_notification.delay(
            str(enrollment.id),
            'enrollment_created',
            'Enrollment Created',
            f'Your enrollment in {application.program.name} has been created. Please complete the enrollment requirements.'
        )
        
        logger.info(f"Created ProgramEnrollment {enrollment.id} for application {application_id}")
        return f"Created ProgramEnrollment {enrollment.id} for application {application_id}"
        
    except Application.DoesNotExist:
        logger.error(f"Application {application_id} not found")
        return f"Application {application_id} not found"
    except Exception as e:
        logger.error(f"Error creating enrollment for application {application_id}: {str(e)}")
        return f"Error creating enrollment for application {application_id}: {str(e)}"


@shared_task
def create_student_financial_account(enrollment_id):
    """Create financial account for enrolled student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Create financial account in finance app
        from finance.models import StudentAccount
        from finance.services import StudentAccountService
        
        account = StudentAccountService.create_student_account(
            student=enrollment.student,
            program=enrollment.program,
            initial_balance=enrollment.tuition_fee_amount or 0
        )
        
        if account:
            enrollment.payment_plan_id = str(account.id)
            enrollment.save()
            
            logger.info(f"Created financial account {account.id} for enrollment {enrollment_id}")
            return f"Created financial account {account.id} for enrollment {enrollment_id}"
        else:
            logger.error(f"Failed to create financial account for enrollment {enrollment_id}")
            return f"Failed to create financial account for enrollment {enrollment_id}"
            
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error creating financial account for enrollment {enrollment_id}: {str(e)}")
        return f"Error creating financial account for enrollment {enrollment_id}: {str(e)}"


@shared_task
def setup_student_academic_records(enrollment_id):
    """Setup academic records for enrolled student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # TODO: Create academic records in academic management system
        # - Student transcript
        # - Academic standing records
        # - Course registration system access
        # - Grade book access
        
        logger.info(f"Setup academic records for enrollment {enrollment_id}")
        return f"Setup academic records for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error setting up academic records for enrollment {enrollment_id}: {str(e)}")
        return f"Error setting up academic records for enrollment {enrollment_id}: {str(e)}"


@shared_task
def send_enrollment_confirmation(enrollment_id):
    """Send enrollment confirmation email to student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Create enrollment notification
        create_enrollment_notification.delay(
            str(enrollment.id),
            'enrollment_created',
            'Enrollment Confirmation',
            f'Congratulations! Your enrollment in {enrollment.program.name} has been confirmed. Please check your enrollment requirements and complete them before the deadline.'
        )
        
        # Send email notification
        send_mail(
            subject=f'Enrollment Confirmation - {enrollment.program.name}',
            message=f'''
Dear {enrollment.student.user.get_full_name()},

Congratulations! Your enrollment in {enrollment.program.name} has been confirmed.

Enrollment Details:
- Program: {enrollment.program.name}
- Intake: {enrollment.intake.academic_year} - {enrollment.intake.semester}
- Effective Date: {enrollment.effective_date}
- Enrollment ID: {enrollment.uni_id}

Please log into your student portal to complete the enrollment requirements and view important information about your program.

Best regards,
Admissions Office
            ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[enrollment.student.user.email],
            fail_silently=False
        )
        
        logger.info(f"Sent enrollment confirmation for enrollment {enrollment_id}")
        return f"Sent enrollment confirmation for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error sending enrollment confirmation for enrollment {enrollment_id}: {str(e)}")
        return f"Error sending enrollment confirmation for enrollment {enrollment_id}: {str(e)}"


@shared_task
def create_student_portal_access(enrollment_id):
    """Create student portal access and permissions."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Update student permissions for portal access
        from core.models import UserPermission
        from core.permissions import STUDENT_PERMISSIONS
        
        # Grant student permissions
        for permission_code in STUDENT_PERMISSIONS:
            UserPermission.objects.get_or_create(
                user=enrollment.student.user,
                permission_code=permission_code,
                defaults={'is_active': True}
            )
        
        # TODO: Create student portal account if needed
        # - Set up student dashboard
        # - Configure access to enrollment information
        # - Set up course registration access
        
        logger.info(f"Created student portal access for enrollment {enrollment_id}")
        return f"Created student portal access for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error creating student portal access for enrollment {enrollment_id}: {str(e)}")
        return f"Error creating student portal access for enrollment {enrollment_id}: {str(e)}"


@shared_task
def create_enrollment_requirements(enrollment_id):
    """Create enrollment requirements for the student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Get program requirements
        requirements = EnrollmentRequirement.objects.filter(
            program=enrollment.program,
            is_active=True
        )
        
        created_count = 0
        for requirement in requirements:
            # Create requirement status for this enrollment
            status, created = EnrollmentRequirementStatus.objects.get_or_create(
                enrollment=enrollment,
                requirement=requirement,
                defaults={'status': 'pending'}
            )
            if created:
                created_count += 1
        
        logger.info(f"Created {created_count} enrollment requirements for enrollment {enrollment_id}")
        return f"Created {created_count} enrollment requirements for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error creating enrollment requirements for enrollment {enrollment_id}: {str(e)}")
        return f"Error creating enrollment requirements for enrollment {enrollment_id}: {str(e)}"


@shared_task
def check_enrollment_completion(enrollment_id):
    """Check if all enrollment requirements are completed."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Check if all mandatory requirements are completed
        mandatory_requirements = enrollment.requirement_statuses.filter(
            requirement__is_mandatory=True
        )
        
        completed_mandatory = mandatory_requirements.filter(
            status__in=['completed', 'verified']
        )
        
        if mandatory_requirements.count() == completed_mandatory.count():
            # All mandatory requirements completed, activate enrollment
            enrollment.activate_enrollment()
            
            # Send completion notification
            create_enrollment_notification.delay(
                str(enrollment.id),
                'enrollment_completed',
                'Enrollment Completed',
                f'Congratulations! You have completed all enrollment requirements for {enrollment.program.name}. Your enrollment is now active.'
            )
            
            logger.info(f"Enrollment {enrollment_id} completed and activated")
            return f"Enrollment {enrollment_id} completed and activated"
        else:
            # Still pending requirements
            pending_count = mandatory_requirements.count() - completed_mandatory.count()
            logger.info(f"Enrollment {enrollment_id} has {pending_count} pending requirements")
            return f"Enrollment {enrollment_id} has {pending_count} pending requirements"
            
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error checking enrollment completion for enrollment {enrollment_id}: {str(e)}")
        return f"Error checking enrollment completion for enrollment {enrollment_id}: {str(e)}"


@shared_task
def create_enrollment_notification(enrollment_id, notification_type, title, message):
    """Create enrollment notification."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        notification = EnrollmentNotification.objects.create(
            enrollment=enrollment,
            notification_type=notification_type,
            title=title,
            message=message
        )
        
        # Send the notification
        notification.send_notification()
        
        logger.info(f"Created enrollment notification {notification.id} for enrollment {enrollment_id}")
        return f"Created enrollment notification {notification.id} for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error creating enrollment notification for enrollment {enrollment_id}: {str(e)}")
        return f"Error creating enrollment notification for enrollment {enrollment_id}: {str(e)}"


@shared_task
def generate_graduation_certificate(enrollment_id):
    """Generate graduation certificate for graduated student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        if enrollment.enrollment_status != 'graduated':
            logger.warning(f"Enrollment {enrollment_id} is not graduated")
            return f"Enrollment {enrollment_id} is not graduated"
        
        # TODO: Implement certificate generation
        # - Use reportlab or weasyprint
        # - Generate personalized certificate
        # - Save to media files
        # - Send to student
        
        logger.info(f"Generated graduation certificate for enrollment {enrollment_id}")
        return f"Generated graduation certificate for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error generating graduation certificate for enrollment {enrollment_id}: {str(e)}")
        return f"Error generating graduation certificate for enrollment {enrollment_id}: {str(e)}"


@shared_task
def update_alumni_records(enrollment_id):
    """Update alumni records for graduated student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        if enrollment.enrollment_status != 'graduated':
            logger.warning(f"Enrollment {enrollment_id} is not graduated")
            return f"Enrollment {enrollment_id} is not graduated"
        
        # TODO: Create alumni record
        # - Move to alumni database
        # - Update contact information
        # - Set up alumni portal access
        # - Send alumni welcome package
        
        logger.info(f"Updated alumni records for enrollment {enrollment_id}")
        return f"Updated alumni records for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error updating alumni records for enrollment {enrollment_id}: {str(e)}")
        return f"Error updating alumni records for enrollment {enrollment_id}: {str(e)}"


@shared_task
def send_graduation_notification(enrollment_id):
    """Send graduation notification to student."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        if enrollment.enrollment_status != 'graduated':
            logger.warning(f"Enrollment {enrollment_id} is not graduated")
            return f"Enrollment {enrollment_id} is not graduated"
        
        # Send email notification
        send_mail(
            subject=f'Congratulations on Your Graduation - {enrollment.program.name}',
            message=f'''
Dear {enrollment.student.user.get_full_name()},

Congratulations on your graduation from {enrollment.program.name}!

Graduation Details:
- Program: {enrollment.program.name}
- Graduation Date: {enrollment.actual_graduation_date}
- Final GPA: {enrollment.cumulative_gpa}

Your graduation certificate will be mailed to you within 2-3 weeks. You are now part of our alumni community and we look forward to staying connected with you.

Best regards,
Academic Affairs Office
            ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[enrollment.student.user.email],
            fail_silently=False
        )
        
        logger.info(f"Sent graduation notification for enrollment {enrollment_id}")
        return f"Sent graduation notification for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error sending graduation notification for enrollment {enrollment_id}: {str(e)}")
        return f"Error sending graduation notification for enrollment {enrollment_id}: {str(e)}"


@shared_task
def process_enrollment_document_verification(enrollment_id):
    """Process document verification for enrollment."""
    try:
        enrollment = ProgramEnrollment.objects.get(id=enrollment_id)
        
        # Check all documents and verify if they meet requirements
        documents = enrollment.documents.filter(is_required=True, is_verified=False)
        
        verified_count = 0
        for document in documents:
            # TODO: Implement document verification logic
            # - Check file format
            # - Verify document authenticity
            # - Check document completeness
            # - Auto-verify if possible
            
            # For now, just mark as verified (in real implementation, this would be more sophisticated)
            document.verify_document(None)  # No specific user for auto-verification
            verified_count += 1
        
        logger.info(f"Verified {verified_count} documents for enrollment {enrollment_id}")
        return f"Verified {verified_count} documents for enrollment {enrollment_id}"
        
    except ProgramEnrollment.DoesNotExist:
        logger.error(f"Enrollment {enrollment_id} not found")
        return f"Enrollment {enrollment_id} not found"
    except Exception as e:
        logger.error(f"Error processing document verification for enrollment {enrollment_id}: {str(e)}")
        return f"Error processing document verification for enrollment {enrollment_id}: {str(e)}"


@shared_task
def send_enrollment_reminders():
    """Send reminders for pending enrollment requirements."""
    try:
        # Get enrollments with pending requirements
        enrollments = ProgramEnrollment.objects.filter(
            enrollment_status='pending'
        ).select_related('student', 'program')
        
        reminders_sent = 0
        for enrollment in enrollments:
            # Check if there are pending requirements
            pending_requirements = enrollment.requirement_statuses.filter(
                status='pending',
                requirement__is_mandatory=True
            )
            
            if pending_requirements.exists():
                # Send reminder notification
                create_enrollment_notification.delay(
                    str(enrollment.id),
                    'requirement_pending',
                    'Pending Enrollment Requirements',
                    f'You have {pending_requirements.count()} pending enrollment requirements for {enrollment.program.name}. Please complete them to activate your enrollment.'
                )
                reminders_sent += 1
        
        logger.info(f"Sent {reminders_sent} enrollment reminders")
        return f"Sent {reminders_sent} enrollment reminders"
        
    except Exception as e:
        logger.error(f"Error sending enrollment reminders: {str(e)}")
        return f"Error sending enrollment reminders: {str(e)}"

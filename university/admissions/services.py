"""
Business logic services for the admissions system.
"""
from django.db import transaction
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q, Count, Avg
from .models import (
    Application, ApplicationNotification, ApplicationEmailTemplate,
    ApplicationDeadline, ApplicationExtension, ApplicationAnalytics,
    ApplicationBatch, ApplicationAutomation, ApplicationIntegration,
    ApplicationWebhook, Intake, Program, ProgramRequirement, ProgramIntake,
    AcademicRecord, ApplicationDocument
)
import logging

logger = logging.getLogger(__name__)


class ApplicationNotificationService:
    """Handle application communications."""
    
    @staticmethod
    def send_status_change_notification(application, old_status, new_status, user=None):
        """Send notification when application status changes."""
        try:
            # Get email template
            template = ApplicationEmailTemplate.objects.filter(
                template_type='status_change',
                is_active=True
            ).first()
            
            if not template:
                logger.warning(f"No email template found for status_change")
                return False
            
            # Prepare email content
            subject = template.subject_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name(),
                old_status=old_status,
                new_status=new_status
            )
            
            message = template.body_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name(),
                program_name=application.program.name,
                university_name=application.university.name,
                old_status=old_status,
                new_status=new_status,
                decision_date=application.decision_date or timezone.now()
            )
            
            # Create notification record
            notification = ApplicationNotification.objects.create(
                application=application,
                notification_type='status_change',
                recipient_email=application.email,
                recipient_phone=application.phone_number,
                subject=subject,
                message=message,
                delivery_method='email'
            )
            
            # Send email
            if settings.EMAIL_BACKEND:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[application.email],
                    fail_silently=False
                )
                notification.mark_sent()
                logger.info(f"Status change notification sent for application {application.application_number}")
                return True
            else:
                logger.warning(f"Email backend not configured")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send status change notification: {str(e)}")
            if 'notification' in locals():
                notification.mark_failed(str(e))
            return False
    
    @staticmethod
    def send_deadline_reminder(application, deadline_type, days_remaining):
        """Send deadline reminder notification."""
        try:
            template = ApplicationEmailTemplate.objects.filter(
                template_type='deadline_reminder',
                is_active=True
            ).first()
            
            if not template:
                return False
            
            subject = template.subject_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name(),
                deadline_type=deadline_type,
                days_remaining=days_remaining
            )
            
            message = template.body_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name(),
                deadline_type=deadline_type,
                days_remaining=days_remaining,
                program_name=application.program.name
            )
            
            notification = ApplicationNotification.objects.create(
                application=application,
                notification_type='deadline_reminder',
                recipient_email=application.email,
                recipient_phone=application.phone_number,
                subject=subject,
                message=message,
                delivery_method='email'
            )
            
            if settings.EMAIL_BACKEND:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[application.email],
                    fail_silently=False
                )
                notification.mark_sent()
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Failed to send deadline reminder: {str(e)}")
            return False
    
    @staticmethod
    def send_document_request(application, required_documents):
        """Send document request notification."""
        try:
            template = ApplicationEmailTemplate.objects.filter(
                template_type='document_request',
                is_active=True
            ).first()
            
            if not template:
                return False
            
            documents_list = ', '.join(required_documents)
            
            subject = template.subject_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name()
            )
            
            message = template.body_template.format(
                application_number=application.application_number,
                student_name=application.get_full_name(),
                required_documents=documents_list,
                program_name=application.program.name
            )
            
            notification = ApplicationNotification.objects.create(
                application=application,
                notification_type='document_request',
                recipient_email=application.email,
                recipient_phone=application.phone_number,
                subject=subject,
                message=message,
                delivery_method='email'
            )
            
            if settings.EMAIL_BACKEND:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[application.email],
                    fail_silently=False
                )
                notification.mark_sent()
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Failed to send document request: {str(e)}")
            return False


class ApplicationAnalyticsService:
    """Generate application analytics and reports."""
    
    @staticmethod
    def generate_daily_analytics(intake, program, date=None):
        """Generate daily analytics for an intake and program."""
        if not date:
            date = timezone.now().date()
        
        # Get or create analytics record
        analytics, created = ApplicationAnalytics.objects.get_or_create(
            intake=intake,
            program=program,
            date=date,
            defaults={
                'total_applications': 0,
                'submitted_applications': 0,
                'under_review': 0,
                'shortlisted': 0,
                'accepted': 0,
                'rejected': 0,
                'waitlisted': 0,
                'withdrawn': 0,
            }
        )
        
        # Calculate metrics
        applications = Application.objects.filter(
            intake=intake,
            program=program,
            created_at__date__lte=date
        )
        
        analytics.total_applications = applications.count()
        analytics.submitted_applications = applications.filter(status='submitted').count()
        analytics.under_review = applications.filter(status='under_review').count()
        analytics.shortlisted = applications.filter(status='shortlisted').count()
        analytics.accepted = applications.filter(status='accepted').count()
        analytics.rejected = applications.filter(status='rejected').count()
        analytics.waitlisted = applications.filter(status='waitlisted').count()
        analytics.withdrawn = applications.filter(status='withdrawn').count()
        
        # Calculate conversion rate
        if analytics.total_applications > 0:
            analytics.conversion_rate = (analytics.accepted / analytics.total_applications) * 100
        
        # Calculate average processing time
        completed_applications = applications.filter(
            status__in=['accepted', 'rejected'],
            submission_date__isnull=False,
            decision_date__isnull=False
        )
        
        if completed_applications.exists():
            processing_times = [
                (app.decision_date - app.submission_date).days
                for app in completed_applications
            ]
            analytics.average_processing_time = sum(processing_times) / len(processing_times)
        
        # Calculate financial metrics
        analytics.total_application_fees = sum(
            app.program.application_fee for app in applications.filter(application_fee_paid=True)
        )
        
        # Demographics
        analytics.male_applications = applications.filter(gender='male').count()
        analytics.female_applications = applications.filter(gender='female').count()
        analytics.international_applications = applications.exclude(
            nationality__icontains='uganda'
        ).count()
        
        analytics.save()
        return analytics
    
    @staticmethod
    def get_intake_summary(intake):
        """Get comprehensive summary for an intake."""
        summary = {
            'intake': intake,
            'total_applications': 0,
            'total_accepted': 0,
            'total_enrolled': 0,
            'conversion_rate': 0,
            'program_breakdown': [],
            'timeline': intake.get_deadline_summary(),
            'capacity_utilization': intake.get_capacity_utilization(),
        }
        
        # Overall statistics
        applications = Application.objects.filter(intake=intake)
        summary['total_applications'] = applications.count()
        summary['total_accepted'] = applications.filter(status='accepted').count()
        
        # Program breakdown
        for program_intake in intake.program_intakes.all():
            program_apps = applications.filter(program=program_intake.program)
            program_summary = {
                'program': program_intake.program.name,
                'applications': program_apps.count(),
                'accepted': program_apps.filter(status='accepted').count(),
                'enrolled': program_intake.current_enrollment,
                'capacity': program_intake.max_capacity,
                'utilization': program_intake.get_enrollment_percentage(),
            }
            summary['program_breakdown'].append(program_summary)
        
        # Calculate overall conversion rate
        if summary['total_applications'] > 0:
            summary['conversion_rate'] = (summary['total_accepted'] / summary['total_applications']) * 100
        
        return summary
    
    @staticmethod
    def get_dashboard_data(user):
        """Get dashboard data for a user."""
        # Get user's university
        if hasattr(user, 'active_account') and user.active_account:
            university = user.active_account.university
        else:
            return None
        
        # Get active intakes
        active_intakes = Intake.objects.filter(
            university=university,
            is_active=True
        ).order_by('-start_date')[:5]
        
        dashboard_data = {
            'active_intakes': [],
            'recent_applications': [],
            'pending_reviews': [],
            'upcoming_deadlines': [],
        }
        
        for intake in active_intakes:
            intake_data = {
                'intake': intake,
                'total_applications': intake.applications.count(),
                'pending_reviews': intake.applications.filter(status='under_review').count(),
                'accepted': intake.applications.filter(status='accepted').count(),
                'days_remaining': intake.get_days_remaining(),
            }
            dashboard_data['active_intakes'].append(intake_data)
        
        # Recent applications
        recent_applications = Application.objects.filter(
            university=university
        ).order_by('-created_at')[:10]
        
        for app in recent_applications:
            app_data = {
                'application': app,
                'completion_percentage': app.calculate_completion_percentage(),
                'days_since_submission': app.get_processing_time(),
            }
            dashboard_data['recent_applications'].append(app_data)
        
        # Upcoming deadlines
        upcoming_deadlines = ApplicationDeadline.objects.filter(
            intake__university=university,
            is_active=True,
            deadline_date__gte=timezone.now()
        ).order_by('deadline_date')[:5]
        
        for deadline in upcoming_deadlines:
            deadline_data = {
                'deadline': deadline,
                'days_remaining': deadline.get_days_remaining(),
                'affected_applications': deadline.intake.applications.count(),
            }
            dashboard_data['upcoming_deadlines'].append(deadline_data)
        
        return dashboard_data


class ApplicationBatchService:
    """Handle batch processing of applications."""
    
    @staticmethod
    @transaction.atomic
    def process_status_update_batch(batch):
        """Process batch status update."""
        if batch.batch_type != 'status_update':
            return False
        
        try:
            batch.mark_processing()
            results = {
                'successful': 0,
                'failed': 0,
                'errors': []
            }
            
            new_status = batch.results.get('new_status')
            if not new_status:
                batch.mark_failed("No new status specified")
                return False
            
            for application in batch.applications.all():
                try:
                    if application.can_advance_to_status(new_status):
                        application.status = new_status
                        application.save()
                        results['successful'] += 1
                    else:
                        results['failed'] += 1
                        results['errors'].append(f"Application {application.application_number} cannot transition to {new_status}")
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append(f"Application {application.application_number}: {str(e)}")
            
            batch.mark_completed(results)
            return True
            
        except Exception as e:
            batch.mark_failed(str(e))
            return False
    
    @staticmethod
    @transaction.atomic
    def process_communication_batch(batch):
        """Process batch communication."""
        if batch.batch_type != 'communication':
            return False
        
        try:
            batch.mark_processing()
            results = {
                'successful': 0,
                'failed': 0,
                'errors': []
            }
            
            message_type = batch.results.get('message_type')
            subject = batch.results.get('subject')
            message = batch.results.get('message')
            
            if not all([message_type, subject, message]):
                batch.mark_failed("Missing required communication parameters")
                return False
            
            for application in batch.applications.all():
                try:
                    notification = ApplicationNotification.objects.create(
                        application=application,
                        notification_type=message_type,
                        recipient_email=application.email,
                        recipient_phone=application.phone_number,
                        subject=subject,
                        message=message,
                        delivery_method='email'
                    )
                    
                    if settings.EMAIL_BACKEND:
                        send_mail(
                            subject=subject,
                            message=message,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[application.email],
                            fail_silently=False
                        )
                        notification.mark_sent()
                        results['successful'] += 1
                    else:
                        results['failed'] += 1
                        results['errors'].append(f"Email backend not configured")
                        
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append(f"Application {application.application_number}: {str(e)}")
            
            batch.mark_completed(results)
            return True
            
        except Exception as e:
            batch.mark_failed(str(e))
            return False


class ApplicationDeadlineService:
    """Handle deadline management and reminders."""
    
    @staticmethod
    def check_and_send_reminders():
        """Check all active deadlines and send reminders."""
        active_deadlines = ApplicationDeadline.objects.filter(
            is_active=True,
            deadline_date__gte=timezone.now()
        )
        
        reminders_sent = 0
        
        for deadline in active_deadlines:
            if deadline.should_send_reminder():
                # Get applications affected by this deadline
                applications = Application.objects.filter(
                    intake=deadline.intake,
                    status__in=['submitted', 'under_review']
                )
                
                days_remaining = deadline.get_days_remaining()
                
                for application in applications:
                    # Check if reminder already sent for this deadline
                    existing_reminder = ApplicationNotification.objects.filter(
                        application=application,
                        notification_type='deadline_reminder',
                        created_at__date=timezone.now().date()
                    ).exists()
                    
                    if not existing_reminder:
                        success = ApplicationNotificationService.send_deadline_reminder(
                            application, deadline.get_deadline_type_display(), days_remaining
                        )
                        if success:
                            reminders_sent += 1
        
        return reminders_sent
    
    @staticmethod
    def get_overdue_applications():
        """Get applications that are overdue for various deadlines."""
        overdue_applications = []
        
        # Check application deadlines
        passed_deadlines = ApplicationDeadline.objects.filter(
            is_active=True,
            deadline_date__lt=timezone.now(),
            deadline_type='application'
        )
        
        for deadline in passed_deadlines:
            overdue_apps = Application.objects.filter(
                intake=deadline.intake,
                status='draft',
                submission_date__isnull=True
            )
            
            for app in overdue_apps:
                overdue_applications.append({
                    'application': app,
                    'deadline': deadline,
                    'days_overdue': (timezone.now() - deadline.deadline_date).days,
                    'deadline_type': 'application'
                })
        
        return overdue_applications


class ApplicationIntegrationService:
    """Handle external system integrations."""
    
    @staticmethod
    def send_webhook(application, event_type, integration=None):
        """Send webhook for application event."""
        if not integration:
            integrations = ApplicationIntegration.objects.filter(
                integration_type='webhook',
                is_active=True,
                status='active'
            )
        else:
            integrations = [integration]
        
        webhooks_sent = 0
        
        for integration in integrations:
            try:
                # Prepare webhook payload
                payload = {
                    'event_type': event_type,
                    'application_id': str(application.id),
                    'application_number': application.application_number,
                    'student_name': application.get_full_name(),
                    'program': application.program.name,
                    'university': application.university.name,
                    'status': application.status,
                    'timestamp': timezone.now().isoformat(),
                }
                
                # Create webhook record
                webhook = ApplicationWebhook.objects.create(
                    application=application,
                    integration=integration,
                    event_type=event_type,
                    payload=payload
                )
                
                # Send webhook (implementation would depend on integration config)
                # This is a placeholder - actual implementation would use requests library
                # to send HTTP POST to the webhook URL
                
                webhook.mark_sent(200, "Webhook sent successfully")
                webhooks_sent += 1
                
            except Exception as e:
                logger.error(f"Failed to send webhook: {str(e)}")
                if 'webhook' in locals():
                    webhook.mark_failed()
        
        return webhooks_sent
    
    @staticmethod
    def sync_with_external_system(integration):
        """Sync data with external system."""
        if not integration.can_sync():
            return False
        
        try:
            # Update sync status
            integration.sync_status = 'syncing'
            integration.save()
            
            # Implementation would depend on integration type
            # This is a placeholder
            
            # Update last sync time
            integration.last_sync = timezone.now()
            integration.sync_status = 'idle'
            integration.save()
            
            return True
            
        except Exception as e:
            integration.sync_status = 'error'
            integration.error_log = str(e)
            integration.save()
            return False


class ApplicationAutoProcessingService:
    """Handle automated application processing and qualification checking."""
    
    @staticmethod
    def check_qualifications(application):
        """Check if application meets all program requirements for auto-acceptance."""
        try:
            # Get program intake requirements
            program_intake = ProgramIntake.objects.filter(
                program=application.program,
                intake=application.intake,
                is_active=True
            ).first()
            
            if not program_intake:
                logger.warning(f"No active program intake found for {application.program.name}")
                return False
            
            # Get all mandatory requirements
            requirements = ProgramRequirement.objects.filter(
                program_intake=program_intake,
                priority_level='mandatory',
                is_active=True
            )
            
            if not requirements.exists():
                logger.info(f"No mandatory requirements found for {application.program.name}")
                return True  # No requirements means auto-accept
            
            # Check each requirement
            for requirement in requirements:
                if not ApplicationAutoProcessingService._check_single_requirement(application, requirement):
                    logger.info(f"Application {application.application_number} failed requirement: {requirement.title}")
                    return False
            
            logger.info(f"Application {application.application_number} meets all requirements")
            return True
            
        except Exception as e:
            logger.error(f"Error checking qualifications for application {application.application_number}: {str(e)}")
            return False
    
    @staticmethod
    def _check_single_requirement(application, requirement):
        """Check if application meets a single requirement."""
        try:
            if requirement.requirement_type == 'academic':
                return ApplicationAutoProcessingService._check_academic_requirement(application, requirement)
            elif requirement.requirement_type == 'document':
                return ApplicationAutoProcessingService._check_document_requirement(application, requirement)
            elif requirement.requirement_type == 'age':
                return ApplicationAutoProcessingService._check_age_requirement(application, requirement)
            elif requirement.requirement_type == 'language':
                return ApplicationAutoProcessingService._check_language_requirement(application, requirement)
            elif requirement.requirement_type == 'medical':
                return ApplicationAutoProcessingService._check_medical_requirement(application, requirement)
            elif requirement.requirement_type == 'financial':
                return ApplicationAutoProcessingService._check_financial_requirement(application, requirement)
            else:
                # For other requirement types, assume they need manual review
                logger.info(f"Requirement type {requirement.requirement_type} requires manual review")
                return False
                
        except Exception as e:
            logger.error(f"Error checking requirement {requirement.title}: {str(e)}")
            return False
    
    @staticmethod
    def _check_academic_requirement(application, requirement):
        """Check academic requirements (GPA, percentage, etc.)."""
        try:
            # Get user's academic records
            academic_records = AcademicRecord.objects.filter(
                user=application.user,
                is_verified=True
            ).order_by('-year_of_completion')
            
            if not academic_records.exists():
                logger.info(f"No verified academic records found for {application.user.get_full_name()}")
                return False
            
            # Check GPA requirement
            if requirement.minimum_gpa:
                # Find the most recent relevant academic record
                relevant_record = academic_records.filter(
                    certificate_type__in=['high_school', 'a_level', 'o_level', 'diploma', 'bachelor']
                ).first()
                
                if not relevant_record or not relevant_record.gpa:
                    logger.info(f"No GPA found in academic records for {application.user.get_full_name()}")
                    return False
                
                if not requirement.is_gpa_requirement_met(relevant_record.gpa):
                    logger.info(f"GPA requirement not met: {relevant_record.gpa} < {requirement.minimum_gpa}")
                    return False
            
            # Check percentage requirement
            if requirement.minimum_percentage:
                relevant_record = academic_records.filter(
                    certificate_type__in=['high_school', 'a_level', 'o_level', 'diploma', 'bachelor']
                ).first()
                
                if not relevant_record or not relevant_record.percentage:
                    logger.info(f"No percentage found in academic records for {application.user.get_full_name()}")
                    return False
                
                if not requirement.is_percentage_requirement_met(relevant_record.percentage):
                    logger.info(f"Percentage requirement not met: {relevant_record.percentage} < {requirement.minimum_percentage}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking academic requirement: {str(e)}")
            return False
    
    @staticmethod
    def _check_document_requirement(application, requirement):
        """Check document requirements."""
        try:
            if not requirement.required_documents:
                return True
            
            # Get uploaded documents
            uploaded_docs = application.documents.filter(is_verified=True)
            uploaded_types = list(uploaded_docs.values_list('document_type', flat=True))
            
            # Check if all required documents are uploaded and verified
            for required_doc in requirement.required_documents:
                if required_doc not in uploaded_types:
                    logger.info(f"Missing required document: {required_doc}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking document requirement: {str(e)}")
            return False
    
    @staticmethod
    def _check_age_requirement(application, requirement):
        """Check age requirements."""
        try:
            if not requirement.minimum_age and not requirement.maximum_age:
                return True
            
            # Calculate age from date of birth
            from datetime import date
            today = date.today()
            age = today.year - application.date_of_birth.year - (
                (today.month, today.day) < (application.date_of_birth.month, application.date_of_birth.day)
            )
            
            return requirement.is_age_requirement_met(age)
            
        except Exception as e:
            logger.error(f"Error checking age requirement: {str(e)}")
            return False
    
    @staticmethod
    def _check_language_requirement(application, requirement):
        """Check language requirements."""
        try:
            if not requirement.language_requirements:
                return True
            
            # For now, assume language requirements need manual verification
            # This could be enhanced to check for language test scores in academic records
            logger.info("Language requirements require manual verification")
            return False
            
        except Exception as e:
            logger.error(f"Error checking language requirement: {str(e)}")
            return False
    
    @staticmethod
    def _check_medical_requirement(application, requirement):
        """Check medical requirements."""
        try:
            # Check if medical documents are uploaded
            medical_docs = application.documents.filter(
                document_type='medical_report',
                is_verified=True
            )
            
            if not medical_docs.exists():
                logger.info("No verified medical documents found")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking medical requirement: {str(e)}")
            return False
    
    @staticmethod
    def _check_financial_requirement(application, requirement):
        """Check financial requirements."""
        try:
            # Check if financial documents are uploaded
            financial_docs = application.documents.filter(
                document_type='financial_statement',
                is_verified=True
            )
            
            if not financial_docs.exists():
                logger.info("No verified financial documents found")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking financial requirement: {str(e)}")
            return False
    
    @staticmethod
    @transaction.atomic
    def auto_accept_application(application):
        """Automatically accept an application that meets all requirements."""
        try:
            # Update application status
            old_status = application.status
            application.status = 'accepted'
            application.decision_date = timezone.now()
            application.save()
            
            # Create application review record
            from .models import ApplicationReview
            ApplicationReview.objects.create(
                application=application,
                reviewer=None,  # System auto-review
                recommendation='accept',
                comments='Automatically accepted - meets all program requirements',
                is_final_review=True,
                overall_score=100  # Perfect score for auto-acceptance
            )
            
            # Send acceptance notification
            ApplicationNotificationService.send_status_change_notification(
                application, old_status, 'accepted'
            )
            
            # Send webhook if configured
            ApplicationIntegrationService.send_webhook(
                application, 'status_changed'
            )
            
            logger.info(f"Application {application.application_number} auto-accepted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error auto-accepting application {application.application_number}: {str(e)}")
            return False
    
    @staticmethod
    def get_auto_processing_statistics():
        """Get statistics about auto-processing."""
        try:
            from django.db.models import Count
            
            # Get applications processed in the last 30 days
            thirty_days_ago = timezone.now() - timedelta(days=30)
            
            stats = {
                'total_processed': Application.objects.filter(
                    decision_date__gte=thirty_days_ago,
                    reviews__is_final_review=True,
                    reviews__reviewer__isnull=True  # System reviews
                ).count(),
                
                'auto_accepted': Application.objects.filter(
                    status='accepted',
                    decision_date__gte=thirty_days_ago,
                    reviews__is_final_review=True,
                    reviews__reviewer__isnull=True,
                    reviews__recommendation='accept'
                ).count(),
                
                'moved_to_review': Application.objects.filter(
                    status='under_review',
                    review_date__gte=thirty_days_ago
                ).count(),
                
                'by_program': Application.objects.filter(
                    decision_date__gte=thirty_days_ago,
                    reviews__is_final_review=True,
                    reviews__reviewer__isnull=True
                ).values('program__name').annotate(
                    count=Count('id')
                ).order_by('-count')
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting auto-processing statistics: {str(e)}")
            return {}

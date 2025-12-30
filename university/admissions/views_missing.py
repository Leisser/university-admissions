"""
Missing ViewSets for admissions models that need API endpoints.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.db.models import Q
from django.utils import timezone
from django.db import transaction
from .models import (
    UniversitySeasonName, Student, IntakeReporting, ProgramIntake, ProgramRequirement,
    MinimumReportingRequirement, StudentReportingRequirement, IntakeAdmission,
    ApplicationEmailTemplate, ApplicationNotification, ApplicationDeadline,
    ApplicationExtension, ApplicationAnalytics, ApplicationDashboard,
    ApplicationBatch, ApplicationAutomation, ApplicationIntegration, ApplicationWebhook,
    EnrollmentRequirement
)
from .serializers import (
    UniversitySeasonNameSerializer, StudentSerializer, StudentCreateSerializer, IntakeReportingSerializer,
    ProgramIntakeSerializer, ProgramRequirementSerializer, MinimumReportingRequirementSerializer,
    StudentReportingRequirementSerializer, IntakeAdmissionSerializer, EnrollmentRequirementSerializer,
    ApplicationEmailTemplateSerializer, ApplicationNotificationSerializer,
    ApplicationDeadlineSerializer, ApplicationExtensionSerializer,
    ApplicationAnalyticsSerializer, ApplicationDashboardSerializer,
    ApplicationBatchSerializer, ApplicationAutomationSerializer,
    ApplicationIntegrationSerializer, ApplicationWebhookSerializer
)
from core.permissions import (
    CanManageAdmissions, CanApproveAdmissions, CanViewAdmissions,
    CanManagePrograms, CanViewPrograms, IsApplicant, IsStudent, IsStaff
)


@extend_schema_view(
    list=extend_schema(tags=['Seasons'], summary='List all seasons'),
    create=extend_schema(tags=['Seasons'], summary='Create season'),
    retrieve=extend_schema(tags=['Seasons'], summary='Get season details'),
    update=extend_schema(tags=['Seasons'], summary='Update season'),
    partial_update=extend_schema(tags=['Seasons'], summary='Partially update season'),
    destroy=extend_schema(tags=['Seasons'], summary='Delete season'),
    active_seasons=extend_schema(tags=['Seasons'], summary='Get active seasons')
)
class UniversitySeasonNameViewSet(viewsets.ModelViewSet):
    """ViewSet for managing university season names."""
    queryset = UniversitySeasonName.objects.all()
    serializer_class = UniversitySeasonNameSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['season_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['-name']

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'create', 'active_seasons']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=['get'])
    def active_seasons(self, request):
        """Get all active season names."""
        seasons = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(seasons, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Students'], summary='List all students'),
    create=extend_schema(tags=['Students'], summary='Create student'),
    retrieve=extend_schema(tags=['Students'], summary='Get student details'),
    update=extend_schema(tags=['Students'], summary='Update student'),
    partial_update=extend_schema(tags=['Students'], summary='Partially update student'),
    destroy=extend_schema(tags=['Students'], summary='Delete student')
)
class StudentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing students."""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['status', 'program', 'intake', 'university']
    search_fields = ['student_id', 'admission_number', 'user__first_name', 'user__last_name']
    ordering_fields = ['student_id', 'admission_date', 'created_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return StudentCreateSerializer
        return StudentSerializer

    def get_queryset(self):
        # Superusers can see all students
        if self.request.user.is_superuser:
            return Student.objects.all()
        
        # University users can see students in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return Student.objects.filter(university=university)
        
        return Student.objects.none()

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a student."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        student = self.get_object()
        student.status = 'active'
        student.save()
        
        return Response({'message': 'Student activated successfully'})

    @action(detail=True, methods=['post'])
    def suspend(self, request, pk=None):
        """Suspend a student."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        student = self.get_object()
        student.status = 'suspended'
        student.save()
        
        return Response({'message': 'Student suspended successfully'})

    @action(detail=True, methods=['post'])
    def graduate(self, request, pk=None):
        """Mark student as graduated."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        student = self.get_object()
        student.status = 'graduated'
        student.graduation_date = timezone.now()
        student.save()
        
        return Response({'message': 'Student graduated successfully'})

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get student statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_students': queryset.count(),
            'active_students': queryset.filter(status='active').count(),
            'graduated_students': queryset.filter(status='graduated').count(),
            'suspended_students': queryset.filter(status='suspended').count(),
            'by_program': queryset.values('program__name').annotate(
                count=Count('id')
            ).order_by('-count'),
            'by_intake': queryset.values('intake__season_name__name').annotate(
                count=Count('id')
            ).order_by('-count')
        }
        
        return Response(stats)


@extend_schema_view(
    list=extend_schema(tags=['Intakes'], summary='List all program intakes'),
    create=extend_schema(tags=['Intakes'], summary='Create program intake'),
    retrieve=extend_schema(tags=['Intakes'], summary='Get program intake details'),
    update=extend_schema(tags=['Intakes'], summary='Update program intake'),
    partial_update=extend_schema(tags=['Intakes'], summary='Partially update program intake'),
    destroy=extend_schema(tags=['Intakes'], summary='Delete program intake')
)
class ProgramIntakeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing program intakes."""
    queryset = ProgramIntake.objects.all()
    serializer_class = ProgramIntakeSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['program', 'intake', 'is_active', 'is_accepting_applications']
    search_fields = ['program__name', 'intake__season_name__name']
    ordering_fields = ['created_at', 'max_capacity', 'current_enrollment']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def close_applications(self, request, pk=None):
        """Close applications for this program intake."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        program_intake = self.get_object()
        program_intake.is_accepting_applications = False
        program_intake.save()
        
        return Response({'message': 'Applications closed successfully'})

    @action(detail=True, methods=['post'])
    def open_applications(self, request, pk=None):
        """Open applications for this program intake."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        program_intake = self.get_object()
        program_intake.is_accepting_applications = True
        program_intake.save()
        
        return Response({'message': 'Applications opened successfully'})

    @action(detail=True, methods=['get'])
    def capacity_info(self, request, pk=None):
        """Get capacity information for this program intake."""
        program_intake = self.get_object()
        
        info = {
            'max_capacity': program_intake.max_capacity,
            'current_enrollment': program_intake.current_enrollment,
            'enrollment_percentage': program_intake.get_enrollment_percentage(),
            'available_spots': (program_intake.max_capacity or 0) - program_intake.current_enrollment,
            'is_accepting_applications': program_intake.is_accepting_applications,
            'is_application_open': program_intake.is_application_open()
        }
        
        return Response(info)


@extend_schema_view(
    list=extend_schema(tags=['Programs'], summary='List all program requirements'),
    create=extend_schema(tags=['Programs'], summary='Create program requirement'),
    retrieve=extend_schema(tags=['Programs'], summary='Get program requirement details'),
    update=extend_schema(tags=['Programs'], summary='Update program requirement'),
    partial_update=extend_schema(tags=['Programs'], summary='Partially update program requirement'),
    destroy=extend_schema(tags=['Programs'], summary='Delete program requirement')
)
class ProgramRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing program requirements."""
    queryset = ProgramRequirement.objects.all()
    serializer_class = ProgramRequirementSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['program_intake', 'requirement_type', 'priority_level', 'is_active']
    search_fields = ['title', 'description']
    ordering_fields = ['priority_level', 'requirement_type', 'title']
    ordering = ['priority_level', 'requirement_type', 'title']

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a requirement."""
        requirement = self.get_object()
        requirement.is_active = True
        requirement.save()
        
        return Response({'message': 'Requirement activated successfully'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a requirement."""
        requirement = self.get_object()
        requirement.is_active = False
        requirement.save()
        
        return Response({'message': 'Requirement deactivated successfully'})


@extend_schema_view(
    list=extend_schema(tags=['Admissions'], summary='List all intake admissions'),
    create=extend_schema(tags=['Admissions'], summary='Create intake admission'),
    retrieve=extend_schema(tags=['Admissions'], summary='Get intake admission details'),
    update=extend_schema(tags=['Admissions'], summary='Update intake admission'),
    partial_update=extend_schema(tags=['Admissions'], summary='Partially update intake admission'),
    destroy=extend_schema(tags=['Admissions'], summary='Delete intake admission')
)
class IntakeAdmissionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing intake admissions."""
    queryset = IntakeAdmission.objects.all()
    serializer_class = IntakeAdmissionSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['program_intake', 'admission_status', 'confirmation_fee_paid']
    search_fields = ['user__first_name', 'user__last_name', 'admission_number']
    ordering_fields = ['admission_date', 'confirmation_date', 'created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def confirm_admission(self, request, pk=None):
        """Confirm admission by marking fee as paid."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        admission = self.get_object()
        receipt_number = request.data.get('receipt_number')
        
        admission.confirm_admission(receipt_number)
        
        return Response({'message': 'Admission confirmed successfully'})

    @action(detail=True, methods=['post'])
    def enroll_student(self, request, pk=None):
        """Enroll the student."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        admission = self.get_object()
        success = admission.enroll_student()
        
        if success:
            return Response({'message': 'Student enrolled successfully'})
        else:
            return Response({'error': 'Cannot enroll student'}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    list=extend_schema(tags=['Applications'], summary='List all application email templates'),
    create=extend_schema(tags=['Applications'], summary='Create application email template'),
    retrieve=extend_schema(tags=['Applications'], summary='Get application email template details'),
    update=extend_schema(tags=['Applications'], summary='Update application email template'),
    partial_update=extend_schema(tags=['Applications'], summary='Partially update application email template'),
    destroy=extend_schema(tags=['Applications'], summary='Delete application email template')
)
class ApplicationEmailTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application email templates."""
    queryset = ApplicationEmailTemplate.objects.all()
    serializer_class = ApplicationEmailTemplateSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['template_type', 'is_active']
    search_fields = ['name', 'subject_template', 'body_template']
    ordering_fields = ['name', 'template_type', 'created_at']
    ordering = ['template_type', 'name']

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a template."""
        template = self.get_object()
        template.is_active = True
        template.save()
        
        return Response({'message': 'Template activated successfully'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a template."""
        template = self.get_object()
        template.is_active = False
        template.save()
        
        return Response({'message': 'Template deactivated successfully'})


class ApplicationNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing application notifications."""
    queryset = ApplicationNotification.objects.all()
    serializer_class = ApplicationNotificationSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['application', 'notification_type', 'delivery_method', 'delivery_status']
    search_fields = ['recipient_email', 'subject', 'message']
    ordering_fields = ['created_at', 'sent_at', 'delivered_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """Retry sending a failed notification."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        notification = self.get_object()
        
        if notification.can_retry():
            from .tasks import send_email_notification, send_sms_notification
            
            if notification.delivery_method == 'email':
                send_email_notification.delay(notification.id)
            else:
                send_sms_notification.delay(notification.id)
            
            return Response({'message': 'Notification retry queued successfully'})
        else:
            return Response({'error': 'Cannot retry notification'}, status=status.HTTP_400_BAD_REQUEST)


class ApplicationDeadlineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application deadlines."""
    queryset = ApplicationDeadline.objects.all()
    serializer_class = ApplicationDeadlineSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['intake', 'deadline_type', 'is_active']
    search_fields = ['description', 'instructions']
    ordering_fields = ['deadline_date', 'created_at']
    ordering = ['deadline_date']

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """Get deadline status information."""
        deadline = self.get_object()
        
        status_info = {
            'is_passed': deadline.is_passed(),
            'days_remaining': deadline.get_days_remaining(),
            'should_send_reminder': deadline.should_send_reminder(),
            'deadline_date': deadline.deadline_date,
            'reminder_days': deadline.reminder_days
        }
        
        return Response(status_info)


@extend_schema_view(
    list=extend_schema(tags=['Reports'], summary='List all application analytics'),
    retrieve=extend_schema(tags=['Reports'], summary='Get application analytics details')
)
class ApplicationAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing application analytics."""
    queryset = ApplicationAnalytics.objects.all()
    serializer_class = ApplicationAnalyticsSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['intake', 'program', 'date']
    ordering_fields = ['date', 'total_applications', 'conversion_rate']
    ordering = ['-date']

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get analytics summary."""
        queryset = self.get_queryset()
        
        # Get date range from query params
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        summary = {
            'total_applications': queryset.aggregate(
                total=models.Sum('total_applications')
            )['total'] or 0,
            'total_accepted': queryset.aggregate(
                total=models.Sum('accepted')
            )['total'] or 0,
            'average_conversion_rate': queryset.aggregate(
                avg=models.Avg('conversion_rate')
            )['avg'] or 0,
            'total_revenue': queryset.aggregate(
                total=models.Sum('total_application_fees')
            )['total'] or 0
        }
        
        return Response(summary)


class ApplicationBatchViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application batches."""
    queryset = ApplicationBatch.objects.all()
    serializer_class = ApplicationBatchSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['batch_type', 'status', 'created_by']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'processed_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Process a batch."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        batch = self.get_object()
        
        if batch.can_be_processed():
            from .tasks import process_application_batch
            process_application_batch.delay(str(batch.id))
            
            return Response({'message': 'Batch processing queued successfully'})
        else:
            return Response({'error': 'Cannot process batch'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def progress(self, request, pk=None):
        """Get batch processing progress."""
        batch = self.get_object()
        
        progress_info = {
            'status': batch.status,
            'application_count': batch.get_application_count(),
            'processed_at': batch.processed_at,
            'results': batch.results,
            'error_log': batch.error_log
        }
        
        return Response(progress_info)


class ApplicationAutomationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application automations."""
    queryset = ApplicationAutomation.objects.all()
    serializer_class = ApplicationAutomationSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['automation_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate an automation."""
        automation = self.get_object()
        automation.is_active = True
        automation.save()
        
        return Response({'message': 'Automation activated successfully'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate an automation."""
        automation = self.get_object()
        automation.is_active = False
        automation.save()
        
        return Response({'message': 'Automation deactivated successfully'})

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """Test an automation rule."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        automation = self.get_object()
        test_data = request.data.get('test_data', {})
        
        # This would implement the actual testing logic
        # For now, just return a placeholder response
        return Response({'message': 'Automation test completed', 'result': 'success'})


class ApplicationIntegrationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application integrations."""
    queryset = ApplicationIntegration.objects.all()
    serializer_class = ApplicationIntegrationSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['integration_type', 'status', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'last_sync', 'created_at']
    ordering = ['name']

    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """Trigger a sync with external system."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        integration = self.get_object()
        
        if integration.can_sync():
            from .tasks import sync_external_systems
            sync_external_systems.delay()
            
            return Response({'message': 'Sync queued successfully'})
        else:
            return Response({'error': 'Cannot sync integration'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """Get integration status."""
        integration = self.get_object()
        
        status_info = {
            'status': integration.status,
            'is_active': integration.is_active,
            'last_sync': integration.last_sync,
            'sync_status': integration.sync_status,
            'error_log': integration.error_log
        }
        
        return Response(status_info)


class ApplicationWebhookViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing application webhooks."""
    queryset = ApplicationWebhook.objects.all()
    serializer_class = ApplicationWebhookSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['application', 'integration', 'event_type', 'status']
    ordering_fields = ['created_at', 'sent_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """Retry sending a failed webhook."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        webhook = self.get_object()
        
        if webhook.can_retry():
            from .tasks import send_webhook
            send_webhook.delay(webhook.id)
            
            return Response({'message': 'Webhook retry queued successfully'})
        else:
            return Response({'error': 'Cannot retry webhook'}, status=status.HTTP_400_BAD_REQUEST)


class IntakeReportingViewSet(viewsets.ModelViewSet):
    """ViewSet for managing intake reporting."""
    queryset = IntakeReporting.objects.all()
    serializer_class = IntakeReportingSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['intake', 'student', 'reporting_date']
    ordering_fields = ['reporting_date', 'created_at']
    ordering = ['-reporting_date']


class MinimumReportingRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing minimum reporting requirements."""
    queryset = MinimumReportingRequirement.objects.all()
    serializer_class = MinimumReportingRequirementSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['program_intake', 'requirement_type', 'is_active']
    ordering_fields = ['priority_level', 'created_at']
    ordering = ['priority_level', 'created_at']


class StudentReportingRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student reporting requirements."""
    queryset = StudentReportingRequirement.objects.all()
    serializer_class = StudentReportingRequirementSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['student', 'reporting_requirement', 'status', 'is_completed']
    ordering_fields = ['created_at', 'due_date', 'completed_at']
    ordering = ['-created_at']


class ApplicationExtensionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application extensions."""
    queryset = ApplicationExtension.objects.all()
    serializer_class = ApplicationExtensionSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['application', 'requested_by', 'status', 'approved_by']
    ordering_fields = ['created_at', 'requested_extension_date', 'approved_at']
    ordering = ['-created_at']


@extend_schema_view(
    list=extend_schema(tags=['Reports'], summary='List all application dashboards'),
    retrieve=extend_schema(tags=['Reports'], summary='Get application dashboard details')
)
class ApplicationDashboardViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing application dashboards."""
    queryset = ApplicationDashboard.objects.all()
    serializer_class = ApplicationDashboardSerializer
    permission_classes = [CanViewAdmissions]
    filterset_fields = ['university', 'account', 'dashboard_type']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


# Temporarily commented out due to import issue
class EnrollmentRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing enrollment requirements."""
    queryset = EnrollmentRequirement.objects.all()
    serializer_class = EnrollmentRequirementSerializer
    permission_classes = [CanManageAdmissions]
    filterset_fields = ['program', 'requirement_type', 'is_mandatory', 'is_active']
    search_fields = ['title', 'description']
    ordering_fields = ['requirement_type', 'title', 'deadline_days']
    ordering = ['requirement_type', 'title']

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate an enrollment requirement."""
        requirement = self.get_object()
        requirement.is_active = True
        requirement.save()
        
        return Response({'message': 'Enrollment requirement activated successfully'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate an enrollment requirement."""
        requirement = self.get_object()
        requirement.is_active = False
        requirement.save()
        
        return Response({'message': 'Enrollment requirement deactivated successfully'})

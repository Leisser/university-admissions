"""
API views for the admission models.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.db.models import Q
from django.utils import timezone
from .tasks import (
    auto_process_qualified_applications, auto_process_specific_application,
    batch_auto_process_applications, schedule_auto_processing
)
from .services import ApplicationAutoProcessingService
from .models import (
    Program, Intake, Guardian, AcademicRecord, Application, 
    ApplicationDocument, ApplicationReview, Scholarship, ProgramIntake,
    MinimumReportingRequirement, StudentReportingRequirement,
    ProgramIntakeFeeStructure, MinimumReportingRequirementFeeStructure,
    StudentReportingRequirementFeeStructure
)
from .serializers import (
    ProgramSerializer, IntakeSerializer, GuardianSerializer, AcademicRecordSerializer,
    ApplicationSerializer, ApplicationCreateSerializer, ApplicationDocumentSerializer,
    ApplicationReviewSerializer, ScholarshipSerializer, ProgramIntakeSerializer,
    MinimumReportingRequirementSerializer, StudentReportingRequirementSerializer,
    ProgramIntakeFeeStructureSerializer, MinimumReportingRequirementFeeStructureSerializer,
    StudentReportingRequirementFeeStructureSerializer
)
from core.permissions import (
    CanManageAdmissions, CanApproveAdmissions, CanViewAdmissions,
    CanManagePrograms, CanViewPrograms, IsApplicant, IsStudent, IsStaff
)


@extend_schema_view(
    list=extend_schema(tags=['Programs'], summary='List all programs'),
    create=extend_schema(tags=['Programs'], summary='Create program'),
    retrieve=extend_schema(tags=['Programs'], summary='Get program details'),
    update=extend_schema(tags=['Programs'], summary='Update program'),
    partial_update=extend_schema(tags=['Programs'], summary='Partially update program'),
    destroy=extend_schema(tags=['Programs'], summary='Delete program')
)
class ProgramViewSet(viewsets.ModelViewSet):
    """ViewSet for managing programs."""
    queryset = Program.objects.all()
    serializer_class = ProgramSerializer
    permission_classes = [CanManagePrograms]

    def get_queryset(self):
        # Superusers can see all programs
        if self.request.user.is_superuser:
            return Program.objects.all()
        
        # University users can see programs in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return Program.objects.filter(university=university)
        
        return Program.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            # Allow any authenticated user to view programs (including applicants)
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [CanManagePrograms]
        return [permission() for permission in permission_classes]


@extend_schema_view(
    list=extend_schema(tags=['Intakes'], summary='List all intakes'),
    create=extend_schema(tags=['Intakes'], summary='Create intake'),
    retrieve=extend_schema(tags=['Intakes'], summary='Get intake details'),
    update=extend_schema(tags=['Intakes'], summary='Update intake'),
    partial_update=extend_schema(tags=['Intakes'], summary='Partially update intake'),
    destroy=extend_schema(tags=['Intakes'], summary='Delete intake')
)
class IntakeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing intakes."""
    queryset = Intake.objects.all()
    serializer_class = IntakeSerializer
    permission_classes = [CanManagePrograms]
    
    def create(self, request, *args, **kwargs):
        """Override create to provide better error handling."""
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            # Check if it's a unique constraint violation
            if 'unique constraint' in str(e).lower() or 'already exists' in str(e).lower():
                return Response({
                    'non_field_errors': ['An intake with this university, season, and start date already exists.']
                }, status=status.HTTP_400_BAD_REQUEST)
            raise e

    def get_queryset(self):
        # Superusers can see all intakes
        if self.request.user.is_superuser:
            return Intake.objects.all()
        
        # University users can see intakes for their programs
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return Intake.objects.filter(university=university)
        
        return Intake.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            # Allow any authenticated user to view intakes (including applicants)
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [CanManagePrograms]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        # Set the university from the user's active account if not provided
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            # Only override if university is not provided in the data
            if not serializer.validated_data.get('university'):
                serializer.save(university=university, created_by=self.request.user)
            else:
                serializer.save(created_by=self.request.user)
        else:
            serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def open_intakes(self, request):
        """Get all open intakes."""
        now = timezone.now()
        open_intakes = self.get_queryset().filter(
            application_start_date__lte=now,
            application_end_date__gte=now,
            is_active=True
        )
        serializer = self.get_serializer(open_intakes, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Students'], summary='List all guardians'),
    create=extend_schema(tags=['Students'], summary='Create guardian'),
    retrieve=extend_schema(tags=['Students'], summary='Get guardian details'),
    update=extend_schema(tags=['Students'], summary='Update guardian'),
    partial_update=extend_schema(tags=['Students'], summary='Partially update guardian'),
    destroy=extend_schema(tags=['Students'], summary='Delete guardian')
)
class GuardianViewSet(viewsets.ModelViewSet):
    """ViewSet for managing guardians."""
    queryset = Guardian.objects.all()
    serializer_class = GuardianSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can only see their own guardian records
        return Guardian.objects.filter(user=self.request.user)


@extend_schema_view(
    list=extend_schema(tags=['Students'], summary='List all academic records'),
    create=extend_schema(tags=['Students'], summary='Create academic record'),
    retrieve=extend_schema(tags=['Students'], summary='Get academic record details'),
    update=extend_schema(tags=['Students'], summary='Update academic record'),
    partial_update=extend_schema(tags=['Students'], summary='Partially update academic record'),
    destroy=extend_schema(tags=['Students'], summary='Delete academic record')
)
class AcademicRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for managing academic records."""
    queryset = AcademicRecord.objects.all()
    serializer_class = AcademicRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can only see their own academic records
        return AcademicRecord.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """Verify an academic record (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        record = self.get_object()
        record.is_verified = True
        record.verified_by = request.user
        record.verified_at = timezone.now()
        record.save()
        
        return Response({'message': 'Academic record verified successfully'})


@extend_schema_view(
    list=extend_schema(tags=['Applications'], summary='List all applications'),
    create=extend_schema(tags=['Applications'], summary='Create application'),
    retrieve=extend_schema(tags=['Applications'], summary='Get application details'),
    update=extend_schema(tags=['Applications'], summary='Update application'),
    partial_update=extend_schema(tags=['Applications'], summary='Partially update application'),
    destroy=extend_schema(tags=['Applications'], summary='Delete application')
)
class ApplicationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing applications."""
    queryset = Application.objects.all()
    permission_classes = [CanViewAdmissions]

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationSerializer

    def get_queryset(self):
        # Superusers can see all applications
        if self.request.user.is_superuser:
            return Application.objects.all()
        
        # University users can see applications in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            
            # Applicants can only see their own applications
            if self.request.user.active_account.account_type == 'applicant':
                return Application.objects.filter(
                    user=self.request.user,
                    university=university
                )
            
            # Staff can see all applications in their university
            return Application.objects.filter(university=university)
        
        return Application.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'create', 'submit']:
            # Allow authenticated users to view, create, and submit their own applications
            # The get_queryset method filters to only show their own applications for applicants
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        # Set the user from the request
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Applications'], summary='Submit an application')
    def submit(self, request, pk=None):
        """Submit an application."""
        application = self.get_object()
        
        if application.user != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if application.status != 'draft':
            return Response({'error': 'Application already submitted'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if application period is still open
        if not application.intake.is_application_open():
            return Response({'error': 'Application period is closed'}, status=status.HTTP_400_BAD_REQUEST)
        
        application.status = 'submitted'
        application.submission_date = timezone.now()
        application.save()
        
        return Response({'message': 'Application submitted successfully'})

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Applications'], summary='Approve an application (staff only)')
    def approve(self, request, pk=None):
        """Approve an application (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application = self.get_object()
        application.status = 'accepted'
        application.decision_date = timezone.now()
        application.reviewed_by = request.user
        application.save()
        
        # Create student account if not exists
        from core.models import Account, Role
        account, created = Account.objects.get_or_create(
            user=application.user,
            university=application.university,
            account_type='student',
            defaults={
                'status': 'active',
                'program': application.program.name,
                'year_of_admission': timezone.now().year,
            }
        )
        
        if created:
            # Assign student role
            try:
                student_role = Role.objects.get(name='Student', university=application.university)
                from core.models import assign_role_to_account
                assign_role_to_account(account, student_role, assigned_by=request.user)
            except Role.DoesNotExist:
                pass
        
        return Response({'message': 'Application approved successfully'})

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Applications'], summary='Reject an application (staff only)')
    def reject(self, request, pk=None):
        """Reject an application (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application = self.get_object()
        application.status = 'rejected'
        application.decision_date = timezone.now()
        application.reviewed_by = request.user
        application.save()
        
        return Response({'message': 'Application rejected'})

    @action(detail=True, methods=['post'])
    def add_review(self, request, pk=None):
        """Add a review to an application (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application = self.get_object()
        
        # Helper function to convert empty strings to None for numeric fields
        def clean_numeric_field(value):
            if value == '' or value is None:
                return None
            try:
                return int(value)
            except (ValueError, TypeError):
                return None
        
        review_data = {
            'application': application,
            'reviewer': request.user,
            'academic_score': clean_numeric_field(request.data.get('academic_score')),
            'interview_score': clean_numeric_field(request.data.get('interview_score')),
            'overall_score': clean_numeric_field(request.data.get('overall_score')),
            'recommendation': request.data.get('recommendation'),
            'comments': request.data.get('comments', ''),
            'is_final_review': request.data.get('is_final_review', False),
        }
        
        review = ApplicationReview.objects.create(**review_data)
        serializer = ApplicationReviewSerializer(review)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def auto_process_all(self, request):
        """Manually trigger auto-processing of all qualified applications (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Queue the auto-processing task
        task = auto_process_qualified_applications.delay()
        
        return Response({
            'message': 'Auto-processing task queued successfully',
            'task_id': task.id
        })

    @action(detail=True, methods=['post'])
    def auto_process(self, request, pk=None):
        """Manually trigger auto-processing of a specific application (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application = self.get_object()
        
        # Queue the auto-processing task for this specific application
        task = auto_process_specific_application.delay(str(application.id))
        
        return Response({
            'message': f'Auto-processing task queued for application {application.application_number}',
            'task_id': task.id
        })

    @action(detail=False, methods=['post'])
    def batch_auto_process(self, request):
        """Manually trigger batch auto-processing of selected applications (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application_ids = request.data.get('application_ids', [])
        if not application_ids:
            return Response({'error': 'No application IDs provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Queue the batch auto-processing task
        task = batch_auto_process_applications.delay(application_ids)
        
        return Response({
            'message': f'Batch auto-processing task queued for {len(application_ids)} applications',
            'task_id': task.id
        })

    @action(detail=False, methods=['get'])
    def auto_processing_stats(self, request):
        """Get auto-processing statistics (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        stats = ApplicationAutoProcessingService.get_auto_processing_statistics()
        
        return Response(stats)

    @action(detail=True, methods=['get'])
    def check_qualifications(self, request, pk=None):
        """Check if an application meets all qualifications for auto-acceptance (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application = self.get_object()
        
        # Check qualifications
        meets_requirements = ApplicationAutoProcessingService.check_qualifications(application)
        
        # Get detailed requirement information
        program_intake = ProgramIntake.objects.filter(
            program=application.program,
            intake=application.intake,
            is_active=True
        ).first()
        
        requirements_info = []
        if program_intake:
            requirements = ProgramRequirement.objects.filter(
                program_intake=program_intake,
                priority_level='mandatory',
                is_active=True
            )
            
            for req in requirements:
                req_info = {
                    'title': req.title,
                    'type': req.requirement_type,
                    'description': req.description,
                    'met': ApplicationAutoProcessingService._check_single_requirement(application, req)
                }
                requirements_info.append(req_info)
        
        return Response({
            'meets_all_requirements': meets_requirements,
            'requirements': requirements_info,
            'application_number': application.application_number,
            'program': application.program.name
        })


@extend_schema_view(
    list=extend_schema(tags=['Applications'], summary='List all application documents'),
    create=extend_schema(tags=['Applications'], summary='Create application document'),
    retrieve=extend_schema(tags=['Applications'], summary='Get application document details'),
    update=extend_schema(tags=['Applications'], summary='Update application document'),
    partial_update=extend_schema(tags=['Applications'], summary='Partially update application document'),
    destroy=extend_schema(tags=['Applications'], summary='Delete application document')
)
class ApplicationDocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing application documents."""
    queryset = ApplicationDocument.objects.all()
    serializer_class = ApplicationDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can only see documents for their own applications
        return ApplicationDocument.objects.filter(application__user=self.request.user)

    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """Verify a document (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        document = self.get_object()
        document.is_verified = True
        document.verified_by = request.user
        document.verified_at = timezone.now()
        document.save()
        
        return Response({'message': 'Document verified successfully'})


@extend_schema_view(
    list=extend_schema(tags=['Applications'], summary='List all application reviews'),
    retrieve=extend_schema(tags=['Applications'], summary='Get application review details')
)
class ApplicationReviewViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing application reviews."""
    queryset = ApplicationReview.objects.all()
    serializer_class = ApplicationReviewSerializer
    permission_classes = [CanViewAdmissions]

    def get_queryset(self):
        # Superusers can see all reviews
        if self.request.user.is_superuser:
            return ApplicationReview.objects.all()
        
        # University users can see reviews for applications in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return ApplicationReview.objects.filter(application__university=university)
        
        return ApplicationReview.objects.none()


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all scholarships'),
    create=extend_schema(tags=['Finance'], summary='Create scholarship'),
    retrieve=extend_schema(tags=['Finance'], summary='Get scholarship details'),
    update=extend_schema(tags=['Finance'], summary='Update scholarship'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update scholarship'),
    destroy=extend_schema(tags=['Finance'], summary='Delete scholarship')
)
class ScholarshipViewSet(viewsets.ModelViewSet):
    """ViewSet for managing scholarships."""
    queryset = Scholarship.objects.all()
    serializer_class = ScholarshipSerializer
    permission_classes = [CanManageAdmissions]

    def get_queryset(self):
        # Superusers can see all scholarships
        if self.request.user.is_superuser:
            return Scholarship.objects.all()
        
        # University users can see scholarships for applications in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return Scholarship.objects.filter(application__university=university)
        
        return Scholarship.objects.none()

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Approve a scholarship (staff only)')
    def approve(self, request, pk=None):
        """Approve a scholarship (staff only)."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        scholarship = self.get_object()
        scholarship.is_approved = True
        scholarship.approved_by = request.user
        scholarship.approved_at = timezone.now()
        scholarship.save()
        
        return Response({'message': 'Scholarship approved successfully'})


# =============================================================================
# FEE STRUCTURE RELATIONSHIP VIEWSETS
# =============================================================================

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
    permission_classes = [CanManagePrograms]

    def get_queryset(self):
        # Superusers can see all program intakes
        if self.request.user.is_superuser:
            return ProgramIntake.objects.all()
        
        # University users can see program intakes in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return ProgramIntake.objects.filter(program__university=university)
        
        return ProgramIntake.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewPrograms]
        else:
            permission_classes = [CanManagePrograms]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['get'])
    def fee_structures(self, request, pk=None):
        """Get fee structures for this program intake."""
        program_intake = self.get_object()
        payment_timing = request.query_params.get('payment_timing')
        is_mandatory = request.query_params.get('is_mandatory')
        
        fee_structures = program_intake.get_fee_structures(payment_timing, is_mandatory)
        serializer = ProgramIntakeFeeStructureSerializer(fee_structures, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_fee_structure(self, request, pk=None):
        """Add a fee structure to this program intake."""
        program_intake = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        
        if not fee_structure_id:
            return Response({'error': 'fee_structure_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from finance.models import FeeStructure
            fee_structure = FeeStructure.objects.get(id=fee_structure_id)
            
            assignment = program_intake.add_fee_structure(
                fee_structure=fee_structure,
                payment_timing=request.data.get('payment_timing', 'after_acceptance'),
                is_mandatory=request.data.get('is_mandatory', True),
                amount_override=request.data.get('amount_override'),
                discount_percentage=request.data.get('discount_percentage', 0),
                **{k: v for k, v in request.data.items() if k not in ['fee_structure_id', 'payment_timing', 'is_mandatory', 'amount_override', 'discount_percentage']}
            )
            
            serializer = ProgramIntakeFeeStructureSerializer(assignment)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except FeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['delete'])
    def remove_fee_structure(self, request, pk=None):
        """Remove a fee structure from this program intake."""
        program_intake = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        
        if not fee_structure_id:
            return Response({'error': 'fee_structure_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from finance.models import FeeStructure
            fee_structure = FeeStructure.objects.get(id=fee_structure_id)
            
            success = program_intake.remove_fee_structure(fee_structure)
            if success:
                return Response({'message': 'Fee structure removed successfully'})
            else:
                return Response({'error': 'Fee structure not found in this program intake'}, status=status.HTTP_404_NOT_FOUND)
                
        except FeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure not found'}, status=status.HTTP_404_NOT_FOUND)


@extend_schema_view(
    list=extend_schema(tags=['Admissions'], summary='List all minimum reporting requirements'),
    create=extend_schema(tags=['Admissions'], summary='Create minimum reporting requirement'),
    retrieve=extend_schema(tags=['Admissions'], summary='Get minimum reporting requirement details'),
    update=extend_schema(tags=['Admissions'], summary='Update minimum reporting requirement'),
    partial_update=extend_schema(tags=['Admissions'], summary='Partially update minimum reporting requirement'),
    destroy=extend_schema(tags=['Admissions'], summary='Delete minimum reporting requirement')
)
class MinimumReportingRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing minimum reporting requirements."""
    queryset = MinimumReportingRequirement.objects.all()
    serializer_class = MinimumReportingRequirementSerializer
    permission_classes = [CanManageAdmissions]

    def get_queryset(self):
        # Superusers can see all requirements
        if self.request.user.is_superuser:
            return MinimumReportingRequirement.objects.all()
        
        # University users can see requirements in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return MinimumReportingRequirement.objects.filter(program_intake__program__university=university)
        
        return MinimumReportingRequirement.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewAdmissions]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['get'])
    def fee_structures(self, request, pk=None):
        """Get fee structures for this reporting requirement."""
        requirement = self.get_object()
        is_mandatory = request.query_params.get('is_mandatory')
        
        fee_structures = requirement.get_fee_structures(is_mandatory)
        serializer = MinimumReportingRequirementFeeStructureSerializer(fee_structures, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_fee_structure(self, request, pk=None):
        """Add a fee structure to this reporting requirement."""
        requirement = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        
        if not fee_structure_id:
            return Response({'error': 'fee_structure_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from finance.models import FeeStructure
            fee_structure = FeeStructure.objects.get(id=fee_structure_id)
            
            assignment = requirement.add_fee_structure(
                fee_structure=fee_structure,
                is_mandatory=request.data.get('is_mandatory', True),
                amount_override=request.data.get('amount_override'),
                discount_percentage=request.data.get('discount_percentage', 0),
                **{k: v for k, v in request.data.items() if k not in ['fee_structure_id', 'is_mandatory', 'amount_override', 'discount_percentage']}
            )
            
            serializer = MinimumReportingRequirementFeeStructureSerializer(assignment)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except FeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['delete'])
    def remove_fee_structure(self, request, pk=None):
        """Remove a fee structure from this reporting requirement."""
        requirement = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        
        if not fee_structure_id:
            return Response({'error': 'fee_structure_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from finance.models import FeeStructure
            fee_structure = FeeStructure.objects.get(id=fee_structure_id)
            
            success = requirement.remove_fee_structure(fee_structure)
            if success:
                return Response({'message': 'Fee structure removed successfully'})
            else:
                return Response({'error': 'Fee structure not found in this reporting requirement'}, status=status.HTTP_404_NOT_FOUND)
                
        except FeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure not found'}, status=status.HTTP_404_NOT_FOUND)


@extend_schema_view(
    list=extend_schema(tags=['Admissions'], summary='List all student reporting requirements'),
    create=extend_schema(tags=['Admissions'], summary='Create student reporting requirement'),
    retrieve=extend_schema(tags=['Admissions'], summary='Get student reporting requirement details'),
    update=extend_schema(tags=['Admissions'], summary='Update student reporting requirement'),
    partial_update=extend_schema(tags=['Admissions'], summary='Partially update student reporting requirement'),
    destroy=extend_schema(tags=['Admissions'], summary='Delete student reporting requirement')
)
class StudentReportingRequirementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student reporting requirements."""
    queryset = StudentReportingRequirement.objects.all()
    serializer_class = StudentReportingRequirementSerializer
    permission_classes = [CanManageAdmissions]

    def get_queryset(self):
        # Superusers can see all student requirements
        if self.request.user.is_superuser:
            return StudentReportingRequirement.objects.all()
        
        # University users can see student requirements in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return StudentReportingRequirement.objects.filter(student__university=university)
        
        # Students can see their own requirements
        if hasattr(self.request.user, 'student'):
            return StudentReportingRequirement.objects.filter(student=self.request.user.student)
        
        return StudentReportingRequirement.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewAdmissions | IsStudent]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['get'])
    def fee_structures(self, request, pk=None):
        """Get fee structures for this student reporting requirement."""
        student_req = self.get_object()
        payment_status = request.query_params.get('payment_status')
        
        fee_structures = student_req.get_fee_structures(payment_status)
        serializer = StudentReportingRequirementFeeStructureSerializer(fee_structures, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_fee_structure(self, request, pk=None):
        """Add a fee structure to this student reporting requirement."""
        student_req = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        
        if not fee_structure_id:
            return Response({'error': 'fee_structure_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from finance.models import FeeStructure
            fee_structure = FeeStructure.objects.get(id=fee_structure_id)
            
            assignment = student_req.add_fee_structure(
                fee_structure=fee_structure,
                required_amount=request.data.get('required_amount'),
                payment_due_date=request.data.get('payment_due_date'),
                **{k: v for k, v in request.data.items() if k not in ['fee_structure_id', 'required_amount', 'payment_due_date']}
            )
            
            serializer = StudentReportingRequirementFeeStructureSerializer(assignment)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except FeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def create_fee_structures_from_requirement(self, request, pk=None):
        """Create fee structures based on the reporting requirement's fee structures."""
        student_req = self.get_object()
        
        created_count = student_req.create_fee_structures_from_requirement()
        
        return Response({
            'message': f'Created {created_count} fee structures from requirement',
            'created_count': created_count
        })

    @action(detail=True, methods=['post'])
    def add_payment(self, request, pk=None):
        """Add a payment to a fee structure."""
        student_req = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        amount = request.data.get('amount')
        reference = request.data.get('reference')
        
        if not fee_structure_id or not amount:
            return Response({'error': 'fee_structure_id and amount are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            fee_structure_assignment = student_req.fee_structures.get(fee_structure_id=fee_structure_id)
            fee_structure_assignment.add_payment(amount, reference)
            
            serializer = StudentReportingRequirementFeeStructureSerializer(fee_structure_assignment)
            return Response(serializer.data)
            
        except StudentReportingRequirementFeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure assignment not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def waive_fee(self, request, pk=None):
        """Waive a fee for this student."""
        student_req = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        reason = request.data.get('reason')
        
        if not fee_structure_id or not reason:
            return Response({'error': 'fee_structure_id and reason are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            fee_structure_assignment = student_req.fee_structures.get(fee_structure_id=fee_structure_id)
            fee_structure_assignment.waive_fee(reason, request.user)
            
            serializer = StudentReportingRequirementFeeStructureSerializer(fee_structure_assignment)
            return Response(serializer.data)
            
        except StudentReportingRequirementFeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure assignment not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def exempt_fee(self, request, pk=None):
        """Exempt a fee for this student."""
        student_req = self.get_object()
        fee_structure_id = request.data.get('fee_structure_id')
        reason = request.data.get('reason')
        
        if not fee_structure_id or not reason:
            return Response({'error': 'fee_structure_id and reason are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            fee_structure_assignment = student_req.fee_structures.get(fee_structure_id=fee_structure_id)
            fee_structure_assignment.exempt_fee(reason, request.user)
            
            serializer = StudentReportingRequirementFeeStructureSerializer(fee_structure_assignment)
            return Response(serializer.data)
            
        except StudentReportingRequirementFeeStructure.DoesNotExist:
            return Response({'error': 'Fee structure assignment not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


# =============================================================================
# FEE STRUCTURE ASSIGNMENT VIEWSETS
# =============================================================================

@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all program intake fee structures'),
    create=extend_schema(tags=['Finance'], summary='Create program intake fee structure'),
    retrieve=extend_schema(tags=['Finance'], summary='Get program intake fee structure details'),
    update=extend_schema(tags=['Finance'], summary='Update program intake fee structure'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update program intake fee structure'),
    destroy=extend_schema(tags=['Finance'], summary='Delete program intake fee structure')
)
class ProgramIntakeFeeStructureViewSet(viewsets.ModelViewSet):
    """ViewSet for managing program intake fee structure assignments."""
    queryset = ProgramIntakeFeeStructure.objects.all()
    serializer_class = ProgramIntakeFeeStructureSerializer
    permission_classes = [CanManagePrograms]

    def get_queryset(self):
        # Superusers can see all assignments
        if self.request.user.is_superuser:
            return ProgramIntakeFeeStructure.objects.all()
        
        # University users can see assignments in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return ProgramIntakeFeeStructure.objects.filter(program_intake__program__university=university)
        
        return ProgramIntakeFeeStructure.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewPrograms]
        else:
            permission_classes = [CanManagePrograms]
        return [permission() for permission in permission_classes]


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all minimum reporting requirement fee structures'),
    create=extend_schema(tags=['Finance'], summary='Create minimum reporting requirement fee structure'),
    retrieve=extend_schema(tags=['Finance'], summary='Get minimum reporting requirement fee structure details'),
    update=extend_schema(tags=['Finance'], summary='Update minimum reporting requirement fee structure'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update minimum reporting requirement fee structure'),
    destroy=extend_schema(tags=['Finance'], summary='Delete minimum reporting requirement fee structure')
)
class MinimumReportingRequirementFeeStructureViewSet(viewsets.ModelViewSet):
    """ViewSet for managing minimum reporting requirement fee structure assignments."""
    queryset = MinimumReportingRequirementFeeStructure.objects.all()
    serializer_class = MinimumReportingRequirementFeeStructureSerializer
    permission_classes = [CanManageAdmissions]

    def get_queryset(self):
        # Superusers can see all assignments
        if self.request.user.is_superuser:
            return MinimumReportingRequirementFeeStructure.objects.all()
        
        # University users can see assignments in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return MinimumReportingRequirementFeeStructure.objects.filter(
                reporting_requirement__program_intake__program__university=university
            )
        
        return MinimumReportingRequirementFeeStructure.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewAdmissions]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all student reporting requirement fee structures'),
    create=extend_schema(tags=['Finance'], summary='Create student reporting requirement fee structure'),
    retrieve=extend_schema(tags=['Finance'], summary='Get student reporting requirement fee structure details'),
    update=extend_schema(tags=['Finance'], summary='Update student reporting requirement fee structure'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update student reporting requirement fee structure'),
    destroy=extend_schema(tags=['Finance'], summary='Delete student reporting requirement fee structure')
)
class StudentReportingRequirementFeeStructureViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student reporting requirement fee structure assignments."""
    queryset = StudentReportingRequirementFeeStructure.objects.all()
    serializer_class = StudentReportingRequirementFeeStructureSerializer
    permission_classes = [CanManageAdmissions]

    def get_queryset(self):
        # Superusers can see all assignments
        if self.request.user.is_superuser:
            return StudentReportingRequirementFeeStructure.objects.all()
        
        # University users can see assignments in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return StudentReportingRequirementFeeStructure.objects.filter(
                student_reporting_requirement__student__university=university
            )
        
        # Students can see their own assignments
        if hasattr(self.request.user, 'student'):
            return StudentReportingRequirementFeeStructure.objects.filter(
                student_reporting_requirement__student=self.request.user.student
            )
        
        return StudentReportingRequirementFeeStructure.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewAdmissions | IsStudent]
        else:
            permission_classes = [CanManageAdmissions]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    def add_payment(self, request, pk=None):
        """Add a payment to this fee structure assignment."""
        assignment = self.get_object()
        amount = request.data.get('amount')
        reference = request.data.get('reference')
        
        if not amount:
            return Response({'error': 'amount is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            assignment.add_payment(amount, reference)
            serializer = self.get_serializer(assignment)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def waive_fee(self, request, pk=None):
        """Waive this fee."""
        assignment = self.get_object()
        reason = request.data.get('reason')
        
        if not reason:
            return Response({'error': 'reason is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            assignment.waive_fee(reason, request.user)
            serializer = self.get_serializer(assignment)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def exempt_fee(self, request, pk=None):
        """Exempt this fee."""
        assignment = self.get_object()
        reason = request.data.get('reason')
        
        if not reason:
            return Response({'error': 'reason is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            assignment.exempt_fee(reason, request.user)
            serializer = self.get_serializer(assignment)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

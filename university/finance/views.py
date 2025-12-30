"""
API views for finance models.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.db import transaction
from .models import (
    FeeType, FeeStructure, Invoice, InvoiceItem, Payment, FinancialAid,
    PaymentPlan, PaymentPlanInstallment, Refund, FinancialReport
)
from .serializers import (
    FeeTypeSerializer, FeeStructureSerializer, InvoiceSerializer, InvoiceCreateSerializer,
    InvoiceItemSerializer, PaymentSerializer, PaymentCreateSerializer,
    FinancialAidSerializer, FinancialAidCreateSerializer,
    PaymentPlanSerializer, PaymentPlanCreateSerializer,
    PaymentPlanInstallmentSerializer, RefundSerializer, RefundCreateSerializer,
    FinancialReportSerializer
)
from core.permissions import CanManageUsers, CanViewUsers, IsUniversityAdmin
from rest_framework.permissions import IsAuthenticated


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all fee types'),
    create=extend_schema(tags=['Finance'], summary='Create fee type'),
    retrieve=extend_schema(tags=['Finance'], summary='Get fee type details'),
    update=extend_schema(tags=['Finance'], summary='Update fee type'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update fee type'),
    destroy=extend_schema(tags=['Finance'], summary='Delete fee type')
)
class FeeTypeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing fee types."""
    queryset = FeeType.objects.all()
    serializer_class = FeeTypeSerializer
    permission_classes = [CanManageUsers]

    def get_queryset(self):
        # Superusers can see all fee types
        if self.request.user.is_superuser:
            return FeeType.objects.all()
        
        # University users can see fee types in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return FeeType.objects.filter(university=university)
        
        return FeeType.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get active fee types')
    def active(self, request):
        """Get active fee types."""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get mandatory fee types')
    def mandatory(self, request):
        """Get mandatory fee types."""
        queryset = self.get_queryset().filter(is_mandatory=True, is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Toggle active status of a fee type')
    def toggle_active(self, request, pk=None):
        """Toggle active status of a fee type."""
        fee_type = self.get_object()
        fee_type.is_active = not fee_type.is_active
        fee_type.save()
        
        serializer = self.get_serializer(fee_type)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Toggle mandatory status of a fee type')
    def toggle_mandatory(self, request, pk=None):
        """Toggle mandatory status of a fee type."""
        fee_type = self.get_object()
        fee_type.is_mandatory = not fee_type.is_mandatory
        fee_type.save()
        
        serializer = self.get_serializer(fee_type)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all fee structures'),
    create=extend_schema(tags=['Finance'], summary='Create fee structure'),
    retrieve=extend_schema(tags=['Finance'], summary='Get fee structure details'),
    update=extend_schema(tags=['Finance'], summary='Update fee structure'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update fee structure'),
    destroy=extend_schema(tags=['Finance'], summary='Delete fee structure')
)
class FeeStructureViewSet(viewsets.ModelViewSet):
    """ViewSet for managing fee structures."""
    queryset = FeeStructure.objects.all()
    serializer_class = FeeStructureSerializer
    permission_classes = [CanManageUsers]

    def get_queryset(self):
        # Superusers can see all fee structures
        if self.request.user.is_superuser:
            return FeeStructure.objects.all()
        
        # University users can see fee structures in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return FeeStructure.objects.filter(university=university)
        
        return FeeStructure.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get fee structures by program')
    def by_program(self, request):
        """Get fee structures by program."""
        program_id = request.query_params.get('program_id')
        if not program_id:
            return Response({'error': 'program_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        fee_structures = self.get_queryset().filter(program_id=program_id)
        serializer = self.get_serializer(fee_structures, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get fee structures by academic year')
    def by_academic_year(self, request):
        """Get fee structures by academic year."""
        academic_year = request.query_params.get('academic_year')
        if not academic_year:
            return Response({'error': 'academic_year is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        fee_structures = self.get_queryset().filter(academic_year=academic_year)
        serializer = self.get_serializer(fee_structures, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all invoices'),
    create=extend_schema(tags=['Finance'], summary='Create invoice'),
    retrieve=extend_schema(tags=['Finance'], summary='Get invoice details'),
    update=extend_schema(tags=['Finance'], summary='Update invoice'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update invoice'),
    destroy=extend_schema(tags=['Finance'], summary='Delete invoice')
)
class InvoiceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing invoices."""
    queryset = Invoice.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return InvoiceCreateSerializer
        return InvoiceSerializer

    def get_queryset(self):
        # Superusers can see all invoices
        if self.request.user.is_superuser:
            return Invoice.objects.all()

        # University users can see invoices in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university

            # Students can only see their own invoices
            if self.request.user.active_account.account_type == 'student':
                return Invoice.objects.filter(
                    student__user=self.request.user,
                    university=university
                )

            # Staff can see all invoices in their university
            return Invoice.objects.filter(university=university)

        return Invoice.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Mark invoice as paid')
    def mark_paid(self, request, pk=None):
        """Mark invoice as paid."""
        invoice = self.get_object()
        paid_amount = request.data.get('paid_amount', invoice.total_amount)
        
        if paid_amount > invoice.balance_amount:
            return Response(
                {'error': 'Paid amount cannot exceed balance amount'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        invoice.paid_amount += paid_amount
        invoice.balance_amount = invoice.total_amount - invoice.paid_amount
        
        if invoice.balance_amount <= 0:
            invoice.status = 'paid'
            invoice.paid_date = timezone.now()
        
        invoice.save()
        
        serializer = self.get_serializer(invoice)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get overdue invoices')
    def overdue(self, request):
        """Get overdue invoices."""
        overdue_invoices = self.get_queryset().filter(
            due_date__lt=timezone.now().date(),
            status__in=['sent', 'draft']
        )
        serializer = self.get_serializer(overdue_invoices, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get invoices by student')
    def by_student(self, request):
        """Get invoices by student."""
        student_id = request.query_params.get('student_id')
        if not student_id:
            return Response({'error': 'student_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        invoices = self.get_queryset().filter(student_id=student_id)
        serializer = self.get_serializer(invoices, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all payments'),
    create=extend_schema(tags=['Finance'], summary='Create payment'),
    retrieve=extend_schema(tags=['Finance'], summary='Get payment details'),
    update=extend_schema(tags=['Finance'], summary='Update payment'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update payment'),
    destroy=extend_schema(tags=['Finance'], summary='Delete payment')
)
class PaymentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payments."""
    queryset = Payment.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        return PaymentSerializer

    def get_queryset(self):
        # Superusers can see all payments
        if self.request.user.is_superuser:
            return Payment.objects.all()

        # University users can see payments in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university

            # Students can only see their own payments
            if self.request.user.active_account.account_type == 'student':
                return Payment.objects.filter(
                    student__user=self.request.user,
                    student__university=university
                )

            # Staff can see all payments in their university
            return Payment.objects.filter(student__university=university)

        return Payment.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(processed_by=self.request.user)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Approve a payment')
    def approve(self, request, pk=None):
        """Approve a payment."""
        payment = self.get_object()
        payment.mark_completed()
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get payments by student')
    def by_student(self, request):
        """Get payments by student."""
        student_id = request.query_params.get('student_id')
        if not student_id:
            return Response({'error': 'student_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        payments = self.get_queryset().filter(student_id=student_id)
        serializer = self.get_serializer(payments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get payments by date range')
    def by_date_range(self, request):
        """Get payments by date range."""
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payments = self.get_queryset().filter(
            payment_date__date__range=[start_date, end_date]
        )
        serializer = self.get_serializer(payments, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all financial aid'),
    create=extend_schema(tags=['Finance'], summary='Create financial aid'),
    retrieve=extend_schema(tags=['Finance'], summary='Get financial aid details'),
    update=extend_schema(tags=['Finance'], summary='Update financial aid'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update financial aid'),
    destroy=extend_schema(tags=['Finance'], summary='Delete financial aid')
)
class FinancialAidViewSet(viewsets.ModelViewSet):
    """ViewSet for managing financial aid."""
    queryset = FinancialAid.objects.all()
    permission_classes = [CanViewUsers]

    def get_serializer_class(self):
        if self.action == 'create':
            return FinancialAidCreateSerializer
        return FinancialAidSerializer

    def get_queryset(self):
        # Superusers can see all financial aid
        if self.request.user.is_superuser:
            return FinancialAid.objects.all()
        
        # University users can see financial aid in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            
            # Students can only see their own financial aid
            if self.request.user.active_account.account_type == 'student':
                return FinancialAid.objects.filter(
                    student__user=self.request.user,
                    university=university
                )
            
            # Staff can see all financial aid in their university
            return FinancialAid.objects.filter(university=university)
        
        return FinancialAid.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Approve financial aid')
    def approve(self, request, pk=None):
        """Approve financial aid."""
        financial_aid = self.get_object()
        approved_amount = request.data.get('approved_amount', financial_aid.total_amount)
        
        financial_aid.approve(self.request.user)
        financial_aid.total_amount = approved_amount
        financial_aid.save()
        
        serializer = self.get_serializer(financial_aid)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Disburse financial aid amount')
    def disburse(self, request, pk=None):
        """Disburse financial aid amount."""
        financial_aid = self.get_object()
        amount = request.data.get('amount')
        
        if not amount:
            return Response({'error': 'amount is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if financial_aid.disburse_amount(amount):
            serializer = self.get_serializer(financial_aid)
            return Response(serializer.data)
        else:
            return Response(
                {'error': 'Amount exceeds remaining amount'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get financial aid by student')
    def by_student(self, request):
        """Get financial aid by student."""
        student_id = request.query_params.get('student_id')
        if not student_id:
            return Response({'error': 'student_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        financial_aids = self.get_queryset().filter(student_id=student_id)
        serializer = self.get_serializer(financial_aids, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all payment plans'),
    create=extend_schema(tags=['Finance'], summary='Create payment plan'),
    retrieve=extend_schema(tags=['Finance'], summary='Get payment plan details'),
    update=extend_schema(tags=['Finance'], summary='Update payment plan'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update payment plan'),
    destroy=extend_schema(tags=['Finance'], summary='Delete payment plan')
)
class PaymentPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payment plans."""
    queryset = PaymentPlan.objects.all()
    permission_classes = [CanViewUsers]

    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentPlanCreateSerializer
        return PaymentPlanSerializer

    def get_queryset(self):
        # Superusers can see all payment plans
        if self.request.user.is_superuser:
            return PaymentPlan.objects.all()
        
        # University users can see payment plans in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            
            # Students can only see their own payment plans
            if self.request.user.active_account.account_type == 'student':
                return PaymentPlan.objects.filter(
                    student__user=self.request.user,
                    student__university=university
                )
            
            # Staff can see all payment plans in their university
            return PaymentPlan.objects.filter(student__university=university)
        
        return PaymentPlan.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get installments for a payment plan')
    def installments(self, request, pk=None):
        """Get installments for a payment plan."""
        payment_plan = self.get_object()
        installments = payment_plan.get_installments()
        serializer = PaymentPlanInstallmentSerializer(installments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get payment plans by student')
    def by_student(self, request):
        """Get payment plans by student."""
        student_id = request.query_params.get('student_id')
        if not student_id:
            return Response({'error': 'student_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        payment_plans = self.get_queryset().filter(student_id=student_id)
        serializer = self.get_serializer(payment_plans, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all refunds'),
    create=extend_schema(tags=['Finance'], summary='Create refund'),
    retrieve=extend_schema(tags=['Finance'], summary='Get refund details'),
    update=extend_schema(tags=['Finance'], summary='Update refund'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update refund'),
    destroy=extend_schema(tags=['Finance'], summary='Delete refund')
)
class RefundViewSet(viewsets.ModelViewSet):
    """ViewSet for managing refunds."""
    queryset = Refund.objects.all()
    permission_classes = [CanViewUsers]

    def get_serializer_class(self):
        if self.action == 'create':
            return RefundCreateSerializer
        return RefundSerializer

    def get_queryset(self):
        # Superusers can see all refunds
        if self.request.user.is_superuser:
            return Refund.objects.all()
        
        # University users can see refunds in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            
            # Students can only see their own refunds
            if self.request.user.active_account.account_type == 'student':
                return Refund.objects.filter(
                    student__user=self.request.user,
                    student__university=university
                )
            
            # Staff can see all refunds in their university
            return Refund.objects.filter(student__university=university)
        
        return Refund.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Approve a refund request')
    def approve(self, request, pk=None):
        """Approve a refund request."""
        refund = self.get_object()
        approved_amount = request.data.get('approved_amount', refund.requested_amount)
        
        refund.approve(self.request.user, approved_amount)
        
        serializer = self.get_serializer(refund)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Process a refund')
    def process(self, request, pk=None):
        """Process a refund."""
        refund = self.get_object()
        
        if refund.status != 'approved':
            return Response(
                {'error': 'Refund must be approved before processing'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        refund.process(self.request.user)
        
        serializer = self.get_serializer(refund)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Complete a refund')
    def complete(self, request, pk=None):
        """Complete a refund."""
        refund = self.get_object()
        
        if refund.status != 'processed':
            return Response(
                {'error': 'Refund must be processed before completion'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        refund.complete()
        
        serializer = self.get_serializer(refund)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(tags=['Reports'], summary='List all financial reports'),
    create=extend_schema(tags=['Reports'], summary='Create financial report'),
    retrieve=extend_schema(tags=['Reports'], summary='Get financial report details'),
    update=extend_schema(tags=['Reports'], summary='Update financial report'),
    partial_update=extend_schema(tags=['Reports'], summary='Partially update financial report'),
    destroy=extend_schema(tags=['Reports'], summary='Delete financial report')
)
class FinancialReportViewSet(viewsets.ModelViewSet):
    """ViewSet for managing financial reports."""
    queryset = FinancialReport.objects.all()
    serializer_class = FinancialReportSerializer
    permission_classes = [IsUniversityAdmin]

    def get_queryset(self):
        # Superusers can see all reports
        if self.request.user.is_superuser:
            return FinancialReport.objects.all()
        
        # University users can see reports for their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return FinancialReport.objects.filter(university=university)
        
        return FinancialReport.objects.none()

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Reports'], summary='Generate a financial report')
    def generate(self, request, pk=None):
        """Generate a financial report."""
        report = self.get_object()
        report.generate_report(self.request.user)
        
        serializer = self.get_serializer(report)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Reports'], summary='Get revenue summary for date range')
    def revenue_summary(self, request):
        """Get revenue summary for date range."""
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get payments in date range
        payments = Payment.objects.filter(
            payment_date__date__range=[start_date, end_date],
            status='completed'
        )
        
        total_revenue = payments.aggregate(total=Sum('amount'))['total'] or 0
        payment_count = payments.count()
        
        # Group by payment method
        by_method = payments.values('payment_method').annotate(
            total=Sum('amount'),
            count=Count('id')
        )
        
        return Response({
            'total_revenue': total_revenue,
            'payment_count': payment_count,
            'by_payment_method': list(by_method)
        })

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Reports'], summary='Get outstanding fees summary')
    def outstanding_fees(self, request):
        """Get outstanding fees summary."""
        outstanding_invoices = Invoice.objects.filter(
            status__in=['sent', 'draft'],
            balance_amount__gt=0
        )
        
        total_outstanding = outstanding_invoices.aggregate(
            total=Sum('balance_amount')
        )['total'] or 0
        
        overdue_count = outstanding_invoices.filter(
            due_date__lt=timezone.now().date()
        ).count()
        
        return Response({
            'total_outstanding': total_outstanding,
            'overdue_count': overdue_count,
            'total_invoices': outstanding_invoices.count()
        })

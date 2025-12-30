"""
Missing ViewSets for finance models that need API endpoints.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.db import transaction
from .models import InvoiceItem, PaymentPlanInstallment
from .serializers import InvoiceItemSerializer, PaymentPlanInstallmentSerializer
from core.permissions import IsStaff, IsSuperUser


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all invoice items'),
    create=extend_schema(tags=['Finance'], summary='Create invoice item'),
    retrieve=extend_schema(tags=['Finance'], summary='Get invoice item details'),
    update=extend_schema(tags=['Finance'], summary='Update invoice item'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update invoice item'),
    destroy=extend_schema(tags=['Finance'], summary='Delete invoice item')
)
class InvoiceItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing invoice items."""
    queryset = InvoiceItem.objects.all()
    serializer_class = InvoiceItemSerializer
    permission_classes = [IsStaff]
    filterset_fields = ['invoice', 'item_type', 'is_taxable']
    search_fields = ['description', 'item_name']
    ordering_fields = ['created_at', 'amount', 'quantity']
    ordering = ['-created_at']

    def get_queryset(self):
        # Superusers can see all invoice items
        if self.request.user.is_superuser:
            return InvoiceItem.objects.all()
        
        # Staff can see invoice items for invoices in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return InvoiceItem.objects.filter(invoice__student__university=university)
        
        return InvoiceItem.objects.none()

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get all items for a specific invoice')
    def by_invoice(self, request):
        """Get all items for a specific invoice."""
        invoice_id = request.query_params.get('invoice_id')
        if not invoice_id:
            return Response({'error': 'invoice_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        items = self.queryset.filter(invoice_id=invoice_id)
        serializer = self.get_serializer(items, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get items grouped by type')
    def by_type(self, request):
        """Get items grouped by type."""
        item_type = request.query_params.get('item_type')
        if not item_type:
            return Response({'error': 'item_type parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        items = self.queryset.filter(item_type=item_type)
        serializer = self.get_serializer(items, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get invoice item statistics')
    def statistics(self, request):
        """Get invoice item statistics."""
        queryset = self.get_queryset()
        
        # Get date range from query params
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)
        
        stats = {
            'total_items': queryset.count(),
            'total_amount': queryset.aggregate(total=Sum('total_amount'))['total'] or 0,
            'total_quantity': queryset.aggregate(total=Sum('quantity'))['total'] or 0,
            'by_type': queryset.values('item_type').annotate(
                count=Count('id'),
                total_amount=Sum('total_amount')
            ).order_by('-total_amount'),
            'taxable_items': queryset.filter(is_taxable=True).count(),
            'non_taxable_items': queryset.filter(is_taxable=False).count()
        }
        
        return Response(stats)


@extend_schema_view(
    list=extend_schema(tags=['Finance'], summary='List all payment plan installments'),
    create=extend_schema(tags=['Finance'], summary='Create payment plan installment'),
    retrieve=extend_schema(tags=['Finance'], summary='Get payment plan installment details'),
    update=extend_schema(tags=['Finance'], summary='Update payment plan installment'),
    partial_update=extend_schema(tags=['Finance'], summary='Partially update payment plan installment'),
    destroy=extend_schema(tags=['Finance'], summary='Delete payment plan installment')
)
class PaymentPlanInstallmentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payment plan installments."""
    queryset = PaymentPlanInstallment.objects.all()
    serializer_class = PaymentPlanInstallmentSerializer
    permission_classes = [IsStaff]
    filterset_fields = ['payment_plan', 'status', 'is_due']
    search_fields = ['payment_plan__student__user__first_name', 'payment_plan__student__user__last_name']
    ordering_fields = ['due_date', 'amount', 'created_at']
    ordering = ['due_date']

    def get_queryset(self):
        # Superusers can see all installments
        if self.request.user.is_superuser:
            return PaymentPlanInstallment.objects.all()
        
        # Staff can see installments for students in their university
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            university = self.request.user.active_account.university
            return PaymentPlanInstallment.objects.filter(payment_plan__student__university=university)
        
        return PaymentPlanInstallment.objects.none()

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Mark an installment as paid')
    def mark_paid(self, request, pk=None):
        """Mark an installment as paid."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        installment = self.get_object()
        payment_reference = request.data.get('payment_reference', '')
        
        if installment.status == 'paid':
            return Response({'error': 'Installment is already paid'}, status=status.HTTP_400_BAD_REQUEST)
        
        installment.status = 'paid'
        installment.paid_at = timezone.now()
        installment.payment_reference = payment_reference
        installment.save()
        
        return Response({'message': 'Installment marked as paid successfully'})

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Mark an installment as overdue')
    def mark_overdue(self, request, pk=None):
        """Mark an installment as overdue."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        installment = self.get_object()
        
        if installment.status == 'paid':
            return Response({'error': 'Cannot mark paid installment as overdue'}, status=status.HTTP_400_BAD_REQUEST)
        
        installment.status = 'overdue'
        installment.save()
        
        return Response({'message': 'Installment marked as overdue successfully'})

    @action(detail=True, methods=['post'])
    @extend_schema(tags=['Finance'], summary='Extend the due date for an installment')
    def extend_due_date(self, request, pk=None):
        """Extend the due date for an installment."""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        installment = self.get_object()
        new_due_date = request.data.get('new_due_date')
        reason = request.data.get('reason', '')
        
        if not new_due_date:
            return Response({'error': 'new_due_date required'}, status=status.HTTP_400_BAD_REQUEST)
        
        installment.due_date = new_due_date
        installment.extension_reason = reason
        installment.save()
        
        return Response({'message': 'Due date extended successfully'})

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get all due installments')
    def due_installments(self, request):
        """Get all due installments."""
        now = timezone.now().date()
        due_installments = self.queryset.filter(
            due_date__lte=now,
            status='pending'
        )
        serializer = self.get_serializer(due_installments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get all overdue installments')
    def overdue_installments(self, request):
        """Get all overdue installments."""
        now = timezone.now().date()
        overdue_installments = self.queryset.filter(
            due_date__lt=now,
            status__in=['pending', 'overdue']
        )
        serializer = self.get_serializer(overdue_installments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get upcoming installments (due in next 7 days)')
    def upcoming_installments(self, request):
        """Get upcoming installments (due in next 7 days)."""
        from datetime import timedelta
        
        now = timezone.now().date()
        next_week = now + timedelta(days=7)
        
        upcoming_installments = self.queryset.filter(
            due_date__range=[now, next_week],
            status='pending'
        )
        serializer = self.get_serializer(upcoming_installments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get all installments for a specific payment plan')
    def by_payment_plan(self, request):
        """Get all installments for a specific payment plan."""
        payment_plan_id = request.query_params.get('payment_plan_id')
        if not payment_plan_id:
            return Response({'error': 'payment_plan_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        installments = self.queryset.filter(payment_plan_id=payment_plan_id)
        serializer = self.get_serializer(installments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @extend_schema(tags=['Finance'], summary='Get payment plan installment statistics')
    def statistics(self, request):
        """Get payment plan installment statistics."""
        queryset = self.get_queryset()
        
        # Get date range from query params
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(due_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(due_date__lte=end_date)
        
        stats = {
            'total_installments': queryset.count(),
            'paid_installments': queryset.filter(status='paid').count(),
            'pending_installments': queryset.filter(status='pending').count(),
            'overdue_installments': queryset.filter(status='overdue').count(),
            'total_amount': queryset.aggregate(total=Sum('amount'))['total'] or 0,
            'paid_amount': queryset.filter(status='paid').aggregate(total=Sum('amount'))['total'] or 0,
            'pending_amount': queryset.filter(status='pending').aggregate(total=Sum('amount'))['total'] or 0,
            'overdue_amount': queryset.filter(status='overdue').aggregate(total=Sum('amount'))['total'] or 0,
            'by_status': queryset.values('status').annotate(
                count=Count('id'),
                total_amount=Sum('amount')
            ).order_by('-count')
        }
        
        return Response(stats)

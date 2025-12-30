"""
Finance statistics views for the dashboard.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import (
    FeeStructure, Invoice, Payment, FinancialAid,
    PaymentPlan, Refund, FinancialReport
)
from core.models import University, Account
from admissions.models import Student


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def finance_stats(request):
    """Get comprehensive finance statistics for the dashboard."""
    try:
        # Get user's active account and university
        try:
            account = Account.objects.get(user=request.user, status='active')
            university = account.university
        except Account.DoesNotExist:
            return Response({
                'error': 'No active account found'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get date ranges
        now = timezone.now().date()
        this_month_start = now.replace(day=1)
        last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)
        last_month_end = this_month_start - timedelta(days=1)
        
        # Revenue statistics
        total_revenue = Payment.objects.filter(
            student__university=university,
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        this_month_revenue = Payment.objects.filter(
            student__university=university,
            status='completed',
            created_at__date__gte=this_month_start
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        last_month_revenue = Payment.objects.filter(
            student__university=university,
            status='completed',
            created_at__date__range=[last_month_start, last_month_end]
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Outstanding fees
        outstanding_fees = Invoice.objects.filter(
            university=university,
            status__in=['sent', 'draft'],
            balance_amount__gt=0
        ).aggregate(total=Sum('balance_amount'))['total'] or 0
        
        # Overdue invoices
        overdue_invoices = Invoice.objects.filter(
            university=university,
            due_date__lt=now,
            status__in=['sent', 'draft'],
            balance_amount__gt=0
        ).count()
        
        # Active students
        active_students = Student.objects.filter(
            university=university,
            status='active'
        ).count()
        
        # Fee structures
        total_fee_structures = FeeStructure.objects.filter(university=university).count()
        active_fee_structures = FeeStructure.objects.filter(
            university=university,
            is_active=True
        ).count()
        
        # Payment plans
        total_payment_plans = PaymentPlan.objects.filter(university=university).count()
        active_payment_plans = PaymentPlan.objects.filter(
            university=university,
            is_active=True
        ).count()
        
        # Financial aid
        total_financial_aid = FinancialAid.objects.filter(university=university).count()
        active_financial_aid = FinancialAid.objects.filter(
            university=university,
            is_active=True
        ).count()
        
        # Recent payments (last 7 days)
        recent_payments = Payment.objects.filter(
            student__university=university,
            status='completed',
            created_at__date__gte=now - timedelta(days=7)
        ).count()
        
        # Calculate percentage changes
        revenue_change = 0
        if last_month_revenue > 0:
            revenue_change = ((this_month_revenue - last_month_revenue) / last_month_revenue) * 100
        
        return Response({
            'revenue': {
                'total': float(total_revenue),
                'this_month': float(this_month_revenue),
                'last_month': float(last_month_revenue),
                'change_percentage': round(revenue_change, 2),
                'currency': 'UGX'
            },
            'outstanding': {
                'total': float(outstanding_fees),
                'overdue_count': overdue_invoices,
                'currency': 'UGX'
            },
            'students': {
                'active_count': active_students,
                'with_outstanding_fees': Student.objects.filter(
                    university=university,
                    status='active',
                    invoices__balance_amount__gt=0
                ).distinct().count()
            },
            'fee_structures': {
                'total': total_fee_structures,
                'active': active_fee_structures
            },
            'payment_plans': {
                'total': total_payment_plans,
                'active': active_payment_plans
            },
            'financial_aid': {
                'total': total_financial_aid,
                'active': active_financial_aid
            },
            'recent_activity': {
                'payments_last_7_days': recent_payments
            },
            'period': {
                'current_month': this_month_start.isoformat(),
                'last_month_start': last_month_start.isoformat(),
                'last_month_end': last_month_end.isoformat()
            },
            'generated_at': timezone.now().isoformat()
        })
        
    except Exception as e:
        return Response({
            'error': f'Error generating finance statistics: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

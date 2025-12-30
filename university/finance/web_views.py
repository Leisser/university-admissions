"""
Web views for finance system.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Sum, Count
from .models import (
    FeeStructure, Invoice, Payment, FinancialAid,
    PaymentPlan, Refund, FinancialReport
)
from core.models import University
from admissions.models import Student


@login_required
def finance_dashboard(request):
    """Financial dashboard for staff."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    
    # Get financial summary data
    total_revenue = Payment.objects.filter(
        student__university=university,
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    outstanding_fees = Invoice.objects.filter(
        university=university,
        status__in=['sent', 'draft'],
        balance_amount__gt=0
    ).aggregate(total=Sum('balance_amount'))['total'] or 0
    
    active_students = Student.objects.filter(
        university=university,
        status='active'
    ).count()
    
    overdue_invoices = Invoice.objects.filter(
        university=university,
        due_date__lt=timezone.now().date(),
        status__in=['sent', 'draft']
    ).count()
    
    context = {
        'total_revenue': total_revenue,
        'outstanding_fees': outstanding_fees,
        'active_students': active_students,
        'overdue_invoices': overdue_invoices,
        'university': university,
    }
    
    return render(request, 'finance/dashboard.html', context)


@login_required
def student_finance_portal(request):
    """Student financial portal."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    account = request.user.active_account
    if account.account_type != 'student':
        messages.error(request, 'Access denied. This portal is for students only.')
        return redirect('dashboard_view')
    
    # Get student profile
    try:
        student = Student.objects.get(user=request.user, university=account.university)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('dashboard_view')
    
    # Get financial summary
    invoices = Invoice.objects.filter(student=student)
    total_outstanding = invoices.aggregate(total=Sum('balance_amount'))['total'] or 0
    total_paid = invoices.aggregate(total=Sum('paid_amount'))['total'] or 0
    
    overdue_amount = invoices.filter(
        due_date__lt=timezone.now().date(),
        status__in=['sent', 'draft']
    ).aggregate(total=Sum('balance_amount'))['total'] or 0
    
    financial_aid = FinancialAid.objects.filter(
        student=student,
        status__in=['approved', 'active']
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'student': student,
        'total_outstanding': total_outstanding,
        'total_paid': total_paid,
        'overdue_amount': overdue_amount,
        'financial_aid': financial_aid,
        'invoices': invoices.order_by('-created_at')[:5],
    }
    
    return render(request, 'finance/student_portal.html', context)


@login_required
def fee_structures_view(request):
    """View fee structures."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    fee_structures = FeeStructure.objects.filter(university=university).order_by('-created_at')
    
    context = {
        'fee_structures': fee_structures,
        'university': university,
    }
    
    return render(request, 'finance/fee_structures.html', context)


@login_required
def invoices_view(request):
    """View invoices."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    account = request.user.active_account
    
    if account.account_type == 'student':
        # Students can only see their own invoices
        try:
            student = Student.objects.get(user=request.user, university=university)
            invoices = Invoice.objects.filter(student=student).order_by('-created_at')
        except Student.DoesNotExist:
            invoices = Invoice.objects.none()
    else:
        # Staff can see all invoices in their university
        invoices = Invoice.objects.filter(university=university).order_by('-created_at')
    
    context = {
        'invoices': invoices,
        'university': university,
        'is_student': account.account_type == 'student',
    }
    
    return render(request, 'finance/invoices.html', context)


@login_required
def payments_view(request):
    """View payments."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    account = request.user.active_account
    
    if account.account_type == 'student':
        # Students can only see their own payments
        try:
            student = Student.objects.get(user=request.user, university=university)
            payments = Payment.objects.filter(student=student).order_by('-created_at')
        except Student.DoesNotExist:
            payments = Payment.objects.none()
    else:
        # Staff can see all payments in their university
        payments = Payment.objects.filter(student__university=university).order_by('-created_at')
    
    context = {
        'payments': payments,
        'university': university,
        'is_student': account.account_type == 'student',
    }
    
    return render(request, 'finance/payments.html', context)


@login_required
def financial_aid_view(request):
    """View financial aid."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    account = request.user.active_account
    
    if account.account_type == 'student':
        # Students can only see their own financial aid
        try:
            student = Student.objects.get(user=request.user, university=university)
            financial_aids = FinancialAid.objects.filter(student=student).order_by('-created_at')
        except Student.DoesNotExist:
            financial_aids = FinancialAid.objects.none()
    else:
        # Staff can see all financial aid in their university
        financial_aids = FinancialAid.objects.filter(university=university).order_by('-created_at')
    
    context = {
        'financial_aids': financial_aids,
        'university': university,
        'is_student': account.account_type == 'student',
    }
    
    return render(request, 'finance/financial_aid.html', context)


@login_required
def payment_plans_view(request):
    """View payment plans."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    account = request.user.active_account
    
    if account.account_type == 'student':
        # Students can only see their own payment plans
        try:
            student = Student.objects.get(user=request.user, university=university)
            payment_plans = PaymentPlan.objects.filter(student=student).order_by('-created_at')
        except Student.DoesNotExist:
            payment_plans = PaymentPlan.objects.none()
    else:
        # Staff can see all payment plans in their university
        payment_plans = PaymentPlan.objects.filter(student__university=university).order_by('-created_at')
    
    context = {
        'payment_plans': payment_plans,
        'university': university,
        'is_student': account.account_type == 'student',
    }
    
    return render(request, 'finance/payment_plans.html', context)


@login_required
def refunds_view(request):
    """View refunds."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    account = request.user.active_account
    
    if account.account_type == 'student':
        # Students can only see their own refunds
        try:
            student = Student.objects.get(user=request.user, university=university)
            refunds = Refund.objects.filter(student=student).order_by('-created_at')
        except Student.DoesNotExist:
            refunds = Refund.objects.none()
    else:
        # Staff can see all refunds in their university
        refunds = Refund.objects.filter(student__university=university).order_by('-created_at')
    
    context = {
        'refunds': refunds,
        'university': university,
        'is_student': account.account_type == 'student',
    }
    
    return render(request, 'finance/refunds.html', context)


@login_required
def reports_view(request):
    """View financial reports."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    reports = FinancialReport.objects.filter(university=university).order_by('-created_at')
    
    context = {
        'reports': reports,
        'university': university,
    }
    
    return render(request, 'finance/reports.html', context)


@login_required
@require_http_methods(["POST"])
def create_payment(request):
    """Create a new payment."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        return JsonResponse({'error': 'No active account found.'}, status=400)
    
    try:
        invoice_id = request.POST.get('invoice_id')
        amount = float(request.POST.get('amount'))
        payment_method = request.POST.get('payment_method')
        transaction_id = request.POST.get('transaction_id')
        notes = request.POST.get('notes', '')
        
        invoice = get_object_or_404(Invoice, id=invoice_id)
        
        # Create payment
        payment = Payment.objects.create(
            invoice=invoice,
            student=invoice.student,
            amount=amount,
            payment_method=payment_method,
            transaction_id=transaction_id,
            notes=notes,
            processed_by=request.user
        )
        
        # Mark payment as completed
        payment.mark_completed()
        
        messages.success(request, 'Payment created successfully.')
        return JsonResponse({'success': True, 'payment_id': str(payment.id)})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_http_methods(["POST"])
def approve_financial_aid(request):
    """Approve financial aid."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        return JsonResponse({'error': 'No active account found.'}, status=400)
    
    try:
        aid_id = request.POST.get('aid_id')
        approved_amount = float(request.POST.get('approved_amount', 0))
        
        financial_aid = get_object_or_404(FinancialAid, id=aid_id)
        financial_aid.approve(request.user, approved_amount)
        
        messages.success(request, 'Financial aid approved successfully.')
        return JsonResponse({'success': True})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_http_methods(["POST"])
def process_refund(request):
    """Process a refund."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        return JsonResponse({'error': 'No active account found.'}, status=400)
    
    try:
        refund_id = request.POST.get('refund_id')
        refund = get_object_or_404(Refund, id=refund_id)
        refund.process(request.user)
        
        messages.success(request, 'Refund processed successfully.')
        return JsonResponse({'success': True})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def generate_report(request):
    """Generate a financial report."""
    if not hasattr(request.user, 'active_account') or not request.user.active_account:
        messages.error(request, 'No active account found.')
        return redirect('enhanced_login_view')
    
    university = request.user.active_account.university
    
    if request.method == 'POST':
        report_type = request.POST.get('report_type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        report_name = request.POST.get('report_name')
        
        # Create report
        report = FinancialReport.objects.create(
            university=university,
            report_type=report_type,
            report_name=report_name,
            start_date=start_date,
            end_date=end_date,
            generated_by=request.user
        )
        
        # Generate report data
        report.generate_report(request.user)
        
        messages.success(request, 'Report generated successfully.')
        return redirect('finance_reports')
    
    context = {
        'university': university,
    }
    
    return render(request, 'finance/generate_report.html', context)

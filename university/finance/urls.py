"""
URL configuration for finance app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, web_views, views_missing, views_stats

# Main router for existing ViewSets
router = DefaultRouter()
router.register(r'fee-types', views.FeeTypeViewSet)
router.register(r'fee-structures', views.FeeStructureViewSet)
router.register(r'invoices', views.InvoiceViewSet)
router.register(r'payments', views.PaymentViewSet)
router.register(r'financial-aid', views.FinancialAidViewSet)
router.register(r'payment-plans', views.PaymentPlanViewSet)
router.register(r'refunds', views.RefundViewSet)
router.register(r'reports', views.FinancialReportViewSet)

# Additional router for missing ViewSets
additional_router = DefaultRouter()
additional_router.register(r'invoice-items', views_missing.InvoiceItemViewSet)
additional_router.register(r'payment-plan-installments', views_missing.PaymentPlanInstallmentViewSet)

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
    path('', include(additional_router.urls)),
    
    # Statistics endpoint
    path('stats/', views_stats.finance_stats, name='finance_stats'),
    
    # Web views
    path('dashboard/', web_views.finance_dashboard, name='finance_dashboard'),
    path('student-portal/', web_views.student_finance_portal, name='student_finance_portal'),
    path('fee-structures/', web_views.fee_structures_view, name='finance_fee_structures'),
    path('invoices/', web_views.invoices_view, name='finance_invoices'),
    path('payments/', web_views.payments_view, name='finance_payments'),
    path('financial-aid/', web_views.financial_aid_view, name='finance_financial_aid'),
    path('payment-plans/', web_views.payment_plans_view, name='finance_payment_plans'),
    path('refunds/', web_views.refunds_view, name='finance_refunds'),
    path('reports/', web_views.reports_view, name='finance_reports'),
    path('generate-report/', web_views.generate_report, name='finance_generate_report'),
    
    # Student-specific views
    path('student/invoices/', web_views.invoices_view, name='student_invoices'),
    path('student/payments/', web_views.payments_view, name='student_payments'),
    path('student/financial-aid/', web_views.financial_aid_view, name='student_financial_aid'),
    path('student/payment-plans/', web_views.payment_plans_view, name='student_payment_plans'),
    path('make-payment/', web_views.create_payment, name='make_payment'),
    
    # Action endpoints
    path('approve-financial-aid/', web_views.approve_financial_aid, name='approve_financial_aid'),
    path('process-refund/', web_views.process_refund, name='process_refund'),
]

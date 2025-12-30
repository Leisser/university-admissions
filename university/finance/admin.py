"""
Admin interface for finance models.
"""
from django.contrib import admin
from .models import (
    FeeStructure, Invoice, InvoiceItem, Payment, FinancialAid,
    PaymentPlan, PaymentPlanInstallment, Refund, FinancialReport
)


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'university', 'program', 'fee_type', 'fee_name', 'amount', 'currency', 'is_active', 'created_at']
    list_filter = ['fee_type', 'payment_frequency', 'is_mandatory', 'is_active', 'university', 'created_at']
    search_fields = ['uni_id', 'fee_name', 'university__name', 'program__name', 'description']
    readonly_fields = ['id', 'uni_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'university', 'program', 'academic_year')
        }),
        ('Fee Details', {
            'fields': ('fee_type', 'fee_name', 'amount', 'currency', 'payment_frequency')
        }),
        ('Timing and Late Fees', {
            'fields': ('due_date', 'late_fee_amount', 'late_fee_percentage')
        }),
        ('Status and Information', {
            'fields': ('is_mandatory', 'is_active', 'description', 'notes')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'invoice_number', 'student', 'university', 'status', 'total_amount', 'paid_amount', 'balance_amount', 'due_date', 'created_at']
    list_filter = ['status', 'university', 'academic_year', 'created_at']
    search_fields = ['uni_id', 'invoice_number', 'student__user__email', 'student__user__first_name', 'student__user__last_name']
    readonly_fields = ['id', 'uni_id', 'invoice_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'invoice_number', 'student', 'university')
        }),
        ('Invoice Details', {
            'fields': ('status', 'academic_year', 'semester')
        }),
        ('Financial Information', {
            'fields': ('subtotal', 'tax_amount', 'discount_amount', 'late_fee_amount', 'total_amount', 'paid_amount', 'balance_amount')
        }),
        ('Dates', {
            'fields': ('invoice_date', 'due_date', 'paid_date')
        }),
        ('Additional Information', {
            'fields': ('description', 'notes', 'created_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'fee_structure', 'description', 'quantity', 'unit_price', 'total_price', 'created_at']
    list_filter = ['fee_structure__fee_type', 'created_at']
    search_fields = ['invoice__invoice_number', 'description', 'fee_structure__fee_name']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'invoice', 'fee_structure')
        }),
        ('Item Details', {
            'fields': ('description', 'quantity', 'unit_price', 'total_price')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'payment_number', 'student', 'invoice', 'amount', 'payment_method', 'status', 'payment_date', 'created_at']
    list_filter = ['payment_method', 'status', 'student__university', 'created_at']
    search_fields = ['uni_id', 'payment_number', 'student__user__email', 'transaction_id', 'reference_number', 'receipt_number']
    readonly_fields = ['id', 'uni_id', 'payment_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'payment_number', 'invoice', 'student')
        }),
        ('Payment Details', {
            'fields': ('amount', 'payment_method', 'status')
        }),
        ('Transaction Information', {
            'fields': ('transaction_id', 'reference_number', 'receipt_number')
        }),
        ('Dates', {
            'fields': ('payment_date', 'processed_date')
        }),
        ('Additional Information', {
            'fields': ('notes', 'processed_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FinancialAid)
class FinancialAidAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'student', 'university', 'aid_type', 'aid_name', 'total_amount', 'disbursed_amount', 'remaining_amount', 'status', 'created_at']
    list_filter = ['aid_type', 'status', 'university', 'created_at']
    search_fields = ['uni_id', 'aid_name', 'student__user__email', 'student__user__first_name', 'student__user__last_name']
    readonly_fields = ['id', 'uni_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'student', 'university')
        }),
        ('Aid Details', {
            'fields': ('aid_type', 'aid_name', 'description')
        }),
        ('Financial Information', {
            'fields': ('total_amount', 'disbursed_amount', 'remaining_amount')
        }),
        ('Terms and Conditions', {
            'fields': ('interest_rate', 'repayment_period', 'grace_period', 'terms_conditions')
        }),
        ('Status and Dates', {
            'fields': ('status', 'application_date', 'approval_date', 'start_date', 'end_date')
        }),
        ('Additional Information', {
            'fields': ('notes', 'approved_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PaymentPlan)
class PaymentPlanAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'student', 'plan_name', 'total_amount', 'number_of_installments', 'installment_amount', 'status', 'start_date', 'end_date', 'created_at']
    list_filter = ['status', 'student__university', 'created_at']
    search_fields = ['uni_id', 'plan_name', 'student__user__email', 'student__user__first_name', 'student__user__last_name']
    readonly_fields = ['id', 'uni_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'student', 'invoice')
        }),
        ('Plan Details', {
            'fields': ('plan_name', 'total_amount', 'number_of_installments', 'installment_amount')
        }),
        ('Status and Dates', {
            'fields': ('status', 'start_date', 'end_date')
        }),
        ('Additional Information', {
            'fields': ('description', 'terms_conditions', 'notes', 'created_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PaymentPlanInstallment)
class PaymentPlanInstallmentAdmin(admin.ModelAdmin):
    list_display = ['payment_plan', 'installment_number', 'amount', 'due_date', 'status', 'paid_date', 'created_at']
    list_filter = ['status', 'payment_plan__student__university', 'created_at']
    search_fields = ['payment_plan__plan_name', 'payment_plan__student__user__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'payment_plan', 'installment_number')
        }),
        ('Installment Details', {
            'fields': ('amount', 'due_date', 'status')
        }),
        ('Payment Information', {
            'fields': ('paid_date', 'paid_amount', 'payment')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'refund_number', 'student', 'refund_type', 'requested_amount', 'approved_amount', 'processed_amount', 'status', 'request_date', 'created_at']
    list_filter = ['refund_type', 'status', 'student__university', 'created_at']
    search_fields = ['uni_id', 'refund_number', 'student__user__email', 'student__user__first_name', 'student__user__last_name']
    readonly_fields = ['id', 'uni_id', 'refund_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'refund_number', 'student', 'payment')
        }),
        ('Refund Details', {
            'fields': ('refund_type', 'requested_amount', 'approved_amount', 'processed_amount', 'status')
        }),
        ('Reasons and Information', {
            'fields': ('reason', 'description', 'notes')
        }),
        ('Processing Information', {
            'fields': ('requested_by', 'approved_by', 'processed_by')
        }),
        ('Dates', {
            'fields': ('request_date', 'approval_date', 'processing_date', 'completion_date')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    list_display = ['uni_id', 'university', 'report_type', 'report_name', 'start_date', 'end_date', 'is_generated', 'generated_at', 'created_at']
    list_filter = ['report_type', 'is_generated', 'university', 'created_at']
    search_fields = ['uni_id', 'report_name', 'university__name', 'description']
    readonly_fields = ['id', 'uni_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'uni_id', 'university')
        }),
        ('Report Details', {
            'fields': ('report_type', 'report_name', 'description')
        }),
        ('Date Range', {
            'fields': ('start_date', 'end_date')
        }),
        ('Report Data', {
            'fields': ('report_data',)
        }),
        ('File Information', {
            'fields': ('file_path', 'file_size')
        }),
        ('Status and Information', {
            'fields': ('is_generated', 'generated_at', 'generated_by')
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

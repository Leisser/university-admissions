"""
Missing serializers for finance models.
"""
from rest_framework import serializers
from .models import InvoiceItem, PaymentPlanInstallment


class InvoiceItemSerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(source='invoice.invoice_number', read_only=True)
    student_name = serializers.CharField(source='invoice.student.user.get_full_name', read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = InvoiceItem
        fields = [
            'id', 'invoice', 'invoice_number', 'student_name', 'item_name',
            'description', 'item_type', 'quantity', 'unit_price', 'total_amount',
            'is_taxable', 'tax_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_amount(self, obj):
        return obj.total_amount


class PaymentPlanInstallmentSerializer(serializers.ModelSerializer):
    payment_plan_name = serializers.CharField(source='payment_plan.name', read_only=True)
    student_name = serializers.CharField(source='payment_plan.student.user.get_full_name', read_only=True)
    student_id = serializers.CharField(source='payment_plan.student.student_id', read_only=True)
    is_due = serializers.SerializerMethodField()
    days_overdue = serializers.SerializerMethodField()

    class Meta:
        model = PaymentPlanInstallment
        fields = [
            'id', 'payment_plan', 'payment_plan_name', 'student_name', 'student_id',
            'installment_number', 'amount', 'due_date', 'status', 'is_due',
            'days_overdue', 'paid_at', 'payment_reference', 'extension_reason',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_due(self, obj):
        return obj.is_due

    def get_days_overdue(self, obj):
        return obj.days_overdue

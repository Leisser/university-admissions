"""
Serializers for finance models.
"""
from rest_framework import serializers
from .models import (
    FeeType, FeeStructure, Invoice, InvoiceItem, Payment, FinancialAid,
    PaymentPlan, PaymentPlanInstallment, Refund, FinancialReport
)
from core.models import University
from admissions.models import Program, Student


class FeeTypeSerializer(serializers.ModelSerializer):
    university = serializers.StringRelatedField(read_only=True)
    university_id = serializers.UUIDField(write_only=True)
    fee_structures_count = serializers.SerializerMethodField()

    class Meta:
        model = FeeType
        fields = [
            'id', 'university', 'university_id', 'code', 'name', 'description',
            'is_mandatory', 'is_active', 'fee_structures_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_fee_structures_count(self, obj):
        """Get count of fee structures using this fee type."""
        return obj.fee_structures.count()

    def validate_code(self, value):
        """Validate that code is unique within university."""
        university_id = self.initial_data.get('university_id')
        if university_id:
            if FeeType.objects.filter(university_id=university_id, code=value.upper()).exists():
                raise serializers.ValidationError("A fee type with this code already exists for this university.")
        return value.upper()


class FeeStructureSerializer(serializers.ModelSerializer):
    university = serializers.StringRelatedField(read_only=True)
    program = serializers.StringRelatedField(read_only=True)
    fee_type = FeeTypeSerializer(read_only=True)
    university_id = serializers.UUIDField(write_only=True)
    program_id = serializers.UUIDField(write_only=True)
    fee_type_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = FeeStructure
        fields = [
            'id', 'uni_id', 'university', 'university_id', 'program', 'program_id',
            'academic_year', 'fee_type', 'fee_type_id', 'fee_name', 'amount', 'currency',
            'payment_frequency', 'due_date', 'late_fee_amount', 'late_fee_percentage',
            'is_mandatory', 'is_active', 'description', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


class InvoiceItemSerializer(serializers.ModelSerializer):
    fee_structure = FeeStructureSerializer(read_only=True)
    fee_structure_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = InvoiceItem
        fields = [
            'id', 'invoice', 'fee_structure', 'fee_structure_id', 'description',
            'quantity', 'unit_price', 'total_price', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'total_price', 'created_at']


class InvoiceSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    university = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    university_id = serializers.UUIDField(write_only=True)
    items = InvoiceItemSerializer(many=True, read_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    days_overdue = serializers.IntegerField(read_only=True)

    class Meta:
        model = Invoice
        fields = [
            'id', 'uni_id', 'invoice_number', 'student', 'student_id', 'university', 'university_id',
            'status', 'academic_year', 'semester', 'subtotal', 'tax_amount', 'discount_amount',
            'late_fee_amount', 'total_amount', 'paid_amount', 'balance_amount',
            'invoice_date', 'due_date', 'paid_date', 'description', 'notes',
            'created_by', 'items', 'student_name', 'is_overdue', 'days_overdue',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'invoice_number', 'balance_amount', 'created_at', 'updated_at']


class PaymentSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    invoice = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    invoice_id = serializers.UUIDField(write_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    invoice_number = serializers.CharField(source='invoice.invoice_number', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'uni_id', 'payment_number', 'invoice', 'invoice_id', 'student', 'student_id',
            'amount', 'payment_method', 'status', 'transaction_id', 'reference_number',
            'receipt_number', 'payment_date', 'processed_date', 'notes', 'processed_by',
            'student_name', 'invoice_number', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'payment_number', 'created_at', 'updated_at']


class FinancialAidSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    university = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    university_id = serializers.UUIDField(write_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)

    class Meta:
        model = FinancialAid
        fields = [
            'id', 'uni_id', 'student', 'student_id', 'university', 'university_id',
            'aid_type', 'aid_name', 'description', 'total_amount', 'disbursed_amount',
            'remaining_amount', 'interest_rate', 'repayment_period', 'grace_period',
            'status', 'application_date', 'approval_date', 'start_date', 'end_date',
            'terms_conditions', 'notes', 'approved_by', 'student_name', 'approved_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'remaining_amount', 'created_at', 'updated_at']


class PaymentPlanInstallmentSerializer(serializers.ModelSerializer):
    payment = PaymentSerializer(read_only=True)
    payment_id = serializers.UUIDField(write_only=True, required=False)
    is_overdue = serializers.BooleanField(read_only=True)
    days_overdue = serializers.IntegerField(read_only=True)

    class Meta:
        model = PaymentPlanInstallment
        fields = [
            'id', 'payment_plan', 'installment_number', 'amount', 'due_date', 'status',
            'paid_date', 'paid_amount', 'payment', 'payment_id', 'notes',
            'is_overdue', 'days_overdue', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PaymentPlanSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    invoice = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    invoice_id = serializers.UUIDField(write_only=True)
    installments = PaymentPlanInstallmentSerializer(many=True, read_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    invoice_number = serializers.CharField(source='invoice.invoice_number', read_only=True)
    progress_percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = PaymentPlan
        fields = [
            'id', 'uni_id', 'student', 'student_id', 'invoice', 'invoice_id',
            'plan_name', 'total_amount', 'number_of_installments', 'installment_amount',
            'status', 'start_date', 'end_date', 'description', 'terms_conditions',
            'notes', 'created_by', 'installments', 'student_name', 'invoice_number',
            'progress_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


class RefundSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    payment = serializers.StringRelatedField(read_only=True)
    student_id = serializers.UUIDField(write_only=True)
    payment_id = serializers.UUIDField(write_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    payment_number = serializers.CharField(source='payment.payment_number', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)

    class Meta:
        model = Refund
        fields = [
            'id', 'uni_id', 'refund_number', 'student', 'student_id', 'payment', 'payment_id',
            'refund_type', 'requested_amount', 'approved_amount', 'processed_amount',
            'status', 'reason', 'description', 'notes', 'requested_by', 'approved_by',
            'processed_by', 'request_date', 'approval_date', 'processing_date',
            'completion_date', 'student_name', 'payment_number', 'requested_by_name',
            'approved_by_name', 'processed_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'refund_number', 'created_at', 'updated_at']


class FinancialReportSerializer(serializers.ModelSerializer):
    university = serializers.StringRelatedField(read_only=True)
    university_id = serializers.UUIDField(write_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)

    class Meta:
        model = FinancialReport
        fields = [
            'id', 'uni_id', 'university', 'university_id', 'report_type', 'report_name',
            'description', 'start_date', 'end_date', 'report_data', 'file_path',
            'file_size', 'is_generated', 'generated_at', 'generated_by',
            'generated_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'uni_id', 'created_at', 'updated_at']


# Specialized serializers for specific operations
class InvoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating invoices with items."""
    items = InvoiceItemSerializer(many=True, write_only=True)

    class Meta:
        model = Invoice
        fields = [
            'student_id', 'university_id', 'academic_year', 'semester',
            'due_date', 'description', 'notes', 'items'
        ]

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        invoice = Invoice.objects.create(**validated_data)
        
        for item_data in items_data:
            InvoiceItem.objects.create(invoice=invoice, **item_data)
        
        return invoice


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments."""
    
    class Meta:
        model = Payment
        fields = [
            'invoice_id', 'student_id', 'amount', 'payment_method',
            'transaction_id', 'reference_number', 'receipt_number', 'notes'
        ]

    def create(self, validated_data):
        payment = Payment.objects.create(**validated_data)
        payment.mark_completed()
        return payment


class FinancialAidCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating financial aid applications."""
    
    class Meta:
        model = FinancialAid
        fields = [
            'student_id', 'university_id', 'aid_type', 'aid_name', 'description',
            'total_amount', 'interest_rate', 'repayment_period', 'grace_period',
            'start_date', 'end_date', 'terms_conditions', 'notes'
        ]


class PaymentPlanCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payment plans."""
    
    class Meta:
        model = PaymentPlan
        fields = [
            'student_id', 'invoice_id', 'plan_name', 'total_amount',
            'number_of_installments', 'start_date', 'end_date',
            'description', 'terms_conditions', 'notes'
        ]

    def create(self, validated_data):
        payment_plan = PaymentPlan.objects.create(**validated_data)
        
        # Create installments
        installment_amount = payment_plan.installment_amount
        start_date = payment_plan.start_date
        
        for i in range(payment_plan.number_of_installments):
            # Calculate due date for each installment
            due_date = start_date + timezone.timedelta(days=30 * (i + 1))
            
            PaymentPlanInstallment.objects.create(
                payment_plan=payment_plan,
                installment_number=i + 1,
                amount=installment_amount,
                due_date=due_date
            )
        
        return payment_plan


class RefundCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating refund requests."""
    
    class Meta:
        model = Refund
        fields = [
            'student_id', 'payment_id', 'refund_type', 'requested_amount',
            'reason', 'description', 'notes'
        ]

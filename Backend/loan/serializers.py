from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Customer, Loan, Payment, CustomerActivity, 
    LoanProduct, Document, Notification, RepaymentSchedule
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    date_joined = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = Customer
        fields = ['id', 'user', 'first_name', 'last_name', 'email', 'phone',
                  'address', 'identity_number', 'passport_photo', 'crb_document',
                  'date_joined', 'is_active']


class LoanProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanProduct
        fields = ['id', 'name', 'category', 'description', 'min_amount',
                  'max_amount', 'interest_rate', 'min_term', 'max_term',
                  'processing_fee', 'features', 'requirements', 'is_active']


class LoanSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    loan_product = LoanProductSerializer(read_only=True)
    application_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    approval_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    due_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = Loan
        fields = ['id', 'customer', 'loan_product', 'amount', 'interest_rate',
                  'term_months', 'purpose', 'status', 'application_date',
                  'crb_review_status', 'crb_reviewed_at', 'crb_review_notes',
                  'approval_date', 'due_date', 'monthly_payment', 'total_repaid',
                  'progress_percentage', 'employment_status', 'income',
                  'employer_name', 'employment_duration', 'collateral_type',
                  'collateral_value']


class PaymentSerializer(serializers.ModelSerializer):
    loan = LoanSerializer(read_only=True)
    payment_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = Payment
        fields = ['id', 'loan', 'scheduled_payment', 'amount', 'payment_date',
                  'payment_method', 'notes']


class CustomerActivitySerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    timestamp = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = CustomerActivity
        fields = ['id', 'customer', 'activity_type', 'description', 'timestamp', 'ip_address']


class DocumentSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    upload_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = Document
        fields = ['id', 'customer', 'document_type', 'file', 'upload_date', 'is_verified']


class NotificationSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = Notification
        fields = ['id', 'customer', 'notification_type', 'title', 'message', 'read', 'created_at']


class RepaymentScheduleSerializer(serializers.ModelSerializer):
    loan = LoanSerializer(read_only=True)
    due_date = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = RepaymentSchedule
        fields = ['id', 'loan', 'installment_number', 'due_date', 'amount',
                  'principal', 'interest', 'balance_after', 'is_paid']


class LoanCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ['loan_product', 'amount', 'term_months', 'purpose',
                  'employment_status', 'income', 'employer_name',
                  'employment_duration', 'collateral_type', 'collateral_value']


class CustomerUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['first_name', 'last_name', 'phone', 'address', 'identity_number', 'passport_photo', 'crb_document']

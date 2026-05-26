from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class LoanProduct(models.Model):
    CATEGORY_CHOICES = [
        ('personal', 'Personal'),
        ('business', 'Business'),
        ('education', 'Education'),
        ('home', 'Home'),
        ('auto', 'Auto'),
    ]
    
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    min_amount = models.DecimalField(max_digits=12, decimal_places=2)
    max_amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    min_term = models.IntegerField()
    max_term = models.IntegerField()
    processing_fee = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    features = models.JSONField(default=list, blank=True)
    requirements = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    identity_number = models.CharField(max_length=50, null=True, blank=True)
    passport_photo = models.ImageField(upload_to='passport_photos/', null=True, blank=True)
    crb_document = models.FileField(upload_to='crb_documents/', null=True, blank=True)
    crb_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending Review'),
        ('clear', 'Clear'),
        ('debt_found', 'Debt Found'),
    ], default='pending')
    crb_reviewed_at = models.DateTimeField(null=True, blank=True)
    crb_review_notes = models.TextField(blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    class Meta:
        ordering = ['-date_joined']


class Loan(models.Model):
    CRB_STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('clear', 'Clear'),
        ('debt_found', 'Debt Found'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('active', 'Active'),
        ('progress', 'In Progress'),
        ('completed', 'Completed'),
        ('defaulted', 'Defaulted'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loans')
    loan_product = models.ForeignKey(LoanProduct, on_delete=models.SET_NULL, null=True, blank=True, related_name='loans')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    term_months = models.IntegerField()
    purpose = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    crb_review_status = models.CharField(max_length=20, choices=CRB_STATUS_CHOICES, default='pending')
    crb_reviewed_at = models.DateTimeField(null=True, blank=True)
    crb_review_notes = models.TextField(blank=True)
    application_date = models.DateTimeField(auto_now_add=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    monthly_payment = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    total_repaid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_penalty = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    penalty_rate = models.DecimalField(max_digits=5, decimal_places=2, default=2.0)  # 2% per month
    
    # Employment information
    employment_status = models.CharField(max_length=50, blank=True)
    income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    employer_name = models.CharField(max_length=200, blank=True)
    employment_duration = models.IntegerField(null=True, blank=True)
    
    # Collateral information
    collateral_type = models.CharField(max_length=50, blank=True)
    collateral_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    
    def __str__(self):
        return f"Loan #{self.id} - {self.customer} - {self.amount}"
    
    def is_overdue(self):
        if self.due_date and self.status in ['active', 'pending']:
            return timezone.now() > self.due_date
        return False
    
    def update_progress(self):
        """Update loan progress based on total repaid amount"""
        if self.amount > 0:
            self.progress_percentage = (self.total_repaid / self.amount) * 100
            self.save(update_fields=['progress_percentage'])
            
            # Update status based on progress
            if self.status == 'active':
                if self.progress_percentage > 0 and self.progress_percentage < 100:
                    self.status = 'progress'
                    self.save(update_fields=['status'])
    
    def check_completion(self):
        """Check if loan is fully paid and update status to completed"""
        if self.total_repaid >= self.amount and self.status in ['active', 'progress']:
            self.status = 'completed'
            self.save(update_fields=['status'])
            return True
        return False
    
    def check_default(self):
        """Check if loan is in default status"""
        if self.is_overdue() and self.status == 'active':
            # Check if more than 30 days overdue
            days_overdue = (timezone.now() - self.due_date).days
            if days_overdue > 30:
                self.status = 'defaulted'
                self.save(update_fields=['status'])
                return True
        return False
    
    def activate_loan(self):
        """Activate loan after approval"""
        if self.status == 'approved':
            from django.utils import timezone
            from datetime import timedelta
            self.status = 'active'
            self.due_date = timezone.now() + timedelta(days=30)
            self.save(update_fields=['status', 'due_date'])
            return True
        return False
    
    class Meta:
        ordering = ['-application_date']


class RepaymentSchedule(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='repayment_schedule')
    installment_number = models.IntegerField()
    due_date = models.DateTimeField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    principal = models.DecimalField(max_digits=12, decimal_places=2)
    interest = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Loan {self.loan.id} - Installment {self.installment_number}"
    
    class Meta:
        ordering = ['installment_number']


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('check', 'Check'),
        ('online', 'Online Payment'),
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('failed', 'Failed'),
    ]
    
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='payments')
    scheduled_payment = models.ForeignKey(RepaymentSchedule, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, null=True)
    penalty_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    days_overdue = models.IntegerField(default=0)
    due_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Payment #{self.id} - {self.loan} - {self.amount}"
    
    def mark_as_paid(self):
        """Mark payment as paid and update loan progress"""
        if self.status == 'pending':
            self.status = 'paid'
            self.save(update_fields=['status'])
            
            # Update loan total repaid (including penalty)
            total_payment = self.amount + self.penalty_amount
            self.loan.total_repaid += total_payment
            self.loan.update_progress()
            self.loan.check_completion()
            return True
        return False
    
    def calculate_penalty(self):
        """Calculate penalty based on days overdue and remaining balance"""
        if self.due_date and self.status == 'pending':
            from django.utils import timezone
            days_overdue = (timezone.now() - self.due_date).days
            
            if days_overdue > 0:
                self.days_overdue = days_overdue
                
                # Calculate penalty based on remaining balance to be paid
                remaining_balance = self.loan.amount - self.loan.total_repaid
                
                # Calculate penalty: 2% of remaining balance per month overdue
                monthly_penalty_rate = self.loan.penalty_rate / 100
                months_overdue = days_overdue / 30  # Convert days to months
                penalty_amount = remaining_balance * monthly_penalty_rate * months_overdue
                
                self.penalty_amount = round(penalty_amount, 2)
                self.save(update_fields=['penalty_amount', 'days_overdue'])
                
                # Update loan total penalty
                self.loan.total_penalty = self.loan.payments.aggregate(
                    total=models.Sum('penalty_amount')
                )['total'] or 0
                self.loan.save(update_fields=['total_penalty'])
                
                return self.penalty_amount
        return 0
    
    def mark_as_overdue(self):
        """Mark payment as overdue"""
        if self.status == 'pending':
            self.status = 'overdue'
            self.save(update_fields=['status'])
            return True
        return False
    
    def mark_as_failed(self):
        """Mark payment as failed"""
        if self.status == 'pending':
            self.status = 'failed'
            self.save(update_fields=['status'])
            return True
        return False
    
    class Meta:
        ordering = ['-payment_date']


class CustomerActivity(models.Model):
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('application', 'Loan Application'),
        ('payment', 'Payment Made'),
        ('profile_update', 'Profile Update'),
        ('document_upload', 'Document Upload'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.customer} - {self.activity_type} - {self.timestamp}"
    
    class Meta:
        ordering = ['-timestamp']


class Document(models.Model):
    DOCUMENT_TYPES = [
        ('id_document', 'Government ID'),
        ('income_proof', 'Income Proof'),
        ('address_proof', 'Address Proof'),
        ('other', 'Other'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='documents/')
    upload_date = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.customer} - {self.get_document_type_display()}"
    
    class Meta:
        ordering = ['-upload_date']


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('loan_submitted', 'Loan Submitted'),
        ('loan_approved', 'Loan Approved'),
        ('loan_rejected', 'Loan Rejected'),
        ('payment_reminder', 'Payment Reminder'),
        ('payment_received', 'Payment Received'),
        ('overdue_notice', 'Overdue Notice'),
        ('profile_update', 'Profile Update'),
        ('document_uploaded', 'Document Uploaded'),
        ('system', 'System'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.customer} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']

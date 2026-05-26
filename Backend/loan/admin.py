from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Customer, Loan, Payment, CustomerActivity, 
    LoanProduct, Document, Notification, RepaymentSchedule
)
from .notification_services import (
    send_loan_approval_notification,
    send_loan_rejection_notification
)


class RepaymentScheduleInline(admin.TabularInline):
    model = RepaymentSchedule
    extra = 0
    readonly_fields = ['installment_number', 'due_date', 'amount', 'principal', 'interest', 'balance_after']


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    readonly_fields = ['upload_date', 'document_type']


@admin.register(LoanProduct)
class LoanProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'min_amount', 'max_amount', 'interest_rate', 'min_term', 'max_term', 'processing_fee', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'description', 'is_active')
        }),
        ('Loan Parameters', {
            'fields': ('min_amount', 'max_amount', 'interest_rate', 'min_term', 'max_term', 'processing_fee')
        }),
        ('Additional Information', {
            'fields': ('features', 'requirements')
        }),
    )


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    inlines = [DocumentInline]
    list_display = ['id', 'first_name', 'last_name', 'email', 'phone', 'identity_number', 'crb_status', 'has_required_documents', 'date_joined', 'is_active']
    list_filter = ['is_active', 'date_joined', 'crb_status']
    search_fields = ['first_name', 'last_name', 'email', 'phone', 'identity_number']
    readonly_fields = ['date_joined']
    actions = ['mark_crb_clear', 'mark_crb_debt_found', 'verify_all_documents']
    
    def has_required_documents(self, obj):
        required_docs = ['id_document', 'passport_photo']
        has_docs = obj.documents.filter(document_type__in=required_docs, is_verified=True).count()
        total_required = len(required_docs)
        return f"{has_docs}/{total_required}"
    has_required_documents.short_description = 'Verified Documents'
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'address')
        }),
        ('Identity & Documents', {
            'fields': ('identity_number', 'passport_photo', 'crb_document')
        }),
        ('CRB Status', {
            'fields': ('crb_status', 'crb_reviewed_at', 'crb_review_notes')
        }),
        ('Account Status', {
            'fields': ('is_active', 'date_joined', 'user')
        }),
    )
    
    def mark_crb_clear(self, request, queryset):
        from django.utils import timezone
        updated_count = 0
        for customer in queryset:
            customer.crb_status = 'clear'
            customer.crb_reviewed_at = timezone.now()
            customer.crb_review_notes = 'CRB check passed - no debts found'
            customer.save()
            updated_count += 1
        self.message_user(request, f'{updated_count} customer(s) marked as CRB clear.')
    mark_crb_clear.short_description = 'Mark selected customers as CRB clear'
    
    def mark_crb_debt_found(self, request, queryset):
        from django.utils import timezone
        updated_count = 0
        for customer in queryset:
            customer.crb_status = 'debt_found'
            customer.crb_reviewed_at = timezone.now()
            customer.crb_review_notes = 'CRB check failed - debts found in other banks'
            customer.save()
            updated_count += 1
        self.message_user(request, f'{updated_count} customer(s) marked as having debts.')
    mark_crb_debt_found.short_description = 'Mark selected customers as having debts'
    
    def verify_all_documents(self, request, queryset):
        updated_count = 0
        for customer in queryset:
            customer.documents.update(is_verified=True)
            updated_count += 1
        self.message_user(request, f'{updated_count} customer(s) had all documents verified.')
    verify_all_documents.short_description = 'Verify all documents for selected customers'


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    inlines = [RepaymentScheduleInline]
    list_display = ['id', 'customer', 'loan_product', 'amount', 'interest_rate', 'term_months', 'colored_status', 'crb_review_status', 'customer_crb_status', 'has_verified_docs', 'application_date', 'due_date']
    list_filter = ['status', 'crb_review_status', 'application_date', 'approval_date', 'loan_product']
    search_fields = ['customer__first_name', 'customer__last_name', 'purpose']
    date_hierarchy = 'application_date'
    readonly_fields = ['application_date', 'monthly_payment', 'crb_reviewed_at']
    
    actions = ['mark_crb_clear', 'mark_crb_debt_found', 'approve_loans', 'reject_loans', 'activate_loans', 'approve_with_verified_docs']
    
    def colored_status(self, obj):
        color_map = {
            'pending': 'red',
            'approved': 'teal',
            'rejected': 'darkred',
            'active': 'blue',
            'progress': 'orange',
            'completed': 'green',
            'defaulted': 'darkred',
        }
        color = color_map.get(obj.status, 'gray')
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, obj.status.upper())
    colored_status.short_description = 'Status'
    
    def customer_crb_status(self, obj):
        return obj.customer.crb_status
    customer_crb_status.short_description = 'Customer CRB Status'
    
    def has_verified_docs(self, obj):
        required_docs = ['id_document', 'passport_photo']
        has_docs = obj.customer.documents.filter(document_type__in=required_docs, is_verified=True).count()
        total_required = len(required_docs)
        return f"{has_docs}/{total_required}"
    has_verified_docs.short_description = 'Verified Docs'
    
    def save_model(self, request, obj, form, change):
        # Check if status is changing
        if change:
            old_obj = Loan.objects.get(pk=obj.pk)
            if old_obj.status != obj.status:
                # Create notification based on status change
                notification_type = f'loan_{obj.status}'
                title = f'Loan {obj.status.title()}'
                message = f'Your loan application for ${obj.amount} has been {obj.status}.'
                
                Notification.objects.create(
                    customer=obj.customer,
                    notification_type=notification_type,
                    title=title,
                    message=message
                )
        super().save_model(request, obj, form, change)

    def mark_crb_clear(self, request, queryset):
        from django.utils import timezone
        from .models import Notification

        updated_count = 0
        for loan in queryset.filter(status='pending'):
            loan.crb_review_status = 'clear'
            loan.crb_reviewed_at = timezone.now()
            loan.crb_review_notes = ''
            loan.save()

            Notification.objects.create(
                customer=loan.customer,
                notification_type='system',
                title='CRB Review Clear',
                message=f'Your loan application for ${loan.amount} passed the CRB review and is awaiting final approval.'
            )
            updated_count += 1

        self.message_user(request, f'{updated_count} loan(s) marked as CRB clear.')
    mark_crb_clear.short_description = 'Mark selected loans as CRB clear'

    def mark_crb_debt_found(self, request, queryset):
        from django.utils import timezone
        from .models import Notification

        updated_count = 0
        for loan in queryset.filter(status='pending'):
            loan.crb_review_status = 'debt_found'
            loan.crb_reviewed_at = timezone.now()
            loan.status = 'rejected'
            loan.save()

            Notification.objects.create(
                customer=loan.customer,
                notification_type='loan_rejected',
                title='Loan Rejected',
                message=f'Your loan application for ${loan.amount} was rejected after CRB review due to existing debt obligations.'
            )
            updated_count += 1

        self.message_user(request, f'{updated_count} loan(s) marked as debt found and rejected.')
    mark_crb_debt_found.short_description = 'Mark selected loans as debt found and reject'
    
    def approve_loans(self, request, queryset):
        from django.utils import timezone
        from .models import Notification
        
        updated_count = 0
        for loan in queryset.filter(status='pending', crb_review_status='clear'):
            loan.status = 'progress'
            loan.approval_date = timezone.now()
            loan.save()
            
            # Create notification
            Notification.objects.create(
                customer=loan.customer,
                notification_type='loan_approved',
                title='Loan Approved',
                message=f'Your loan application for ${loan.amount} has been approved.'
            )
            
            # Send email and WhatsApp notification (with error handling)
            try:
                send_loan_approval_notification(loan.customer, loan)
            except Exception as e:
                # Log error but don't fail the admin action
                print(f"Error sending notification for loan {loan.id}: {str(e)}")
            
            updated_count += 1
        
        self.message_user(request, f'{updated_count} loan(s) approved successfully.')
    approve_loans.short_description = 'Approve selected loans'
    
    def approve_with_verified_docs(self, request, queryset):
        from django.utils import timezone
        from .models import Notification
        
        updated_count = 0
        for loan in queryset.filter(status='pending'):
            # Check if customer has verified documents
            required_docs = ['id_document', 'passport_photo']
            has_docs = loan.customer.documents.filter(document_type__in=required_docs, is_verified=True).count()
            
            if has_docs >= len(required_docs) and loan.customer.crb_status == 'clear':
                loan.status = 'progress'
                loan.approval_date = timezone.now()
                loan.crb_review_status = 'clear'
                loan.crb_reviewed_at = timezone.now()
                loan.save()
                
                Notification.objects.create(
                    customer=loan.customer,
                    notification_type='loan_approved',
                    title='Loan Approved',
                    message=f'Your loan application for ${loan.amount} has been approved after document verification.'
                )
                
                # Send email and WhatsApp notification (with error handling)
                try:
                    send_loan_approval_notification(loan.customer, loan)
                except Exception as e:
                    # Log error but don't fail the admin action
                    print(f"Error sending notification for loan {loan.id}: {str(e)}")
                
                updated_count += 1
        
        self.message_user(request, f'{updated_count} loan(s) approved with verified documents.')
    approve_with_verified_docs.short_description = 'Approve loans with verified documents and clear CRB'
    
    def reject_loans(self, request, queryset):
        from .models import Notification
        
        updated_count = 0
        for loan in queryset.filter(status='pending'):
            loan.status = 'rejected'
            loan.save()
            
            # Create notification
            Notification.objects.create(
                customer=loan.customer,
                notification_type='loan_rejected',
                title='Loan Rejected',
                message=f'Your loan application for ${loan.amount} has been rejected.'
            )
            
            # Send email and WhatsApp notification (with error handling)
            try:
                send_loan_rejection_notification(loan.customer, loan)
            except Exception as e:
                # Log error but don't fail the admin action
                print(f"Error sending notification for loan {loan.id}: {str(e)}")
            
            updated_count += 1
        
        self.message_user(request, f'{updated_count} loan(s) rejected successfully.')
    reject_loans.short_description = 'Reject selected loans'
    
    def activate_loans(self, request, queryset):
        from django.utils import timezone, timedelta
        from .models import Notification
        from .notification_services import send_loan_approval_notification
        
        updated_count = 0
        for loan in queryset.filter(status='progress'):
            loan.status = 'active'
            loan.due_date = timezone.now() + timedelta(days=30)
            loan.save()
            
            # Create notification
            Notification.objects.create(
                customer=loan.customer,
                notification_type='loan_approved',
                title='Loan Activated',
                message=f'Your loan for ${loan.amount} has been activated. First payment due: {loan.due_date.strftime("%Y-%m-%d")}'
            )
            
            # Send email and WhatsApp notification (with error handling)
            try:
                send_loan_approval_notification(loan.customer, loan)
            except Exception as e:
                # Log error but don't fail the admin action
                print(f"Error sending notification for loan {loan.id}: {str(e)}")
            
            updated_count += 1
        
        self.message_user(request, f'{updated_count} loan(s) activated successfully.')
    activate_loans.short_description = 'Activate selected approved loans'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'loan', 'amount', 'payment_date', 'payment_method']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['loan__customer__first_name', 'loan__customer__last_name']
    date_hierarchy = 'payment_date'


@admin.register(CustomerActivity)
class CustomerActivityAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'activity_type', 'timestamp', 'ip_address']
    list_filter = ['activity_type', 'timestamp']
    search_fields = ['customer__first_name', 'customer__last_name', 'description']
    date_hierarchy = 'timestamp'


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'document_type', 'upload_date', 'is_verified']
    list_filter = ['document_type', 'is_verified', 'upload_date']
    search_fields = ['customer__first_name', 'customer__last_name']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'notification_type', 'title', 'read', 'created_at']
    list_filter = ['notification_type', 'read', 'created_at']
    search_fields = ['customer__first_name', 'customer__last_name', 'title']
    date_hierarchy = 'created_at'


@admin.register(RepaymentSchedule)
class RepaymentScheduleAdmin(admin.ModelAdmin):
    list_display = ['id', 'loan', 'installment_number', 'due_date', 'amount', 'is_paid']
    list_filter = ['is_paid', 'due_date']
    search_fields = ['loan__customer__first_name', 'loan__customer__last_name']
    date_hierarchy = 'due_date'

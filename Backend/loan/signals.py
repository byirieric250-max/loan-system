from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Loan, Payment, Notification
from .notification_services import (
    send_loan_application_notification,
    send_loan_approval_notification,
    send_loan_rejection_notification,
    send_payment_received_notification,
    send_loan_completion_notification,
    send_overdue_payment_notification
)


@receiver(post_save, sender=Payment)
def payment_post_save(sender, instance, created, **kwargs):
    """
    Automatically update loan status when payment is made
    """
    if instance.status == 'paid':
        # Update loan total repaid and progress
        total_payment = instance.amount + instance.penalty_amount
        instance.loan.total_repaid += total_payment
        instance.loan.update_progress()
        
        # Check if loan is completed
        if instance.loan.check_completion():
            # Create notification for loan completion
            Notification.objects.create(
                customer=instance.loan.customer,
                notification_type='loan_completed',
                title='Loan Completed',
                message=f'Congratulations! Your loan for ${instance.loan.amount} has been fully paid.'
            )
            # Send email and WhatsApp notification
            try:
                send_loan_completion_notification(instance.loan.customer, instance.loan)
            except Exception as e:
                # Log error but don't fail the payment operation
                print(f"Error sending completion notification for loan {instance.loan.id}: {str(e)}")
        else:
            # Send payment received notification
            try:
                send_payment_received_notification(instance.loan.customer, instance)
            except Exception as e:
                # Log error but don't fail the payment operation
                print(f"Error sending payment notification for payment {instance.id}: {str(e)}")
    
    # Calculate penalty if payment is overdue
    if instance.status == 'overdue':
        instance.calculate_penalty()
        # Send overdue payment notification (with error handling)
        try:
            send_overdue_payment_notification(instance.loan.customer, instance)
        except Exception as e:
            # Log error but don't fail the payment operation
            print(f"Error sending overdue notification for payment {instance.id}: {str(e)}")


@receiver(pre_save, sender=Loan)
def loan_pre_save(sender, instance, **kwargs):
    """
    Automatically update loan status based on changes
    """
    if instance.pk:
        try:
            old_instance = Loan.objects.get(pk=instance.pk)
            
            # If status changed to approved, set approval date
            if old_instance.status != instance.status and instance.status == 'approved':
                instance.approval_date = timezone.now()
            
            # If status changed to active from approved, set due date
            if old_instance.status != instance.status and instance.status == 'active':
                from datetime import timedelta
                if not instance.due_date:
                    instance.due_date = timezone.now() + timedelta(days=30)
            
            # If status changed, create notification and send email/WhatsApp
            if old_instance.status != instance.status:
                notification_type = f'loan_{instance.status}'
                title = f'Loan {instance.status.title()}'
                message = f'Your loan application for ${instance.amount} has been {instance.status}.'
                
                Notification.objects.create(
                    customer=instance.customer,
                    notification_type=notification_type,
                    title=title,
                    message=message
                )
                
                # Send email and WhatsApp notification based on status change
                try:
                    if instance.status == 'progress':
                        send_loan_approval_notification(instance.customer, instance)
                    elif instance.status == 'rejected':
                        send_loan_rejection_notification(instance.customer, instance)
                except Exception as e:
                    # Log error but don't fail the save operation
                    print(f"Error sending notification for loan {instance.id}: {str(e)}")
        except Loan.DoesNotExist:
            pass


@receiver(post_save, sender=Loan)
def loan_post_save(sender, instance, created, **kwargs):
    """
    Automatically update loan status after save
    """
    if not created:
        # Check for overdue status
        if instance.status == 'active':
            instance.check_default()

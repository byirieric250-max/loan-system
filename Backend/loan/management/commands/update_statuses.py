from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Sum
from loan.models import Loan, Payment, Notification


class Command(BaseCommand):
    help = 'Automatically update loan and payment statuses and calculate penalties'

    def handle(self, *args, **options):
        self.stdout.write('Starting automatic status updates...')
        
        # Update loan statuses
        self.update_loan_statuses()
        
        # Update payment statuses and calculate penalties
        self.update_payment_statuses()
        
        self.stdout.write(self.style.SUCCESS('Status updates completed successfully'))

    def update_loan_statuses(self):
        """Update loan statuses based on current conditions"""
        self.stdout.write('Updating loan statuses...')
        
        loans_updated = 0
        
        # Check for overdue loans
        active_loans = Loan.objects.filter(status='active')
        for loan in active_loans:
            if loan.check_default():
                loans_updated += 1
                self.stdout.write(f'  Loan #{loan.id} marked as defaulted')
        
        # Check for completed loans
        for loan in active_loans:
            if loan.check_completion():
                loans_updated += 1
                self.stdout.write(f'  Loan #{loan.id} marked as completed')
        
        self.stdout.write(f'Updated {loans_updated} loan statuses')

    def update_payment_statuses(self):
        """Update payment statuses and calculate penalties based on due dates"""
        self.stdout.write('Updating payment statuses and calculating penalties...')
        
        payments_updated = 0
        penalties_calculated = 0
        
        # Check for overdue payments and calculate penalties
        pending_payments = Payment.objects.filter(status='pending')
        for payment in pending_payments:
            # Check if payment is associated with a scheduled payment
            if payment.scheduled_payment:
                if payment.scheduled_payment.due_date < timezone.now():
                    payment.mark_as_overdue()
                    payments_updated += 1
                    self.stdout.write(f'  Payment #{payment.id} marked as overdue')
                    
                    # Calculate penalty
                    penalty = payment.calculate_penalty()
                    if penalty > 0:
                        penalties_calculated += 1
                        self.stdout.write(f'    Penalty calculated: ${penalty} ({payment.days_overdue} days overdue)')
        
        # Also check payments with due_date field
        pending_payments_with_due = Payment.objects.filter(status='pending', due_date__lt=timezone.now())
        for payment in pending_payments_with_due:
            if payment.status == 'pending':
                payment.mark_as_overdue()
                payments_updated += 1
                self.stdout.write(f'  Payment #{payment.id} marked as overdue')
                
                # Calculate penalty
                penalty = payment.calculate_penalty()
                if penalty > 0:
                    penalties_calculated += 1
                    self.stdout.write(f'    Penalty calculated: ${penalty} ({payment.days_overdue} days overdue)')
        
        self.stdout.write(f'Updated {payments_updated} payment statuses')
        self.stdout.write(f'Calculated {penalties_calculated} penalties')

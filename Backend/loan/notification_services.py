"""
Notification Services for Email and WhatsApp
"""
import os
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from twilio.rest import Client


def send_email_notification(user, subject, message, notification_type):
    """
    Send email notification to user
    """
    try:
        if not user.email:
            print(f"No email address for user {user.username}")
            return False
        
        # Check if email configuration is set up
        if settings.EMAIL_HOST_USER == 'your-email@gmail.com':
            print("Email configuration not set up. Skipping email notification.")
            return False
        
        # Create email content
        email_subject = f"{settings.EMAIL_SUBJECT_PREFIX}{subject}"
        email_message = message
        
        # Send email
        send_mail(
            email_subject,
            email_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        
        print(f"Email sent to {user.email} for {notification_type}")
        return True
    except Exception as e:
        print(f"Error sending email to {user.email}: {str(e)}")
        return False


def send_whatsapp_notification(phone_number, message):
    """
    Send WhatsApp notification using Twilio API
    """
    try:
        if not phone_number:
            print("No phone number provided")
            return False
        
        # Check if Twilio configuration is set up
        if settings.TWILIO_ACCOUNT_SID == 'your-twilio-account-sid':
            print("Twilio configuration not set up. Skipping WhatsApp notification.")
            return False
        
        # Format phone number for WhatsApp (ensure it has country code)
        if not phone_number.startswith('+'):
            phone_number = f'+{phone_number}'
        
        # Initialize Twilio client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        # Send WhatsApp message
        message_obj = client.messages.create(
            body=message,
            from_=settings.TWILIO_WHATSAPP_NUMBER,
            to=f'whatsapp:{phone_number}'
        )
        
        print(f"WhatsApp message sent to {phone_number}. SID: {message_obj.sid}")
        return True
    except Exception as e:
        print(f"Error sending WhatsApp message to {phone_number}: {str(e)}")
        return False


def send_notification(user, notification_type, title, message, phone_number=None):
    """
    Send notification via both email and WhatsApp
    """
    # Send email notification
    email_sent = send_email_notification(user, title, message, notification_type)
    
    # Send WhatsApp notification if phone number is provided
    whatsapp_sent = False
    if phone_number:
        whatsapp_sent = send_whatsapp_notification(phone_number, message)
    
    return {
        'email_sent': email_sent,
        'whatsapp_sent': whatsapp_sent
    }


def send_loan_application_notification(customer, loan):
    """
    Send notification for loan application submission
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Loan Application Submitted"
    message = f"""
Dear {customer.first_name} {customer.last_name},

Your loan application for ${loan.amount} has been submitted successfully.

Loan Details:
- Amount: ${loan.amount}
- Interest Rate: {loan.interest_rate}%
- Term: {loan.term_months} months
- Purpose: {loan.purpose}

Your application is currently pending CRB review. You will be notified once it's approved or rejected.

Thank you for using our loan system.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'loan_submitted', subject, message.strip(), phone_number)


def send_loan_approval_notification(customer, loan):
    """
    Send notification for loan approval
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Loan Application Approved"
    message = f"""
Dear {customer.first_name} {customer.last_name},

Congratulations! Your loan application has been approved.

Loan Details:
- Amount: ${loan.amount}
- Interest Rate: {loan.interest_rate}%
- Term: {loan.term_months} months
- Monthly Payment: ${loan.monthly_payment}
- Due Date: {loan.due_date}

Your loan is now active. Please make payments on time to avoid penalties.

Thank you for using our loan system.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'loan_approved', subject, message.strip(), phone_number)


def send_loan_rejection_notification(customer, loan):
    """
    Send notification for loan rejection
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Loan Application Rejected"
    message = f"""
Dear {customer.first_name} {customer.last_name},

We regret to inform you that your loan application has been rejected.

Loan Details:
- Amount: ${loan.amount}
- Reason: {loan.crb_review_notes or 'CRB review found debt obligations'}

If you have any questions, please contact our support team.

Thank you for your interest in our loan system.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'loan_rejected', subject, message.strip(), phone_number)


def send_payment_received_notification(customer, payment):
    """
    Send notification for payment received
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Payment Received"
    message = f"""
Dear {customer.first_name} {customer.last_name},

Your payment has been received successfully.

Payment Details:
- Amount: ${payment.amount}
- Payment Method: {payment.payment_method}
- Payment Date: {payment.payment_date}

Your loan balance has been updated. Thank you for your payment.

Thank you for using our loan system.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'payment_received', subject, message.strip(), phone_number)


def send_loan_completion_notification(customer, loan):
    """
    Send notification for loan completion
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Loan Completed"
    message = f"""
Dear {customer.first_name} {customer.last_name},

Congratulations! Your loan has been fully paid.

Loan Details:
- Original Amount: ${loan.amount}
- Total Repaid: ${loan.total_repaid}
- Completion Date: {loan.due_date}

Thank you for your timely payments. We appreciate your business.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'loan_completed', subject, message.strip(), phone_number)


def send_overdue_payment_notification(customer, payment):
    """
    Send notification for overdue payment
    """
    user = customer.user
    phone_number = customer.phone
    
    subject = "Payment Overdue"
    message = f"""
Dear {customer.first_name} {customer.last_name},

This is a reminder that your payment is overdue.

Payment Details:
- Amount: ${payment.amount}
- Due Date: {payment.due_date}
- Days Overdue: {payment.days_overdue}
- Penalty: ${payment.penalty_amount}

Please make your payment as soon as possible to avoid further penalties.

Thank you for using our loan system.

Best regards,
Loan System Team
    """
    
    return send_notification(user, 'payment_overdue', subject, message.strip(), phone_number)

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from django.db.models.functions import Coalesce
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from .models import Loan, Payment, Customer, CustomerActivity


@login_required(login_url='/admin/login/')
def dashboard(request):
    try:
        # Total loan applications
        total_applications = Loan.objects.count()
        
        # Loan status breakdown
        approved_loans = Loan.objects.filter(status='approved').count()
        pending_loans = Loan.objects.filter(status='pending').count()
        rejected_loans = Loan.objects.filter(status='rejected').count()
        active_loans = Loan.objects.filter(status='active').count()
        
        # Overdue loans
        overdue_loans = Loan.objects.filter(
            due_date__lt=timezone.now(),
            status__in=['active', 'pending']
        ).count()
        
        # Payments received - use Coalesce to handle NULL values safely
        total_payments = Payment.objects.aggregate(
            total=Coalesce(Sum('amount'), Decimal('0.00'))
        )['total']
        payment_count = Payment.objects.count()
        
        # Customer activity (last 7 days)
        seven_days_ago = timezone.now() - timedelta(days=7)
        recent_activities = CustomerActivity.objects.filter(
            timestamp__gte=seven_days_ago
        ).count()
        
        # Recent activities list
        recent_activity_list = CustomerActivity.objects.all()[:10]
        
        # Business performance metrics - use Coalesce to handle NULL values safely
        total_loan_amount = Loan.objects.aggregate(
            total=Coalesce(Sum('amount'), Decimal('0.00'))
        )['total']
        total_customers = Customer.objects.count()
        active_customers = Customer.objects.filter(is_active=True).count()
        
        # Monthly payment trends (last 6 months) - use Coalesce to handle NULL values safely
        six_months_ago = timezone.now() - timedelta(days=180)
        monthly_payments = Payment.objects.filter(
            payment_date__gte=six_months_ago
        ).extra(
            select={'month': 'strftime("%Y-%m", payment_date)'}
        ).values('month').annotate(
            total=Coalesce(Sum('amount'), Decimal('0.00'))
        ).order_by('month')
        
        # Pending loan applications (for admin review)
        pending_applications = Loan.objects.filter(
            status='pending'
        ).select_related('customer', 'loan_product').order_by('-application_date')[:10]
        
        # Recent approved loans
        recent_approved = Loan.objects.filter(
            status='approved'
        ).select_related('customer', 'loan_product').order_by('-approval_date')[:5]
        
        context = {
            'total_applications': total_applications,
            'approved_loans': approved_loans,
            'pending_loans': pending_loans,
            'rejected_loans': rejected_loans,
            'active_loans': active_loans,
            'overdue_loans': overdue_loans,
            'total_payments': float(total_payments),
            'payment_count': payment_count,
            'recent_activities': recent_activities,
            'recent_activity_list': recent_activity_list,
            'total_loan_amount': float(total_loan_amount),
            'total_customers': total_customers,
            'active_customers': active_customers,
            'monthly_payments': monthly_payments,
            'pending_applications': pending_applications,
            'recent_approved': recent_approved,
        }
        
        return render(request, 'dashboard.html', context)
    except InvalidOperation as e:
        # Handle decimal conversion errors
        print(f"Decimal operation error in dashboard: {str(e)}")
        # Return a safe default context
        context = {
            'total_applications': 0,
            'approved_loans': 0,
            'pending_loans': 0,
            'rejected_loans': 0,
            'active_loans': 0,
            'overdue_loans': 0,
            'total_payments': 0,
            'payment_count': 0,
            'recent_activities': 0,
            'recent_activity_list': [],
            'total_loan_amount': 0,
            'total_customers': 0,
            'active_customers': 0,
            'monthly_payments': [],
            'pending_applications': [],
            'recent_approved': [],
        }
        return render(request, 'dashboard.html', context)
    except Exception as e:
        # Handle any other errors
        print(f"Error in dashboard: {str(e)}")
        context = {
            'total_applications': 0,
            'approved_loans': 0,
            'pending_loans': 0,
            'rejected_loans': 0,
            'active_loans': 0,
            'overdue_loans': 0,
            'total_payments': 0,
            'payment_count': 0,
            'recent_activities': 0,
            'recent_activity_list': [],
            'total_loan_amount': 0,
            'total_customers': 0,
            'active_customers': 0,
            'monthly_payments': [],
            'pending_applications': [],
            'recent_approved': [],
        }
        return render(request, 'dashboard.html', context)


@login_required(login_url='/admin/login/')
def loan_list(request):
    try:
        loans = Loan.objects.all().select_related('customer')
        status_filter = request.GET.get('status')
        
        if status_filter:
            loans = loans.filter(status=status_filter)
        
        context = {
            'loans': loans,
            'status_filter': status_filter,
        }
        return render(request, 'loan_list.html', context)
    except Exception as e:
        print(f"Error in loan_list: {str(e)}")
        context = {
            'loans': [],
            'status_filter': status_filter,
        }
        return render(request, 'loan_list.html', context)


@login_required(login_url='/admin/login/')
def payment_list(request):
    try:
        payments = Payment.objects.all().select_related('loan__customer')
        
        context = {
            'payments': payments,
        }
        return render(request, 'payment_list.html', context)
    except Exception as e:
        print(f"Error in payment_list: {str(e)}")
        context = {
            'payments': [],
        }
        return render(request, 'payment_list.html', context)


@login_required(login_url='/admin/login/')
def customer_list(request):
    try:
        customers = Customer.objects.all()
        
        context = {
            'customers': customers,
        }
        return render(request, 'customer_list.html', context)
    except Exception as e:
        print(f"Error in customer_list: {str(e)}")
        context = {
            'customers': [],
        }
        return render(request, 'customer_list.html', context)


@login_required(login_url='/admin/login/')
def activity_list(request):
    try:
        activities = CustomerActivity.objects.all().select_related('customer')
        
        context = {
            'activities': activities,
        }
        return render(request, 'activity_list.html', context)
    except Exception as e:
        print(f"Error in activity_list: {str(e)}")
        context = {
            'activities': [],
        }
        return render(request, 'activity_list.html', context)

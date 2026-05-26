from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from datetime import timedelta

from .models import (
    Customer, Loan, Payment, CustomerActivity, 
    LoanProduct, Document, Notification, RepaymentSchedule
)
from .serializers import (
    CustomerSerializer, LoanSerializer, PaymentSerializer, 
    CustomerActivitySerializer, LoanProductSerializer, 
    DocumentSerializer, NotificationSerializer, 
    RepaymentScheduleSerializer, LoanCreateSerializer,
    CustomerUpdateSerializer, UserSerializer
)
from .notification_services import send_loan_application_notification


# Authentication Views
@api_view(['POST'])
@permission_classes([AllowAny])
def auth_login(request):
    email = request.data.get('email', '').strip().lower()
    password = request.data.get('password')
    
    try:
        user = User.objects.get(email=email)
        if user.check_password(password):
            customer = Customer.objects.get(user=user)
            token, _ = Token.objects.get_or_create(user=user)
            # Create activity log
            CustomerActivity.objects.create(
                customer=customer,
                activity_type='login',
                description='User logged in',
                ip_address=request.META.get('REMOTE_ADDR')
            )
            return Response({
                'token': token.key,
                'user': CustomerSerializer(customer).data
            })
        else:
            return Response(
                {'error': 'Invalid credentials'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def auth_register(request):
    try:
        required_fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'password', 'identity_number']
        missing_fields = [field for field in required_fields if not request.data.get(field)]
        if missing_fields:
            return Response(
                {'error': f"Missing required field(s): {', '.join(missing_fields)}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        email = request.data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists() or Customer.objects.filter(email__iexact=email).exists():
            return Response(
                {'error': 'An account with this email already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            # Create user
            user = User.objects.create_user(
                username=email,
                email=email,
                password=request.data['password'],
                first_name=request.data['first_name'].strip(),
                last_name=request.data['last_name'].strip()
            )
            
            # Create customer
            customer = Customer.objects.create(
                user=user,
                first_name=request.data['first_name'].strip(),
                last_name=request.data['last_name'].strip(),
                email=email,
                phone=request.data['phone'].strip(),
                address=request.data['address'].strip(),
                identity_number=request.data.get('identity_number', '').strip(),
                passport_photo=request.FILES.get('passport_photo'),
                crb_document=request.FILES.get('crb_document')
            )
            token, _ = Token.objects.get_or_create(user=user)
            
            # Create activity log
            CustomerActivity.objects.create(
                customer=customer,
                activity_type='login',
                description='User registered',
                ip_address=request.META.get('REMOTE_ADDR')
            )
        
        return Response({
            'token': token.key,
            'user': CustomerSerializer(customer).data
        })
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def auth_logout(request):
    return Response({'message': 'Logged out successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def auth_me(request):
    try:
        customer = Customer.objects.get(user=request.user)
        return Response(CustomerSerializer(customer).data)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


# Customer Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def customer_profile(request):
    try:
        customer = Customer.objects.get(user=request.user)
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def customer_update_profile(request):
    try:
        customer = Customer.objects.get(user=request.user)
        serializer = CustomerUpdateSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            CustomerActivity.objects.create(
                customer=customer,
                activity_type='profile_update',
                description='Profile updated',
                ip_address=request.META.get('REMOTE_ADDR')
            )
            return Response(CustomerSerializer(customer).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def customer_upload_document(request):
    try:
        customer = Customer.objects.get(user=request.user)
        document = Document.objects.create(
            customer=customer,
            document_type=request.data.get('document_type'),
            file=request.FILES.get('document')
        )
        CustomerActivity.objects.create(
            customer=customer,
            activity_type='document_upload',
            description=f'Document uploaded: {document.get_document_type_display()}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        return Response(DocumentSerializer(document).data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


# Loan Products Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_products_list(request):
    products = LoanProduct.objects.filter(is_active=True)
    serializer = LoanProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAdminUser])
def loan_products_create(request):
    """Create a new loan product (admin only)"""
    try:
        serializer = LoanProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Loan product created successfully',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': f'Failed to create loan product: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_products_detail(request, pk):
    try:
        product = LoanProduct.objects.get(pk=pk, is_active=True)
        serializer = LoanProductSerializer(product)
        return Response(serializer.data)
    except LoanProduct.DoesNotExist:
        return Response(
            {'error': 'Product not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


# Loan Applications Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_applications_list(request):
    customer = Customer.objects.get(user=request.user)
    loans = Loan.objects.filter(customer=customer)
    serializer = LoanSerializer(loans, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_applications_detail(request, pk):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=pk, customer=customer)
        serializer = LoanSerializer(loan)
        return Response(serializer.data)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def loan_applications_create(request):
    try:
        customer = Customer.objects.get(user=request.user)
        
        # Validate required fields
        required_fields = ['loan_product', 'amount', 'term_months', 'purpose']
        for field in required_fields:
            if field not in request.data:
                return Response(
                    {'error': f'Missing required field: {field}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        loan_product = LoanProduct.objects.get(pk=request.data['loan_product'])
        
        # Validate amount range
        amount = float(request.data['amount'])
        if amount < loan_product.min_amount or amount > loan_product.max_amount:
            return Response(
                {'error': f'Amount must be between {loan_product.min_amount} and {loan_product.max_amount}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate term range
        term = int(request.data['term_months'])
        if term < loan_product.min_term or term > loan_product.max_term:
            return Response(
                {'error': f'Term must be between {loan_product.min_term} and {loan_product.max_term} months'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculate monthly payment
        principal = float(amount)
        rate = float(loan_product.interest_rate) / 100 / 12
        term = int(term)
        
        if rate == 0:
            monthly_payment = principal / term
        else:
            monthly_payment = principal * (rate * (1 + rate) ** term) / ((1 + rate) ** term - 1)
        
        # Create loan
        loan = Loan.objects.create(
            customer=customer,
            loan_product=loan_product,
            amount=amount,
            interest_rate=loan_product.interest_rate,
            term_months=term,
            purpose=request.data['purpose'],
            crb_review_status='pending',
            monthly_payment=round(monthly_payment, 2),
            employment_status=request.data.get('employment_status', ''),
            income=request.data.get('income'),
            employer_name=request.data.get('employer_name', ''),
            employment_duration=request.data.get('employment_duration'),
            collateral_type=request.data.get('collateral_type', ''),
            collateral_value=request.data.get('collateral_value')
        )
        
        # Create activity log
        CustomerActivity.objects.create(
            customer=customer,
            activity_type='application',
            description=f'Loan application submitted: ${loan.amount}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        # Create notification
        Notification.objects.create(
            customer=customer,
            notification_type='loan_submitted',
            title='Loan Application Submitted',
            message=f'Your loan application for ${loan.amount} has been submitted successfully and is pending CRB review.'
        )
        
        # Send email and WhatsApp notification (with error handling)
        try:
            send_loan_application_notification(customer, loan)
        except Exception as e:
            # Log error but don't fail the application submission
            print(f"Error sending notification for loan application {loan.id}: {str(e)}")
        
        return Response({
            'success': True,
            'message': 'Loan application submitted successfully',
            'data': LoanSerializer(loan).data
        }, status=status.HTTP_201_CREATED)
    except LoanProduct.DoesNotExist:
        return Response(
            {'error': 'Loan product not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer profile not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Failed to submit application: {str(e)}'}, 
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def loan_applications_update(request, pk):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=pk, customer=customer)
        serializer = LoanCreateSerializer(loan, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(LoanSerializer(loan).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def loan_applications_cancel(request, pk):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=pk, customer=customer)
        if loan.status == 'pending':
            loan.status = 'rejected'
            loan.save()
            return Response(LoanSerializer(loan).data)
        return Response(
            {'error': 'Can only cancel pending loans'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


# Repayment Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def repayment_schedule(request, loan_id):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=loan_id, customer=customer)
        schedule = RepaymentSchedule.objects.filter(loan=loan)
        serializer = RepaymentScheduleSerializer(schedule, many=True)
        return Response(serializer.data)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def repayment_payments(request, loan_id):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=loan_id, customer=customer)
        payments = Payment.objects.filter(loan=loan)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def repayment_pay(request):
    try:
        customer = Customer.objects.get(user=request.user)
        loan = Loan.objects.get(pk=request.data['loan'], customer=customer)
        
        # Create payment with pending status
        payment = Payment.objects.create(
            loan=loan,
            amount=request.data['amount'],
            payment_method=request.data['payment_method'],
            notes=request.data.get('notes', ''),
            status='pending'
        )
        
        # Automatically mark as paid (this triggers status updates via signals)
        payment.mark_as_paid()
        
        # Create activity log
        CustomerActivity.objects.create(
            customer=customer,
            activity_type='payment',
            description=f'Payment made: ${payment.amount}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        # Create notification
        Notification.objects.create(
            customer=customer,
            notification_type='payment_received',
            title='Payment Received',
            message=f'Your payment of ${payment.amount} has been received successfully.'
        )
        
        return Response({
            'success': True,
            'message': 'Payment successful',
            'data': PaymentSerializer(payment).data
        })
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def repayment_upcoming(request):
    try:
        customer = Customer.objects.get(user=request.user)
        today = timezone.now()
        upcoming = RepaymentSchedule.objects.filter(
            loan__customer=customer,
            due_date__gte=today,
            is_paid=False
        ).order_by('due_date')[:10]
        
        # Format as payment-like structure
        data = []
        for schedule in upcoming:
            data.append({
                'id': schedule.id,
                'loan_id': schedule.loan.id,
                'amount': schedule.amount,
                'due_date': schedule.due_date.strftime('%Y-%m-%d %H:%M:%S')
            })
        return Response(data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def repayment_overdue(request):
    try:
        customer = Customer.objects.get(user=request.user)
        today = timezone.now()
        overdue = RepaymentSchedule.objects.filter(
            loan__customer=customer,
            due_date__lt=today,
            is_paid=False
        ).order_by('due_date')
        
        # Format as payment-like structure
        data = []
        for schedule in overdue:
            data.append({
                'id': schedule.id,
                'loan_id': schedule.loan.id,
                'amount': schedule.amount,
                'due_date': schedule.due_date.strftime('%Y-%m-%d %H:%M:%S')
            })
        return Response(data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


# Notifications Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def notifications_list(request):
    try:
        customer = Customer.objects.get(user=request.user)
        notifications = Notification.objects.filter(customer=customer)
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def notifications_mark_read(request, pk):
    try:
        customer = Customer.objects.get(user=request.user)
        notification = Notification.objects.get(pk=pk, customer=customer)
        notification.read = True
        notification.save()
        return Response(NotificationSerializer(notification).data)
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def notifications_mark_all_read(request):
    try:
        customer = Customer.objects.get(user=request.user)
        Notification.objects.filter(customer=customer, read=False).update(read=True)
        return Response({'message': 'All notifications marked as read'})
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

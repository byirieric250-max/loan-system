from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    # Dashboard views (HTML)
    path('', views.dashboard, name='dashboard'),
    path('loans/', views.loan_list, name='loan_list'),
    path('payments/', views.payment_list, name='payment_list'),
    path('customers/', views.customer_list, name='customer_list'),
    path('activities/', views.activity_list, name='activity_list'),
    
    # API endpoints
    path('api/auth/login/', api_views.auth_login, name='api_login'),
    path('api/auth/register/', api_views.auth_register, name='api_register'),
    path('api/auth/logout/', api_views.auth_logout, name='api_logout'),
    path('api/auth/me/', api_views.auth_me, name='api_me'),
    
    path('api/customers/profile/', api_views.customer_profile, name='api_customer_profile'),
    path('api/customers/update/', api_views.customer_update_profile, name='api_customer_update'),
    path('api/customers/upload-document/', api_views.customer_upload_document, name='api_upload_document'),
    
    path('api/loan-products/', api_views.loan_products_list, name='api_loan_products'),
    path('api/loan-products/create/', api_views.loan_products_create, name='api_loan_products_create'),
    path('api/loan-products/<int:pk>/', api_views.loan_products_detail, name='api_loan_product_detail'),
    
    path('api/loan-applications/', api_views.loan_applications_list, name='api_loan_applications'),
    path('api/loan-applications/<int:pk>/', api_views.loan_applications_detail, name='api_loan_application_detail'),
    path('api/loan-applications/create/', api_views.loan_applications_create, name='api_loan_application_create'),
    path('api/loan-applications/<int:pk>/update/', api_views.loan_applications_update, name='api_loan_application_update'),
    path('api/loan-applications/<int:pk>/cancel/', api_views.loan_applications_cancel, name='api_loan_application_cancel'),
    
    path('api/repayments/schedule/<int:loan_id>/', api_views.repayment_schedule, name='api_repayment_schedule'),
    path('api/repayments/payments/<int:loan_id>/', api_views.repayment_payments, name='api_repayment_payments'),
    path('api/repayments/pay/', api_views.repayment_pay, name='api_repayment_pay'),
    path('api/repayments/upcoming/', api_views.repayment_upcoming, name='api_repayment_upcoming'),
    path('api/repayments/overdue/', api_views.repayment_overdue, name='api_repayment_overdue'),
    
    path('api/notifications/', api_views.notifications_list, name='api_notifications'),
    path('api/notifications/<int:pk>/read/', api_views.notifications_mark_read, name='api_notification_read'),
    path('api/notifications/read-all/', api_views.notifications_mark_all_read, name='api_notifications_read_all'),
]

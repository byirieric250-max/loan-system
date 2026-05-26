# Loan Management System - Admin Dashboard

A Django-based admin dashboard for managing loan applications, payments, customers, and tracking business performance.

## Features

- **Dashboard Overview**: Real-time statistics on loan applications, approvals, rejections, and overdue loans
- **Loan Management**: View and filter loan applications by status
- **Payment Tracking**: Monitor all payment transactions
- **Customer Management**: Manage customer information and status
- **Activity Logging**: Track customer activities and system events
- **Business Performance**: Key metrics including total loan amount, revenue, and customer base

## Project Structure

```
Backend/
├── Backend/                    # Django project configuration
│   ├── __init__.py
│   ├── asgi.py                # ASGI configuration
│   ├── settings.py            # Project settings
│   ├── urls.py                # Main URL configuration
│   └── wsgi.py                # WSGI configuration
├── loan/                      # Loan application
│   ├── __init__.py
│   ├── admin.py               # Django admin configuration
│   ├── apps.py                # App configuration
│   ├── migrations/            # Database migrations
│   ├── models.py              # Database models
│   ├── tests.py               # Unit tests
│   ├── urls.py                # App URL configuration
│   └── views.py               # View functions
├── templates/                 # HTML templates
│   ├── base.html              # Base template with CSS
│   ├── dashboard.html         # Dashboard page
│   ├── loan_list.html         # Loans list page
│   ├── payment_list.html      # Payments list page
│   ├── customer_list.html     # Customers list page
│   └── activity_list.html     # Activities list page
├── static/                    # Static files (CSS, JS, images)
├── manage.py                  # Django management script
├── myvenv/                    # Virtual environment
└── db.sqlite3                 # SQLite database (created after migrations)
```

## Database Models

### Customer
- Stores customer information including name, email, phone, address
- Links to Django User model
- Tracks join date and active status

### Loan
- Loan applications with amount, interest rate, term
- Status tracking: pending, approved, rejected, active, completed, defaulted
- Application and approval dates
- Due date tracking for overdue detection

### Payment
- Payment records linked to loans
- Payment method tracking (cash, bank transfer, check, online)
- Payment date and notes

### CustomerActivity
- Activity logging for customer actions
- Activity types: login, application, payment, profile update, document upload
- Timestamp and IP address tracking

## Pages and Routes

### Dashboard (`/`)
- **URL**: `/`
- **View**: `dashboard()`
- **Template**: `dashboard.html`
- **Features**: 
  - Total loan applications count
  - Approved, pending, rejected loans breakdown
  - Overdue loans count
  - Total payments received
  - Customer activity (last 7 days)
  - Business performance metrics
  - Recent activities list

### Loans List (`/loans/`)
- **URL**: `/loans/`
- **View**: `loan_list()`
- **Template**: `loan_list.html`
- **Features**:
  - List all loan applications
  - Filter by status (pending, approved, rejected, active, completed, defaulted)
  - Display loan details with customer information

### Payments List (`/payments/`)
- **URL**: `/payments/`
- **View**: `payment_list()`
- **Template**: `payment_list.html`
- **Features**:
  - List all payment transactions
  - Display payment details including method and notes

### Customers List (`/customers/`)
- **URL**: `/customers/`
- **View**: `customer_list()`
- **Template**: `customer_list.html`
- **Features**:
  - List all customers
  - Display customer information and active status

### Activities List (`/activities/`)
- **URL**: `/activities/`
- **View**: `activity_list()`
- **Template**: `activity_list.html`
- **Features**:
  - List all customer activities
  - Display activity type, description, timestamp, and IP address

### Django Admin (`/admin/`)
- **URL**: `/admin/`
- **Features**:
  - Full CRUD operations for all models
  - Custom admin interfaces with filters and search
  - Date hierarchy for time-based filtering

## Installation and Setup

### Prerequisites
- Python 3.8+
- pip

### Steps

1. **Navigate to the Backend directory**:
   ```bash
   cd Backend
   ```

2. **Activate the virtual environment** (if not already activated):
   ```bash
   # Windows
   myvenv\Scripts\activate
   
   # Linux/Mac
   source myvenv/bin/activate
   ```

3. **Install dependencies** (if needed):
   ```bash
   pip install django
   ```

4. **Run migrations** to create the database tables:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser** for Django admin access:
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create username, email, and password.

6. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

7. **Access the application**:
   - Dashboard: `http://127.0.0.1:8000/`
   - Django Admin: `http://127.0.0.1:8000/admin/`

## Usage

### Adding Sample Data

To test the dashboard with sample data, you can use the Django admin interface:

1. Log in to `/admin/`
2. Create Customers first
3. Create Loans for customers
4. Add Payments for loans
5. Customer activities will be logged automatically or can be added manually

### Dashboard Features

The dashboard provides:
- **Real-time Statistics**: All counts and amounts are calculated from the database
- **Color-coded Cards**: Visual indicators for different metrics (success, warning, danger, info)
- **Responsive Design**: Works on desktop and mobile devices
- **Navigation**: Easy access to all sections via the navigation bar

## CSS Styling

The application uses custom CSS included in the `base.html` template:
- Modern gradient header
- Card-based layout
- Responsive grid for statistics
- Color-coded badges for status
- Hover effects on cards and table rows
- Mobile-responsive design

## Security Notes

- The SECRET_KEY in `settings.py` should be changed for production
- DEBUG should be set to `False` in production
- Use environment variables for sensitive configuration
- Implement proper authentication and authorization for the dashboard

## Future Enhancements

- User authentication for dashboard access
- Charts and graphs for visual data representation
- Export functionality for reports
- Email notifications for overdue loans
- Advanced filtering and search capabilities
- REST API for mobile/frontend integration
- Payment gateway integration
- Document upload and management

## Technologies Used

- **Backend**: Django 6.0.4
- **Database**: SQLite (development)
- **Frontend**: HTML5, CSS3
- **Template Engine**: Django Templates

## License

This project is for educational purposes.

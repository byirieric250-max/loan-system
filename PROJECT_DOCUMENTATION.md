# Loan Management System - Complete Documentation

A full-stack digital loan management solution with Django backend and React frontend.

## System Overview

This project provides a complete digital loan management solution with:
- Customer registration and authentication
- Loan product browsing and comparison
- Online loan applications with real-time calculations
- Repayment schedule tracking
- Payment management
- Notification system
- Admin dashboard for loan management

## Project Structure

```
Loan_system1/
├── Backend/                          # Django Backend
│   ├── Backend/                      # Django project settings
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py              # Project configuration
│   │   ├── urls.py                  # Main URL configuration
│   │   └── wsgi.py
│   ├── loan/                        # Loan application
│   │   ├── __init__.py
│   │   ├── admin.py                 # Django admin configuration
│   │   ├── api_views.py             # REST API views
│   │   ├── apps.py
│   │   ├── migrations/              # Database migrations
│   │   ├── models.py                # Database models
│   │   ├── serializers.py           # REST API serializers
│   │   ├── tests.py
│   │   ├── urls.py                  # App URL configuration
│   │   └── views.py                 # HTML template views
│   ├── manage.py                    # Django management script
│   ├── myvenv/                      # Virtual environment
│   ├── requirements.txt             # Python dependencies
│   ├── static/                      # Static files
│   ├── templates/                   # HTML templates
│   │   ├── base.html                # Base template
│   │   ├── dashboard.html           # Admin dashboard
│   │   ├── loan_list.html           # Loans list
│   │   ├── payment_list.html        # Payments list
│   │   ├── customer_list.html       # Customers list
│   │   └── activity_list.html       # Activities list
│   └── db.sqlite3                   # SQLite database
└── frontend/                        # React Frontend
    ├── public/                       # Static assets
    ├── src/
    │   ├── components/              # Reusable components
    │   │   ├── Navbar.js            # Navigation bar
    │   │   └── Footer.js            # Footer component
    │   ├── contexts/                # React contexts
    │   │   ├── AuthContext.js       # Authentication state
    │   │   └── NotificationContext.js # Notification state
    │   ├── pages/                   # Page components
    │   │   ├── Home.js              # Landing page
    │   │   ├── Login.js             # Login page
    │   │   ├── Register.js          # Registration page
    │   │   ├── Dashboard.js         # Customer dashboard
    │   │   ├── Profile.js           # Profile management
    │   │   ├── LoanProducts.js      # Loan products listing
    │   │   ├── LoanApplication.js   # Loan application form
    │   │   ├── MyLoans.js           # User's loans
    │   │   ├── RepaymentSchedule.js # Repayment schedule
    │   │   ├── Payments.js          # Payment management
    │   │   └── Notifications.js     # Notification center
    │   ├── services/                # API services
    │   │   └── api.js               # Axios API client
    │   ├── utils/                   # Utility functions
    │   ├── App.js                   # Main app with routing
    │   ├── App.css                  # Global styles
    │   └── index.js                 # Entry point
    ├── package.json                 # Node dependencies
    └── README.md                    # Frontend documentation
```

## Database Models

### Backend Models (Django)

1. **LoanProduct** - Available loan types with terms and conditions
2. **Customer** - Customer information and profile
3. **Loan** - Loan applications with status tracking
4. **RepaymentSchedule** - Payment schedules for loans
5. **Payment** - Payment records
6. **CustomerActivity** - Activity logging
7. **Document** - Document uploads
8. **Notification** - Notification system

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/me/` - Get current user

### Customer
- `GET /api/customers/profile/` - Get customer profile
- `PUT /api/customers/update/` - Update profile
- `POST /api/customers/upload-document/` - Upload document

### Loan Products
- `GET /api/loan-products/` - List all products
- `GET /api/loan-products/<id>/` - Get product details

### Loan Applications
- `GET /api/loan-applications/` - List user's applications
- `POST /api/loan-applications/create/` - Create application
- `GET /api/loan-applications/<id>/` - Get application details
- `PUT /api/loan-applications/<id>/update/` - Update application
- `POST /api/loan-applications/<id>/cancel/` - Cancel application

### Repayments
- `GET /api/repayments/schedule/<loan_id>/` - Get repayment schedule
- `GET /api/repayments/payments/<loan_id>/` - Get payment history
- `POST /api/repayments/pay/` - Make payment
- `GET /api/repayments/upcoming/` - Get upcoming payments
- `GET /api/repayments/overdue/` - Get overdue payments

### Notifications
- `GET /api/notifications/` - Get notifications
- `POST /api/notifications/<id>/read/` - Mark as read
- `POST /api/notifications/read-all/` - Mark all as read

## Installation & Setup

### Backend Setup

1. **Navigate to Backend directory**:
   ```bash
   cd Backend
   ```

2. **Activate virtual environment**:
   ```bash
   # Windows
   myvenv\Scripts\activate
   
   # Linux/Mac
   source myvenv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser** (for admin access):
   ```bash
   python manage.py createsuperuser
   ```

6. **Start backend server**:
   ```bash
   python manage.py runserver
   ```

Backend will run on: `http://127.0.0.1:8000/`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start frontend server**:
   ```bash
   npm start
   ```

Frontend will run on: `http://localhost:3000/`

## Access Points

### Backend
- **Admin Dashboard**: `http://127.0.0.1:8000/`
- **Django Admin**: `http://127.0.0.1:8000/admin/`
- **API Endpoints**: `http://127.0.0.1:8000/api/*`

### Frontend
- **Home Page**: `http://localhost:3000/`
- **Login**: `http://localhost:3000/login`
- **Register**: `http://localhost:3000/register`
- **Dashboard**: `http://localhost:3000/dashboard` (requires login)
- **Loan Products**: `http://localhost:3000/loan-products`
- **My Loans**: `http://localhost:3000/my-loans`
- **Payments**: `http://localhost:3000/payments`
- **Notifications**: `http://localhost:3000/notifications`

## Default Credentials

### Django Admin
- Username: `admin`
- Password: `admin123`

## Features Implemented

### Customer Features
✅ User registration and login
✅ Profile management
✅ Document upload
✅ Loan product browsing
✅ Loan application with calculator
✅ Repayment schedule viewing
✅ Payment tracking
✅ Notification system

### Admin Features
✅ Dashboard with statistics
✅ Loan application management
✅ Customer management
✅ Payment tracking
✅ Activity monitoring
✅ Full CRUD operations via Django Admin

## Technology Stack

### Backend
- **Framework**: Django 6.0.4
- **API**: Django REST Framework 3.17.1
- **Database**: SQLite (development)
- **CORS**: django-cors-headers 4.9.0

### Frontend
- **Framework**: React 19.2.6
- **Routing**: React Router DOM 6.20.0
- **HTTP Client**: Axios 1.6.0
- **Styling**: CSS3
- **State Management**: React Context API

## Sample Data

The system includes 3 sample loan products:
1. **Personal Loan** - $1,000 - $50,000, 12.5% APR
2. **Business Loan** - $10,000 - $500,000, 10.0% APR
3. **Education Loan** - $5,000 - $100,000, 8.5% APR

## Development Workflow

1. **Start Backend**:
   ```bash
   cd Backend
   myvenv\Scripts\activate
   python manage.py runserver
   ```

2. **Start Frontend** (in new terminal):
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Access Applications**:
   - Backend: `http://127.0.0.1:8000/`
   - Frontend: `http://localhost:3000/`

## Testing the System

### Test Backend API
1. Visit `http://127.0.0.1:8000/admin/`
2. Login with admin credentials
3. Create sample customers and loans
4. Check dashboard statistics

### Test Frontend
1. Visit `http://localhost:3000/`
2. Register a new user
3. Browse loan products
4. Apply for a loan
5. View dashboard and notifications

## Troubleshooting

### Backend Issues
- **ModuleNotFoundError**: Run `pip install -r requirements.txt`
- **Migration errors**: Delete `db.sqlite3` and run migrations again
- **CORS errors**: Check CORS settings in `settings.py`

### Frontend Issues
- **Module not found**: Run `npm install`
- **API connection errors**: Ensure backend is running on port 8000
- **Build errors**: Delete `node_modules` and run `npm install`

## Security Notes

- Change default admin password in production
- Set `DEBUG = False` in production settings
- Use environment variables for sensitive data
- Implement proper JWT authentication
- Use HTTPS in production

## Future Enhancements

- JWT token authentication
- Payment gateway integration
- Email notifications
- SMS notifications
- Advanced analytics
- Mobile app (React Native)
- File upload validation
- Rate limiting
- Unit tests
- E2E tests

## License

This project is for educational purposes.

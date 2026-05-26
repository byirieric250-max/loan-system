# Loan Application Flow Guide

## Overview
This guide explains the complete loan application flow from customer submission to admin dashboard review and approval.

## Customer Loan Application Flow

### Step 1: Customer Registration
1. Customer visits `http://localhost:3000/register`
2. Fills in registration form:
   - First Name
   - Last Name
   - Email
   - Phone
   - Address
   - Password
3. Account created and customer is logged in

### Step 2: Browse Loan Products
1. Customer navigates to `http://localhost:3000/loan-products`
2. Views available loan products:
   - Personal Loan ($1,000 - $50,000, 12.5% APR)
   - Business Loan ($10,000 - $500,000, 10.0% APR)
   - Education Loan ($5,000 - $100,000, 8.5% APR)
3. Can filter by category (Personal, Business, Education, Home, Auto)
4. Clicks "Apply Now" on desired product

### Step 3: Submit Loan Application
1. Customer is redirected to application form: `http://localhost:3000/apply-loan/{productId}`
2. Fills in application details:
   - **Loan Amount**: Within product's min/max range
   - **Term Months**: Within product's min/max term
   - **Purpose**: Reason for loan
   - **Income**: Monthly income
   - **Employment Status**: Current employment status
   - **Employer Name**: Current employer
   - **Employment Duration**: Years/months at current job
   - **Collateral Type**: Type of collateral (optional)
   - **Collateral Value**: Value of collateral (optional)
3. Real-time monthly payment calculator shows estimated payment
4. Clicks "Submit Application"
5. Application is sent to backend API: `POST /api/loan-applications/create/`
6. Success message displayed
7. Redirected to "My Loans" page after 2 seconds

### Step 4: View Application Status
1. Customer navigates to `http://localhost:3000/my-loans`
2. Views all loan applications with status:
   - **Pending**: Awaiting admin review
   - **Approved**: Loan approved, awaiting activation
   - **Active**: Loan is active and repayments can be made
   - **Rejected**: Loan application denied
   - **Completed**: Loan fully repaid
   - **Defaulted**: Loan in default

## Admin Dashboard Flow

### Step 1: Access Admin Dashboard
1. Admin navigates to `http://127.0.0.1:8000/admin/`
2. Logs in with admin credentials
3. Can view main dashboard at `http://127.0.0.1:8000/`

### Step 2: View Dashboard Statistics
Dashboard shows:
- Total Applications
- Approved Loans
- Pending Loans (highlighted for review)
- Rejected Loans
- Active Loans
- Overdue Loans
- Total Payments
- Total Loan Amount
- Total Customers
- Recent Activities

### Step 3: Review Pending Applications
1. On dashboard, see "Pending Loan Applications" section
2. Shows up to 10 most recent pending applications
3. Each application shows:
   - Loan ID
   - Customer Name
   - Amount
   - Product Type
   - Application Date
   - "Review" button (links to Django Admin)
4. Click "Review" to view full application details

### Step 4: Review Application Details
1. In Django Admin, click on the loan application
2. View all application details:
   - Customer information
   - Loan amount and terms
   - Employment information
   - Collateral information
   - Application date
   - Current status

### Step 5: Approve/Reject Application
**Option A: Using Admin Actions**
1. Go to Loans section in Django Admin
2. Select pending applications
3. Choose action from dropdown:
   - "Approve selected loans"
   - "Reject selected loans"
   - "Activate selected loans"
4. Click "Go"
5. Status updated and notification sent to customer

**Option B: Manual Status Change**
1. Open individual loan application
2. Change status dropdown:
   - From "Pending" to "Approved"
   - From "Pending" to "Rejected"
   - From "Approved" to "Active"
3. Click "Save"
4. Status updated and notification sent to customer

### Step 6: Customer Notification
When status changes, customer receives:
- **Notification** in their notification center
- **Email** (if configured)
- **SMS** (if configured)
- Notification includes:
  - Status change (Approved/Rejected/Activated)
  - Loan amount
  - Next steps (if applicable)

## API Endpoints

### Customer-Facing APIs
- `POST /api/loan-applications/create/` - Submit new loan application
- `GET /api/loan-applications/` - Get customer's loan applications
- `GET /api/loan-applications/{id}/` - Get specific loan details
- `PUT /api/loan-applications/{id}/update/` - Update application (if pending)
- `POST /api/loan-applications/{id}/cancel/` - Cancel pending application

### Admin-Facing APIs
- `GET /` - Admin dashboard with statistics
- Django Admin at `/admin/` - Full CRUD operations

## Database Flow

1. **Application Submission**
   - Customer submits form via frontend
   - Frontend sends POST to `/api/loan-applications/create/`
   - Backend creates Loan record with status='pending'
   - Backend creates CustomerActivity record
   - Backend creates Notification record
   - Returns success response

2. **Admin Review**
   - Admin views pending applications in dashboard
   - Admin changes status in Django Admin
   - Backend updates Loan record
   - Backend creates new Notification record
   - Customer sees updated status

3. **Loan Activation**
   - Admin changes status from 'approved' to 'active'
   - Backend sets due_date (30 days from activation)
   - Backend creates RepaymentSchedule records
   - Customer can now make payments

## Notifications

### Customer Receives Notifications For:
- ✅ Loan application submitted
- ✅ Loan approved
- ✅ Loan rejected
- ✅ Loan activated
- ✅ Payment received
- ✅ Payment reminder
- ✅ Overdue notice
- ✅ Profile updated
- ✅ Document uploaded

### Admin Can View:
- All loan applications
- Customer activities
- Payment history
- Notification history

## Testing the Flow

### Test Customer Application:
1. Register a new customer at `http://localhost:3000/register`
2. Login at `http://localhost:3000/login`
3. Browse products at `http://localhost:3000/loan-products`
4. Apply for a loan
5. Check "My Loans" page to see pending status

### Test Admin Review:
1. Login to Django Admin at `http://127.0.0.1:8000/admin/`
2. View dashboard at `http://127.0.0.1:8000/`
3. Review pending application
4. Approve or reject the loan
5. Check customer notifications in frontend

## Troubleshooting

### Application Not Submitting:
- Check backend server is running on port 8000
- Check CORS is configured correctly
- Check customer is authenticated
- Check browser console for errors

### Admin Not Seeing Applications:
- Check admin is logged in
- Check loan status is 'pending'
- Refresh dashboard
- Check Django Admin Loans section

### Notifications Not Appearing:
- Check Notification model is working
- Check customer is correct
- Refresh notifications page
- Check notification_type matches expected values

## Security Notes

- All API endpoints require authentication (except register/login)
- Customers can only view their own loans
- Admin has full access to all data
- Status changes trigger notifications
- Activity is logged for audit trail

## Future Enhancements

- Email notifications
- SMS notifications
- Document upload verification
- Credit score integration
- Automated approval for low-risk loans
- Payment gateway integration
- Repayment schedule generation on approval

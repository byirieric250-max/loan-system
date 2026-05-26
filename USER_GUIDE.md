# Loan Management System - User Guide

## 🎯 Complete Loan Application Flow

This guide demonstrates how customers can apply for loans from the frontend dashboard and how admins review them in the admin dashboard.

---

## 📱 Customer Side - Applying for a Loan

### Step 1: Register/Login
1. **Visit**: `http://localhost:3000/`
2. Click **"Register"** to create an account
3. Fill in your details:
   - First Name
   - Last Name
   - Email
   - Phone
   - Address
   - Password
4. Click **"Register"**
5. You'll be automatically logged in and redirected to the dashboard

### Step 2: Access Dashboard
- After login, you'll see your **Customer Dashboard** at `http://localhost:3000/dashboard`
- The dashboard shows:
  - Your loan statistics
  - Active loans
  - Upcoming payments
  - Quick actions

### Step 3: Apply for a Loan (3 Ways)

#### Method 1: From Dashboard Quick Actions
1. On the dashboard, click **"Apply for Loan"** in the Quick Actions section
2. This takes you to the Loan Products page

#### Method 2: From Welcome Banner (New Users)
1. If you have no loans, you'll see a welcome banner
2. Click **"Browse Loan Products"**

#### Method 3: Direct Navigation
1. Navigate to `http://localhost:3000/loan-products`

### Step 4: Browse Loan Products
You'll see available loan products:
- **Personal Loan**: $1,000 - $50,000, 12.5% APR
- **Business Loan**: $10,000 - $500,000, 10.0% APR
- **Education Loan**: $5,000 - $100,000, 8.5% APR

Each product shows:
- Loan amount range
- Interest rate
- Term length
- Processing fee
- Features
- Requirements

### Step 5: Select and Apply
1. Click **"Apply Now"** on your desired product
2. You'll be taken to the application form

### Step 6: Fill Application Form
Complete the following fields:

**Loan Details:**
- **Amount**: Enter loan amount (within product range)
- **Term Months**: Select repayment period (within product range)
- **Purpose**: Reason for the loan

**Employment Information:**
- **Income**: Monthly income
- **Employment Status**: Current employment status
- **Employer Name**: Current employer
- **Employment Duration**: How long at current job

**Collateral Information (Optional):**
- **Collateral Type**: Type of collateral (if applicable)
- **Collateral Value**: Value of collateral

**Real-time Calculator:**
- As you fill in amount and term, the **Monthly Payment** is calculated automatically
- You can see the estimated payment before submitting

### Step 7: Submit Application
1. Review your application
2. Click **"Submit Application"**
3. You'll see a success message: "Application submitted successfully!"
4. After 2 seconds, you'll be redirected to "My Loans"

### Step 8: Track Application Status
1. Navigate to **"My Loans"** at `http://localhost:3000/my-loans`
2. You'll see your application with status:
   - **Pending**: Awaiting admin review
   - **Approved**: Loan approved
   - **Rejected**: Loan denied
   - **Active**: Loan is active
   - **Completed**: Fully repaid

### Step 9: Receive Notifications
When your loan status changes, you'll receive:
- **In-app notification** in the notification center
- Badge count on the "Notifications" link in the navbar
- Detailed notification message

---

## 🔐 Admin Side - Reviewing Applications

### Step 1: Access Admin Dashboard
1. **Visit**: `http://127.0.0.1:8000/`
2. Login with admin credentials (admin/admin123)
3. You'll see the **Admin Dashboard**

### Step 2: View Dashboard Statistics
The dashboard shows real-time statistics:
- **Total Applications**: All loan applications
- **Approved Loans**: Number of approved loans
- **Pending Loans**: ⚠️ Applications awaiting review (highlighted)
- **Rejected Loans**: Number of rejected applications
- **Active Loans**: Currently active loans
- **Overdue Loans**: Loans past due date
- **Total Payments**: Total amount collected
- **Total Loan Amount**: Total portfolio value
- **Total Customers**: Number of customers

### Step 3: Review Pending Applications
In the **"Pending Loan Applications"** section, you'll see:
- Loan ID
- Customer Name
- Loan Amount
- Product Type
- Application Date
- **"Review"** button

### Step 4: Review Application Details
1. Click **"Review"** on a pending application
2. This opens the Django Admin page for that loan
3. Review all details:
   - Customer information
   - Loan amount and terms
   - Employment details
   - Collateral information
   - Application date

### Step 5: Approve/Reject Application

**Option A: Using Bulk Actions**
1. Go to Django Admin: `http://127.0.0.1:8000/admin/loan/loan/`
2. Select one or more pending applications
3. Choose action from dropdown:
   - **"Approve selected loans"** - Approve applications
   - **"Reject selected loans"** - Reject applications
   - **"Activate selected loans"** - Activate approved loans
4. Click **"Go"**
5. Status updated and customer notified

**Option B: Individual Review**
1. Open individual loan application
2. Change status from dropdown:
   - Change from "Pending" to "Approved"
   - Change from "Pending" to "Rejected"
   - Change from "Approved" to "Active"
3. Click **"Save"**
4. Customer automatically receives notification

### Step 6: View Updated Dashboard
After approving/rejecting:
- Dashboard statistics update immediately
- Pending applications count changes
- Approved/Rejected count updates
- Customer receives notification

---

## 🔄 Complete Flow Example

### Customer Flow:
```
Register → Login → Dashboard → Browse Products → 
Select Product → Fill Form → Submit → 
View Status (Pending) → Wait for Approval → 
Receive Notification (Approved) → 
View Status (Approved/Active) → 
Make Payments
```

### Admin Flow:
```
Login → Dashboard → View Pending Applications → 
Review Application → Approve/Reject → 
Customer Notified → Dashboard Updates → 
Activate Loan → Customer Can Make Payments
```

---

## 📊 Dashboard Features

### Customer Dashboard (`http://localhost:3000/dashboard`)
- **Statistics Cards**: Total borrowed, repaid, remaining balance, active loans
- **Active Loans**: List of current loans with status
- **Upcoming Payments**: Next payment due dates
- **Quick Actions**: Apply for loan, My loans, Make payment, Update profile
- **Welcome Banner**: For new users to apply for first loan
- **Notifications Alert**: Shows unread notification count

### Admin Dashboard (`http://127.0.0.1:8000/`)
- **Statistics Grid**: 12 key metrics at a glance
- **Pending Applications**: Up to 10 recent pending loans with review links
- **Recently Approved**: Latest approved loans
- **Recent Activities**: Customer activity log
- **Business Performance**: Key performance indicators

---

## 🔔 Notification System

### Customer Notifications:
- ✅ Loan application submitted
- ✅ Loan approved
- ✅ Loan rejected
- ✅ Loan activated
- ✅ Payment received
- ✅ Payment reminder
- ✅ Overdue notice
- ✅ Profile updated
- ✅ Document uploaded

### Admin Notifications:
- View all customer activities
- Track application submissions
- Monitor payment history

---

## 🧪 Testing the System

### Test Customer Application:
1. Register at: `http://localhost:3000/register`
   - Email: `customer@test.com`
   - Password: `test123`
2. Login at: `http://localhost:3000/login`
3. Click "Apply for Loan" in dashboard
4. Select a product and fill form
5. Submit application
6. Check "My Loans" - status should be "Pending"

### Test Admin Review:
1. Login to admin: `http://127.0.0.1:8000/admin/`
   - Username: `admin`
   - Password: `admin123`
2. View dashboard: `http://127.0.0.1:8000/`
3. See pending application in "Pending Loan Applications" section
4. Click "Review" to view details
5. Approve or reject the application
6. Check customer notifications in frontend

---

## 🎨 UI Features

### Frontend:
- Modern gradient design
- Responsive layout (mobile-friendly)
- Real-time payment calculator
- Color-coded status badges
- Loading states
- Error handling
- Success messages

### Backend:
- Django Admin interface
- Custom admin actions
- Real-time statistics
- Activity logging
- Automatic notifications
- Status tracking

---

## 📝 Data Flow

### Application Submission:
```
Frontend Form → POST /api/loan-applications/create/ → 
Backend API → Create Loan Record (status='pending') → 
Create Activity Log → Create Notification → 
Return Success → Redirect to My Loans
```

### Admin Approval:
```
Admin Dashboard → Django Admin → Change Status → 
Update Loan Record → Create Notification → 
Customer Receives Notification → Dashboard Updates
```

---

## 🔧 Troubleshooting

### Application Not Submitting:
- Ensure backend is running on port 8000
- Check customer is logged in
- Verify all required fields are filled
- Check browser console for errors

### Admin Not Seeing Applications:
- Refresh admin dashboard
- Check loan status is 'pending'
- Verify admin is logged in
- Check Django Admin Loans section

### Notifications Not Appearing:
- Refresh notifications page
- Check notification was created
- Verify customer is correct
- Check notification_type matches

---

## 🚀 Quick Start Commands

### Start Backend:
```bash
cd Backend
myvenv\Scripts\activate
python manage.py runserver
```
Backend runs at: `http://127.0.0.1:8000/`

### Start Frontend:
```bash
cd frontend
npm install
npm start
```
Frontend runs at: `http://localhost:3000/`

---

## 📞 Support

For issues or questions:
1. Check the PROJECT_DOCUMENTATION.md
2. Review LOAN_APPLICATION_GUIDE.md
3. Check browser console for errors
4. Check backend server logs

---

## ✅ Verification Checklist

### Customer Side:
- [ ] Can register new account
- [ ] Can login successfully
- [ ] Can view dashboard
- [ ] Can browse loan products
- [ ] Can fill application form
- [ ] Calculator shows real-time payment
- [ ] Can submit application
- [ ] Can view application status
- [ ] Can receive notifications

### Admin Side:
- [ ] Can login to admin
- [ ] Can view dashboard statistics
- [ ] Can see pending applications
- [ ] Can review application details
- [ ] Can approve applications
- [ ] Can reject applications
- [ ] Can activate loans
- [ ] Customer receives notifications
- [ ] Dashboard updates in real-time

---

## 🎉 Success!

The complete loan application flow is now fully functional:
- ✅ Customers can apply for loans from the dashboard
- ✅ Applications are submitted to the backend
- ✅ Admins can review applications in the dashboard
- ✅ Admins can approve/reject/activate loans
- ✅ Customers receive automatic notifications
- ✅ Status tracking throughout the lifecycle
- ✅ Real-time dashboard updates

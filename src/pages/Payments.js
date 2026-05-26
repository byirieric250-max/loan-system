import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  Calendar, 
  AlertTriangle, 
  CheckCircle, 
  Building2, 
  CreditCard, 
  Smartphone, 
  Mail 
} from 'lucide-react';
import { repaymentAPI, loanApplicationsAPI } from '../services/api';
import { formatUsdAsRwf } from '../utils/currency';

const Payments = () => {
  const [upcomingPayments, setUpcomingPayments] = useState([]);
  const [overduePayments, setOverduePayments] = useState([]);
  const [recentPayments, setRecentPayments] = useState([]);
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedLoan, setSelectedLoan] = useState('');
  const [paymentAmount, setPaymentAmount] = useState('');
  const [paymentMethod, setPaymentMethod] = useState('bank_transfer');

  useEffect(() => {
    fetchPaymentData();
  }, []);

  const fetchPaymentData = async () => {
    try {
      const [upcoming, overdue, recent, loansData] = await Promise.all([
        repaymentAPI.getUpcomingPayments(),
        repaymentAPI.getOverduePayments(),
        repaymentAPI.getPayments(null), // Get all recent payments
        loanApplicationsAPI.getAll(),
      ]);

      setUpcomingPayments(upcoming.data || []);
      setOverduePayments(overdue.data || []);
      setRecentPayments((recent.data || []).slice(0, 10));
      setLoans((loansData.data || []).filter(loan => loan.status === 'active'));
    } catch (error) {
      console.error('Error fetching payment data:', error);
      // Set default values on error
      setUpcomingPayments([]);
      setOverduePayments([]);
      setRecentPayments([]);
      setLoans([]);
    } finally {
      setLoading(false);
    }
  };

  const handlePayment = async (e) => {
    e.preventDefault();
    
    if (!selectedLoan || !paymentAmount) {
      alert('Please select a loan and enter payment amount');
      return;
    }

    try {
      const paymentData = {
        loan: selectedLoan,
        amount: paymentAmount,
        payment_method: paymentMethod,
      };

      const response = await repaymentAPI.makePayment(paymentData);
      
      // Refresh payment data
      await fetchPaymentData();
      
      // Reset form
      setSelectedLoan('');
      setPaymentAmount('');
      
      alert('Payment successful! Status updated automatically.');
    } catch (error) {
      console.error('Payment error:', error);
      alert('Payment failed: ' + (error.response?.data?.error || error.message));
    }
  };

  if (loading) {
    return <div className="loading">Loading payment information...</div>;
  }

  return (
    <div className="payments-page fade-in">
      <div className="page-header">
        <h1>Payments</h1>
        <p>Manage your loan repayments</p>
      </div>

      {/* Payment Stats */}
      <div className="stats-grid grid grid-3">
        <div className="card stat-card">
          <div className="stat-icon"><Calendar size={32} color="#667eea" /></div>
          <div className="stat-value">{upcomingPayments.length}</div>
          <div className="stat-label">Upcoming Payments</div>
        </div>
        <div className="card stat-card">
          <div className="stat-icon"><AlertTriangle size={32} color="#e74c3c" /></div>
          <div className="stat-value">{overduePayments.length}</div>
          <div className="stat-label">Overdue Payments</div>
        </div>
        <div className="card stat-card">
          <div className="stat-icon"><CheckCircle size={32} color="#27ae60" /></div>
          <div className="stat-value">{recentPayments.length}</div>
          <div className="stat-label">Recent Payments</div>
        </div>
      </div>

      <div className="grid grid-2">
        {/* Make Payment */}
        <div className="card">
          <h2>Make a Payment</h2>
          <form onSubmit={handlePayment}>
            <div className="form-group">
              <label htmlFor="loan">Select Loan</label>
              <select
                id="loan"
                value={selectedLoan}
                onChange={(e) => setSelectedLoan(e.target.value)}
                required
              >
                <option value="">Select a loan</option>
                {loans.map(loan => (
                  <option key={loan.id} value={loan.id}>
                    Loan #{loan.id} - {formatUsdAsRwf(loan.amount)}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="amount">Payment Amount (RWF)</label>
              <input
                type="number"
                id="amount"
                value={paymentAmount}
                onChange={(e) => setPaymentAmount(e.target.value)}
                required
                placeholder="Enter amount"
              />
            </div>

            <div className="form-group">
              <label htmlFor="method">Payment Method</label>
              <select
                id="method"
                value={paymentMethod}
                onChange={(e) => setPaymentMethod(e.target.value)}
                required
              >
                <option value="bank_transfer">Bank Transfer</option>
                <option value="credit_card">Credit Card</option>
                <option value="debit_card">Debit Card</option>
                <option value="mobile_money">Mobile Money</option>
                <option value="check">Check</option>
              </select>
            </div>

            <button type="submit" className="btn btn-primary">
              Proceed to Payment
            </button>
          </form>
        </div>

        {/* Overdue Payments */}
        <div className="card">
          <h2>Overdue Payments</h2>
          {overduePayments.length > 0 ? (
            <div className="payment-list">
              {overduePayments.map(payment => (
                <div key={payment.id} className="payment-item overdue">
                  <div className="payment-info">
                    <h3>Loan #{payment.loan_id}</h3>
                    <p className="payment-amount">{formatUsdAsRwf(payment.amount)}</p>
                    <p className="payment-due">Due: {new Date(payment.due_date).toLocaleDateString()}</p>
                    <p className="payment-days-overdue">
                      {Math.ceil((new Date() - new Date(payment.due_date)) / (1000 * 60 * 60 * 24))} days overdue
                    </p>
                  </div>
                  <button className="btn btn-danger">Pay Now</button>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <p>No overdue payments. Great job!</p>
            </div>
          )}
        </div>
      </div>

      {/* Upcoming Payments */}
      <div className="card">
        <h2>Upcoming Payments</h2>
        {upcomingPayments.length > 0 ? (
          <div className="payment-list">
            {upcomingPayments.map(payment => (
              <div key={payment.id} className="payment-item">
                  <div className="payment-info">
                  <h3>Loan #{payment.loan_id}</h3>
                  <p className="payment-amount">{formatUsdAsRwf(payment.amount)}</p>
                  <p className="payment-due">Due: {new Date(payment.due_date).toLocaleDateString()}</p>
                </div>
                <div className="payment-actions">
                  <button className="btn btn-primary">Pay Now</button>
                  <Link to={`/repayment-schedule/${payment.loan_id}`} className="btn btn-outline">
                    View Schedule
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>No upcoming payments.</p>
          </div>
        )}
      </div>

      {/* Recent Payment History */}
      <div className="card">
        <h2>Recent Payment History</h2>
        {recentPayments.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Payment ID</th>
                  <th>Loan ID</th>
                  <th>Amount</th>
                  <th>Date</th>
                  <th>Method</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {recentPayments.map(payment => (
                  <tr key={payment.id}>
                    <td>#{payment.id}</td>
                    <td>#{payment.loan_id}</td>
                    <td>{formatUsdAsRwf(payment.amount)}</td>
                    <td>{new Date(payment.payment_date).toLocaleDateString()}</td>
                    <td>{payment.payment_method}</td>
                    <td>
                      <span className="badge badge-success">Completed</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty-state">
            <p>No payment history yet.</p>
          </div>
        )}
      </div>

      {/* Payment Methods Info */}
      <div className="card">
        <h2>Accepted Payment Methods</h2>
        <div className="payment-methods grid grid-4">
          <div className="payment-method">
            <div className="method-icon"><Building2 size={32} color="#667eea" /></div>
            <h3>Bank Transfer</h3>
            <p>Direct transfer from your bank account</p>
          </div>
          <div className="payment-method">
            <div className="method-icon"><CreditCard size={32} color="#667eea" /></div>
            <h3>Credit/Debit Card</h3>
            <p>Pay with your credit or debit card</p>
          </div>
          <div className="payment-method">
            <div className="method-icon"><Smartphone size={32} color="#667eea" /></div>
            <h3>Mobile Money</h3>
            <p>Pay using mobile money services</p>
          </div>
          <div className="payment-method">
            <div className="method-icon"><Mail size={32} color="#667eea" /></div>
            <h3>Check</h3>
            <p>Pay by check (processing time applies)</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Payments;

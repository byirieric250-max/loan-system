import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { loanApplicationsAPI, repaymentAPI } from '../services/api';
import { formatUsdAsRwf } from '../utils/currency';

const RepaymentSchedule = () => {
  const { loanId } = useParams();
  const [loan, setLoan] = useState(null);
  const [schedule, setSchedule] = useState([]);
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLoanData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loanId]);

  const fetchLoanData = async () => {
    try {
      // Fetch loan details
      const loanResponse = await loanApplicationsAPI.getById(loanId);
      setLoan(loanResponse.data);

      // Fetch repayment schedule
      const scheduleResponse = await repaymentAPI.getSchedule(loanId);
      setSchedule(scheduleResponse.data || []);

      // Fetch payment history
      const paymentsResponse = await repaymentAPI.getPayments(loanId);
      setPayments(paymentsResponse.data || []);
    } catch (error) {
      console.error('Error fetching loan data:', error);
      setLoading(false);
    } finally {
      setLoading(false);
    }
  };

  const getPaymentStatus = (scheduledPayment) => {
    const payment = payments.find(p => p.scheduled_payment_id === scheduledPayment.id);
    if (payment) {
      return { status: 'paid', date: payment.payment_date };
    }
    if (new Date(scheduledPayment.due_date) < new Date()) {
      return { status: 'overdue', date: scheduledPayment.due_date };
    }
    return { status: 'upcoming', date: scheduledPayment.due_date };
  };

  if (loading) {
    return <div className="loading">Loading repayment schedule...</div>;
  }

  if (!loan) {
    return <div className="card">Loan not found</div>;
  }

  const totalRepaid = payments.reduce((sum, p) => sum + parseFloat(p.amount || 0), 0);
  const remainingBalance = parseFloat(loan.amount || 0) - totalRepaid;
  const progressPercentage = loan.amount ? (totalRepaid / parseFloat(loan.amount)) * 100 : 0;

  return (
    <div className="repayment-schedule-page fade-in">
      <div className="page-header">
        <h1>Repayment Schedule</h1>
        <p>Loan #{loanId}</p>
      </div>

      {/* Loan Summary */}
      <div className="card loan-summary">
        <h2>Loan Summary</h2>
        <div className="grid grid-4">
          <div className="summary-item">
            <label>Total Amount:</label>
            <strong>{formatUsdAsRwf(loan.amount)}</strong>
          </div>
          <div className="summary-item">
            <label>Total Repaid:</label>
            <strong>{formatUsdAsRwf(totalRepaid)}</strong>
          </div>
          <div className="summary-item">
            <label>Remaining Balance:</label>
            <strong>{formatUsdAsRwf(remainingBalance)}</strong>
          </div>
          <div className="summary-item">
            <label>Progress:</label>
            <strong>{progressPercentage.toFixed(1)}%</strong>
          </div>
        </div>
        <div className="progress-bar">
          <div 
            className="progress-fill"
            style={{ width: `${progressPercentage}%` }}
          ></div>
        </div>
      </div>

      {/* Repayment Schedule */}
      <div className="card">
        <h2>Payment Schedule</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Installment</th>
                <th>Due Date</th>
                <th>Amount</th>
                <th>Principal</th>
                <th>Interest</th>
                <th>Balance After</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {schedule.map((payment, index) => {
                const status = getPaymentStatus(payment);
                return (
                  <tr key={payment.id}>
                    <td>{index + 1}</td>
                    <td>{new Date(status.date).toLocaleDateString()}</td>
                    <td>{formatUsdAsRwf(payment.amount)}</td>
                    <td>{formatUsdAsRwf(payment.principal)}</td>
                    <td>{formatUsdAsRwf(payment.interest)}</td>
                    <td>{formatUsdAsRwf(payment.balance_after)}</td>
                    <td>
                      <span className={`badge badge-${status.status === 'paid' ? 'success' : status.status === 'overdue' ? 'danger' : 'warning'}`}>
                        {status.status}
                      </span>
                    </td>
                    <td>
                      {status.status === 'upcoming' && (
                        <button className="btn btn-primary btn-sm">Pay Now</button>
                      )}
                      {status.status === 'overdue' && (
                        <button className="btn btn-danger btn-sm">Pay Now</button>
                      )}
                      {status.status === 'paid' && (
                        <span className="text-muted">Paid</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Payment History */}
      <div className="card">
        <h2>Payment History</h2>
        {payments.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Payment ID</th>
                  <th>Date</th>
                  <th>Amount</th>
                  <th>Method</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {payments.map(payment => (
                  <tr key={payment.id}>
                    <td>#{payment.id}</td>
                    <td>{new Date(payment.payment_date).toLocaleDateString()}</td>
                    <td>{formatUsdAsRwf(payment.amount)}</td>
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
          <p>No payments made yet.</p>
        )}
      </div>

      {/* Early Repayment Option */}
      {remainingBalance > 0 && (
        <div className="card">
          <h2>Early Repayment</h2>
          <p>You can repay your loan early without any penalties.</p>
          <div className="early-repayment-info">
            <div className="detail">
              <label>Outstanding Balance:</label>
              <strong>{formatUsdAsRwf(remainingBalance)}</strong>
            </div>
            <button className="btn btn-success">Repay Full Amount</button>
          </div>
        </div>
      )}
    </div>
  );
};

export default RepaymentSchedule;

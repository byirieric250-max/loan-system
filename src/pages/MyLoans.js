import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { loanApplicationsAPI } from '../services/api';
import { formatUsdAsRwf } from '../utils/currency';

const MyLoans = () => {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchLoans();
  }, []);

  const fetchLoans = async () => {
    try {
      const response = await loanApplicationsAPI.getAll();
      setLoans(response.data || []);
    } catch (error) {
      console.error('Error fetching loans:', error);
      setLoans([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredLoans = loans.filter(loan => {
    if (filter === 'all') return true;
    return loan.status === filter;
  });

  const getStatusBadge = (status) => {
    const statusMap = {
      pending: 'pending',
      approved: 'approved',
      rejected: 'rejected',
      active: 'active',
      progress: 'progress',
      completed: 'done',
      defaulted: 'defaulted',
    };
    return `badge-${statusMap[status] || 'info'}`;
  };

  const getCrbStatusLabel = (loan) => {
    if (loan.status === 'pending') {
      if (loan.crb_review_status === 'clear') {
        return 'CRB clear, awaiting final approval';
      }
      if (loan.crb_review_status === 'debt_found') {
        return 'CRB review found debt obligations';
      }
      return 'Pending admin CRB review';
    }

    if (loan.status === 'rejected' && loan.crb_review_status === 'debt_found') {
      return 'Rejected after CRB review';
    }

    return '';
  };

  if (loading) {
    return <div className="loading">Loading your loans...</div>;
  }

  return (
    <div className="my-loans-page fade-in">
      <div className="page-header">
        <h1>My Loans</h1>
        <p>View and manage all your loan applications, including those waiting for admin CRB review</p>
      </div>

      <div className="card alert alert-info">
        <h3>Approval flow</h3>
        <p>
          New applications stay in <strong>Pending</strong> until an admin checks the CRB details and approves or rejects the loan.
        </p>
      </div>

      {/* Filter Section */}
      <div className="card">
        <div className="filter-section">
          <label>Filter by Status:</label>
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="all">All Loans</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="rejected">Rejected</option>
            <option value="defaulted">Defaulted</option>
          </select>
        </div>
      </div>

      {/* Loans List */}
      {filteredLoans.length > 0 ? (
        <div className="loans-list">
          {filteredLoans.map(loan => (
            <div key={loan.id} className="card loan-item">
              <div className="loan-header">
                <div className="loan-title">
                  <h3>Loan #{loan.id}</h3>
                  <span className={`badge ${getStatusBadge(loan.status)}`}>
                    {loan.status}
                  </span>
                </div>
                {getCrbStatusLabel(loan) && (
                  <div className="loan-crb-status">{getCrbStatusLabel(loan)}</div>
                )}
                <div className="loan-amount">
                  <strong>{formatUsdAsRwf(loan.amount)}</strong>
                </div>
              </div>

              <div className="loan-details grid grid-3">
                <div className="detail">
                  <label>Interest Rate:</label>
                  <span>{loan.interest_rate}%</span>
                </div>
                <div className="detail">
                  <label>Term:</label>
                  <span>{loan.term_months} months</span>
                </div>
                <div className="detail">
                  <label>Monthly Payment:</label>
                  <span>{formatUsdAsRwf(loan.monthly_payment || 0)}</span>
                </div>
                <div className="detail">
                  <label>Application Date:</label>
                  <span>{new Date(loan.application_date).toLocaleDateString()}</span>
                </div>
                <div className="detail">
                  <label>Due Date:</label>
                  <span>{loan.due_date ? new Date(loan.due_date).toLocaleDateString() : 'N/A'}</span>
                </div>
                <div className="detail">
                  <label>Purpose:</label>
                  <span>{loan.purpose}</span>
                </div>
              </div>

              {loan.status === 'active' && (
                <div className="loan-progress">
                  <label>Repayment Progress</label>
                  <div className="progress-bar">
                    <div 
                      className="progress-fill"
                      style={{ width: `${loan.progress_percentage || 0}%` }}
                    ></div>
                  </div>
                  <span>{loan.progress_percentage || 0}% repaid</span>
                </div>
              )}

              <div className="loan-actions">
                {loan.status === 'active' && (
                  <>
                    <Link to={`/repayment-schedule/${loan.id}`} className="btn btn-primary">
                      View Schedule
                    </Link>
                    <button className="btn btn-success">Make Payment</button>
                  </>
                )}
                {loan.status === 'pending' && (
                  <>
                    <button className="btn btn-secondary" disabled>Awaiting Admin Review</button>
                    <button className="btn btn-danger">Cancel Application</button>
                  </>
                )}
                {loan.status === 'rejected' && loan.crb_review_status === 'debt_found' && (
                  <button className="btn btn-danger" disabled>Rejected After CRB Review</button>
                )}
                {(loan.status === 'approved' || loan.status === 'active') && (
                  <Link to={`/repayment-schedule/${loan.id}`} className="btn btn-outline">
                    View Details
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card empty-state">
          <p>No loans found.</p>
          {filter === 'all' && (
            <Link to="/loan-products" className="btn btn-primary">
              Apply for a Loan
            </Link>
          )}
        </div>
      )}
    </div>
  );
};

export default MyLoans;

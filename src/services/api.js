import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/api/auth/login/', credentials),
  register: (userData) => {
    if (userData instanceof FormData) {
      return api.post('/api/auth/register/', userData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
    }
    return api.post('/api/auth/register/', userData);
  },
  logout: () => api.post('/api/auth/logout/'),
  getCurrentUser: () => api.get('/api/auth/me/'),
};

// Customer API
export const customerAPI = {
  getProfile: () => api.get('/api/customers/profile/'),
  updateProfile: (data) => {
    if (data instanceof FormData) {
      return api.put('/api/customers/update/', data, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
    }
    return api.put('/api/customers/update/', data);
  },
  uploadDocument: (formData) => api.post('/api/customers/upload-document/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
};

// Loan Products API
export const loanProductsAPI = {
  getAll: () => api.get('/api/loan-products/'),
  getById: (id) => api.get(`/api/loan-products/${id}/`),
};

// Loan Applications API
export const loanApplicationsAPI = {
  getAll: () => api.get('/api/loan-applications/'),
  getById: (id) => api.get(`/api/loan-applications/${id}/`),
  create: (data) => api.post('/api/loan-applications/create/', data),
  update: (id, data) => api.put(`/api/loan-applications/${id}/update/`, data),
  cancel: (id) => api.post(`/api/loan-applications/${id}/cancel/`),
};

// Repayment API
export const repaymentAPI = {
  getSchedule: (loanId) => api.get(`/api/repayments/schedule/${loanId}/`),
  getPayments: (loanId) => api.get(`/api/repayments/payments/${loanId}/`),
  makePayment: (data) => api.post('/api/repayments/pay/', data),
  getUpcomingPayments: () => api.get('/api/repayments/upcoming/'),
  getOverduePayments: () => api.get('/api/repayments/overdue/'),
};

// Notifications API
export const notificationsAPI = {
  getAll: () => api.get('/api/notifications/'),
  markAsRead: (id) => api.post(`/api/notifications/${id}/read/`),
  markAllAsRead: () => api.post('/api/notifications/read-all/'),
};

export default api;

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Create axios instance
export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/users/me'),
  updateProfile: (userData) => api.put('/users/me', userData),
};

// Customer API
export const customerAPI = {
  getAll: (params = {}) => api.get('/customers', { params }),
  getById: (id) => api.get(`/customers/${id}`),
  create: (data) => api.post('/customers', data),
  update: (id, data) => api.put(`/customers/${id}`, data),
  delete: (id) => api.delete(`/customers/${id}`),
  getBalance: (id) => api.get(`/customers/${id}/balance`),
};

// Ledger API
export const ledgerAPI = {
  getAll: (params = {}) => api.get('/ledger', { params }),
  getById: (id) => api.get(`/ledger/${id}`),
  getByCustomer: (customerId, params = {}) => api.get(`/ledger/customer/${customerId}`, { params }),
  create: (data) => api.post('/ledger', data),
  update: (id, data) => api.put(`/ledger/${id}`, data),
  delete: (id) => api.delete(`/ledger/${id}`),
  uploadImage: (id, file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(`/ledger/${id}/upload-image`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

// Payment API
export const paymentAPI = {
  getAll: (params = {}) => api.get('/payments', { params }),
  getById: (id) => api.get(`/payments/${id}`),
  getByCustomer: (customerId, params = {}) => api.get(`/payments/customer/${customerId}`, { params }),
  create: (data) => api.post('/payments', data),
  update: (id, data) => api.put(`/payments/${id}`, data),
  delete: (id) => api.delete(`/payments/${id}`),
  recordPayment: (id, amount) => api.post(`/payments/${id}/record-payment?amount=${amount}`),
  updateOverdue: () => api.post('/payments/update-overdue'),
};

// Reminder API
export const reminderAPI = {
  getAll: (params = {}) => api.get('/reminders', { params }),
  getById: (id) => api.get(`/reminders/${id}`),
  getByCustomer: (customerId, params = {}) => api.get(`/reminders/customer/${customerId}`, { params }),
  create: (data) => api.post('/reminders', data),
  update: (id, data) => api.put(`/reminders/${id}`, data),
  delete: (id) => api.delete(`/reminders/${id}`),
  getScheduled: () => api.get('/reminders/scheduled/pending'),
  markSent: (id) => api.post(`/reminders/${id}/mark-sent`),
  markFailed: (id) => api.post(`/reminders/${id}/mark-failed`),
};

// Staff API
export const staffAPI = {
  getAll: () => api.get('/staff'),
  invite: (data) => api.post('/staff/invite', data),
  getPermissions: (staffId) => api.get(`/staff/${staffId}/permissions`),
  updatePermissions: (staffId, data) => api.put(`/staff/${staffId}/permissions`, data),
  revokeAccess: (staffId) => api.delete(`/staff/${staffId}`),
  checkPermission: (staffId, permission) => api.get(`/staff/${staffId}/check-permission/${permission}`),
};

// Analytics API
export const analyticsAPI = {
  getComplete: () => api.get('/analytics'),
  getSummary: () => api.get('/analytics/summary'),
  getMonthly: (months = 12) => api.get(`/analytics/monthly?months=${months}`),
  getTopCustomers: (limit = 10) => api.get(`/analytics/top-customers?limit=${limit}`),
  getOverdueAccounts: (limit = 20) => api.get(`/analytics/overdue-accounts?limit=${limit}`),
};

export default api;


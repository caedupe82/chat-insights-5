import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

const getAuthHeader = () => {
  const token = localStorage.getItem('token');
  return token ? { Authorization: `Bearer ${token}` } : {};
};

const api = axios.create({
  baseURL: API_BASE,
});

// Interceptor para adicionar token automaticamente
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Cycles
export const cyclesAPI = {
  getAll: () => api.get('/cycles'),
  getActive: () => api.get('/cycles/active'),
  getById: (id) => api.get(`/cycles/${id}`),
  create: (data) => api.post('/cycles', data),
  update: (id, data) => api.put(`/cycles/${id}`, data),
  updateStats: (id) => api.post(`/cycles/${id}/update-stats`),
};

// Quotas
export const quotasAPI = {
  create: (cycleId, userId) => api.post('/quotas/', { cycle_id: cycleId, user_id: userId }),
  getMy: () => api.get('/quotas/my'),
  getMyByCycle: (cycleId) => api.get(`/quotas/my/cycle/${cycleId}`),
  getById: (id) => api.get(`/quotas/${id}`),
  updateNumbers: (id, numbers) => api.put(`/quotas/${id}/numbers`, { numbers }),
  delete: (id) => api.delete(`/quotas/${id}`),
  getAllByCycle: (cycleId) => api.get(`/quotas/cycle/${cycleId}/all`),
};

// Payments
export const paymentsAPI = {
  upload: (quotaId, payerName, file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(`/payments/upload?quota_id=${quotaId}&payer_name=${encodeURIComponent(payerName)}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  getMy: () => api.get('/payments/my'),
  validate: (id, status, notes) => api.put(`/payments/${id}/validate`, {
    validation_status: status,
    admin_notes: notes
  }),
  getPending: () => api.get('/payments/pending'),
};

// Draws
export const drawsAPI = {
  getByCycle: (cycleId) => api.get(`/draws/cycle/${cycleId}`),
  getById: (id) => api.get(`/draws/${id}`),
  import: (cycleId, contestNumber, drawNumber) => api.post('/draws/import', {
    cycle_id: cycleId,
    contest_number: contestNumber,
    draw_number: drawNumber
  }),
  process: (id) => api.post(`/draws/${id}/process`),
};

// Ranking
export const rankingAPI = {
  getByCycle: (cycleId) => api.get(`/ranking/cycle/${cycleId}`),
  getTransparency: (cycleId) => api.get(`/ranking/cycle/${cycleId}/transparency`),
  getMy: () => api.get('/ranking/my'),
};

// Prizes
export const prizesAPI = {
  getByCycle: (cycleId) => api.get(`/prizes/cycle/${cycleId}`),
  getInfo: (cycleId) => api.get(`/prizes/cycle/${cycleId}/info`),
  calculate: (cycleId) => api.post(`/prizes/cycle/${cycleId}/calculate`),
};

// Support
export const supportAPI = {
  sendMessage: (data) => api.post('/support/message', data),
  getMyMessages: () => api.get('/support/my-messages'),
};

export default api;
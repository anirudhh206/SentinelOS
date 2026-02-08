import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Analytics
export const getAnalytics = () => api.get('/analytics/dashboard');
export const getSystemHealth = () => api.get('/analytics/system-health');

// Predictions
export const getPredictions = (params) => api.get('/predictions', { params });
export const getActivePredictions = () => api.get('/predictions/active');
export const createPrediction = (data) => api.post('/predictions', data);

// Intelligent Predictions
export const createIntelligentPrediction = (data) => 
  api.post('/intelligent/predict', data);
export const analyzeLocation = (data) => 
  api.post('/intelligent/analyze', data);

// Communities
export const getCommunities = (params) => api.get('/communities', { params });
export const createCommunity = (data) => api.post('/communities', data);


// Alerts
export const getAlerts = (params) => api.get('/alerts', { params });
export const sendAlert = (data) => api.post('/alerts/send', data);
export const getAlertStats = () => api.get('/alerts/stats');
// Alert Suppressions
export const getSuppressions = (params) => api.get('/alerts/suppressions', { params });
export const analyzeWhyNotAlert = (predictionId) => 
  api.post(`/alerts/suppressions/auto?prediction_id=${predictionId}`);

export default api;
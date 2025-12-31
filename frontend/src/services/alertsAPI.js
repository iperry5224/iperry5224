import axios from 'axios';

const API_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${API_URL}/api`;

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const alertsAPI = {
  createAlert: async (alertData) => {
    const response = await apiClient.post('/alerts', alertData);
    return response.data;
  },

  getAlerts: async () => {
    const response = await apiClient.get('/alerts');
    return response.data;
  },

  deleteAlert: async (alertId) => {
    const response = await apiClient.delete(`/alerts/${alertId}`);
    return response.data;
  },

  getTriggeredAlerts: async (limit = 50) => {
    const response = await apiClient.get('/alerts/triggered', { params: { limit } });
    return response.data;
  },
};

export default alertsAPI;

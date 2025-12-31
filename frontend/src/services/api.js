import axios from 'axios';

const API_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${API_URL}/api`;

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const tradesAPI = {
  getTrades: async (filters = {}) => {
    const response = await apiClient.get('/trades', { params: filters });
    return response.data;
  },

  getPoliticians: async (limit = 50) => {
    const response = await apiClient.get('/politicians', { params: { limit } });
    return response.data;
  },

  getPoliticianDetail: async (name) => {
    const response = await apiClient.get(`/politician/${name}`);
    return response.data;
  },

  getTrendingStocks: async () => {
    const response = await apiClient.get('/stocks/trending');
    return response.data;
  },

  getStockDetail: async (ticker) => {
    const response = await apiClient.get(`/stocks/${ticker}`);
    return response.data;
  },

  getStatistics: async () => {
    const response = await apiClient.get('/statistics');
    return response.data;
  },
};

export default apiClient;
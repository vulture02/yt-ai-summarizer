
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const summarizeVideo = async (url, uid) => {
  try {
    const response = await api.post('/summarize', { url, uid });
    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Network error' };
  }
};

export const getUserHistory = async (uid) => {
  try {
    const response = await api.get(`/history/${uid}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Network error' };
  }
};

export const deleteSummary = async (summaryId, uid) => {
  try {
    const response = await api.delete(`/delete/${summaryId}`, { 
      data: { uid } 
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Network error' };
  }
};

export const testVideo = async (url) => {
  try {
    const response = await api.post('/test-video', { url });
    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Network error' };
  }
};

export default api;
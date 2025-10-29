import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Accounts
export const getAccounts = () => api.get('/accounts');
export const createAccount = (data) => api.post('/accounts', data);
export const updateAccount = (id, data) => api.patch(`/accounts/${id}`, data);

// People
export const getPeople = () => api.get('/people');
export const createPerson = (data) => api.post('/people', data);

// Tasks
export const getTasks = (params) => api.get('/tasks', { params });
export const getTask = (id) => api.get(`/tasks/${id}`);
export const createTask = (data) => api.post('/tasks', data);
export const updateTask = (id, data) => api.patch(`/tasks/${id}`, data);
export const deleteTask = (id) => api.delete(`/tasks/${id}`);

// Ingest
export const ingestContent = (data) => api.post('/ingest', data);

// Nudge
export const generateNudge = (taskId) => api.post(`/tasks/${taskId}/nudge`);

// Dashboard
export const getDashboardStats = () => api.get('/dashboard/stats');
export const getTasksByAccount = () => api.get('/dashboard/by-account');

// Comments
export const getTaskComments = (taskId) => api.get(`/tasks/${taskId}/comments`);
export const createComment = (data) => api.post(`/tasks/${data.task_id}/comments`, data);

export default api;

import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000', // Default FastAPI port
});

export const getMenuItems = () => api.get('/menu/');
export const addMenuItem = (data) => api.post('/menu/', data);
export const updateMenuItem = (id, data) => api.put(`/menu/${id}`, data);
export const deleteMenuItem = (id) => api.delete(`/menu/${id}`);

export const getOrders = () => api.get('/orders/');
export const placeOrder = (data) => api.post('/orders/', data);
export const updateOrderStatus = (id, status) => api.patch(`/orders/${id}`, { status });
export const cancelOrder = (id) => api.delete(`/orders/${id}`);

export default api;

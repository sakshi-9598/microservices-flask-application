import axios from 'axios';

/**
 * =========================================
 * ENVIRONMENT CONFIGURATION
 * =========================================
 *
 * React me saare env vars MUST start with:
 * REACT_APP_
 *
 * Example (.env):
 * REACT_APP_API_BASE_URL=http://localhost:5000
 */

const API_BASE_URL =
  process.env.REACT_APP_API_BASE_URL || 'http://localhost:5000';

/**
 * =========================================
 * AXIOS INSTANCE (SINGLE ENTRY POINT)
 * =========================================
 */

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

/**
 * =========================================
 * REQUEST INTERCEPTOR (AUTH TOKEN)
 * =========================================
 */
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

/**
 * =========================================
 * RESPONSE INTERCEPTOR (GLOBAL ERROR HANDLING)
 * =========================================
 */
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const status = error.response.status;

      if (status === 401) {
        console.warn('Unauthorized – redirecting to login');
        localStorage.removeItem('access_token');
      }

      if (status === 403) {
        console.warn('Forbidden access');
      }

      if (status >= 500) {
        console.error('Server error');
      }
    }
    return Promise.reject(error);
  }
);

/**
 * =========================================
 * AUTH SERVICE (via API Gateway)
 * =========================================
 */
export const authService = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  verify: () => api.get('/auth/verify'),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data),
};

/**
 * =========================================
 * PRODUCT SERVICE
 * =========================================
 */
export const productService = {
  getProducts: (params) => api.get('/products', { params }),
  getProduct: (id) => api.get(`/products/${id}`),
  createProduct: (data) => api.post('/products', data),
  updateProduct: (id, data) => api.put(`/products/${id}`, data),
  deleteProduct: (id) => api.delete(`/products/${id}`),
  getCategories: () => api.get('/categories'),
  searchProducts: (query) =>
    api.get('/products/search', { params: { q: query } }),
};

/**
 * =========================================
 * ORDER SERVICE
 * =========================================
 */
export const orderService = {
  getCart: () => api.get('/carts'),
  addToCart: (data) => api.post('/carts', data),
  updateCartItem: (itemId, data) =>
    api.put(`/carts/items/${itemId}`, data),
  removeCartItem: (itemId) =>
    api.delete(`/carts/items/${itemId}`),
  checkout: (data) => api.post('/checkout', data),
  getOrders: (params) => api.get('/orders', { params }),
  getOrder: (id) => api.get(`/orders/${id}`),
  cancelOrder: (id) => api.post(`/orders/${id}/cancel`),
  processPayment: (orderId) =>
    api.post(`/orders/${orderId}/payment`),
};

/**
 * =========================================
 * ADMIN SERVICE
 * =========================================
 */
export const adminService = {
  getUsers: (params) => api.get('/auth/users', { params }),
  getAllOrders: (params) => api.get('/admin/orders', { params }),
  updateOrderStatus: (orderId, status) =>
    api.put(`/admin/orders/${orderId}/status`, { status }),
};

/**
 * =========================================
 * HEALTH CHECK
 * =========================================
 */
export const testConnection = () => api.get('/health');

export default api;
